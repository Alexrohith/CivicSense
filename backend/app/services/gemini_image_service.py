import os
import re
import json
import google.generativeai as genai
from typing import Dict, Optional
from app.core.config import settings

class GeminiImageService:
    def __init__(self):
        """Initialize Gemini Vision API with API key from settings."""
        api_key = settings.GEMINI_API_KEY
        if not api_key:
            raise ValueError("GEMINI_API_KEY not configured in settings")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
    
    def classify_image(self, image_path: str) -> Dict:
        """
        Classify civic infrastructure image using Gemini Vision API.
        
        Args:
            image_path: Path to the uploaded image file
            
        Returns:
            Dict with keys: category, issue, severity (0-100), reason
            Falls back to default values if API fails
        """
        default_response = {
            "category": "Other",
            "issue": "Unable to analyze image",
            "severity": 20,
            "reason": "Image analysis failed"
        }
        
        try:
            # Upload image to Gemini
            uploaded_file = genai.upload_file(image_path)
            
            # Craft prompt for strict JSON response
            prompt = """You are an AI civic infrastructure inspector analyzing public grievance images for a government dashboard.

Analyze this image and return STRICT JSON only (no markdown, no code blocks):
{
  "category": "Roads | Water | Power | Sanitation | Other",
  "issue": "short description of the problem",
  "severity": number between 0-100,
  "reason": "brief explanation of severity score"
}

CRITICAL SEVERITY SCORING GUIDELINES:
You must be AGGRESSIVE with scoring. This is for emergency prioritization.

**Roads:**
- Large pothole (visible depth, >30cm wide): 85-95
- Medium pothole (10-30cm, clear damage): 65-80
- Small pothole or crack (<10cm): 50-65
- Minor surface wear: 30-50

**Power:**
- Exposed/hanging wires, sparks, fire: 95-100
- Broken pole, damaged transformer: 80-90
- Flickering lights, partial outage: 60-75
- Meter issues: 30-50

**Water:**
- Contaminated/sewage mixed water: 90-100
- Major leak, pipe burst: 75-90
- No water supply: 70-85
- Low pressure, discoloration: 50-65

**Sanitation:**
- Sewage overflow, dead animal: 90-100
- Overflowing garbage, health hazard: 70-85
- Full bins, smell: 50-65
- Minor cleanliness: 30-50

**Default for unclear images:** 55

Return ONLY the JSON object, nothing else."""

            # Generate response
            response = self.model.generate_content([prompt, uploaded_file])
            
            print(f"[GEMINI RAW RESPONSE]: {response.text}")
            
            # Parse JSON from response
            result = self._parse_json_response(response.text)
            
            print(f"[GEMINI PARSED]: {result}")
            
            # Validate and sanitize
            validated = self._validate_response(result)
            
            # SAFETY BOOST: If Gemini returns unreasonably low scores for obvious damage
            # This is a fallback to prevent under-prioritization
            if validated["category"] == "Roads" and validated["severity"] < 60:
                issue_lower = validated["issue"].lower()
                if any(word in issue_lower for word in ["pothole", "crack", "damage", "hole", "broken"]):
                    print(f"[GEMINI BOOST]: Boosting road damage from {validated['severity']} to 75")
                    validated["severity"] = 75
                    validated["reason"] = f"Road damage detected. {validated['reason']}"
            
            return validated
            
        except Exception as e:
            print(f"[ERROR] Gemini Vision API failed: {str(e)}")
            return default_response
    
    def _parse_json_response(self, text: str) -> Dict:
        """
        Extract JSON from Gemini response, handling markdown formatting.
        """
        # Remove markdown code blocks if present
        text = re.sub(r'```json\s*', '', text)
        text = re.sub(r'```\s*', '', text)
        text = text.strip()
        
        # Try to find JSON object using regex
        json_match = re.search(r'\{[^{}]*\}', text, re.DOTALL)
        if json_match:
            text = json_match.group(0)
        
        # Parse JSON
        try:
            return json.loads(text)
        except json.JSONDecodeError as e:
            print(f"[ERROR] JSON parsing failed: {str(e)}")
            print(f"[ERROR] Raw response: {text}")
            raise
    
    def _validate_response(self, data: Dict) -> Dict:
        """
        Validate and sanitize Gemini response.
        """
        valid_categories = ["Roads", "Water", "Power", "Sanitation", "Other"]
        
        # Ensure category is valid
        category = data.get("category", "Other")
        if category not in valid_categories:
            category = "Other"
        
        # Ensure severity is in range 0-100
        severity = data.get("severity", 20)
        try:
            severity = int(severity)
            severity = max(0, min(100, severity))
        except (ValueError, TypeError):
            severity = 20
        
        return {
            "category": category,
            "issue": str(data.get("issue", "Unknown issue"))[:200],  # Limit length
            "severity": severity,
            "reason": str(data.get("reason", "No reason provided"))[:300]
        }


# Singleton instance
gemini_image_service = GeminiImageService()
