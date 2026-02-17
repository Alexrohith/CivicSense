from datetime import datetime
from typing import List
from math import radians, cos, sin, asin, sqrt

class RiskService:
    def __init__(self):
        # Comprehensive keyword-based severity scoring
        self.KEYWORD_SCORES = {
            # 🚨 CRITICAL EMERGENCY (Very High Risk)
            "road collapse": 90, "bridge collapse": 95, "building collapse": 95,
            "transformer blast": 90, "live wire": 85, "electric shock": 85,
            "gas leak": 95, "fire hazard": 90, "short circuit": 75,
            "manhole open": 80, "sewer open": 80,

            # 🚗 ROAD ISSUES
            "pothole": 60, "deep pothole": 70, "crack on road": 45,
            "road damage": 50, "road broken": 50, "road sinking": 70,
            "road cave in": 85, "accident": 70, "skid": 40,
            "dangerous turn": 30, "no street light": 35,
            "street light not working": 40,

            # 🗑 SANITATION
            "garbage": 30, "garbage overflow": 45, "garbage pile": 40,
            "waste dumping": 35, "sewage": 55, "sewage overflow": 65,
            "dirty water": 40, "drain blockage": 45, "drain overflow": 55,
            "foul smell": 30, "mosquito": 35, "vector breeding": 50,

            # 🚰 WATER ISSUES
            "no water": 70, "water leakage": 45, "pipe burst": 60,
            "pipeline burst": 65, "water contamination": 70, "muddy water": 50,
            "low water pressure": 30, "drinking water issue": 50,
            "water logging": 60, "flooded street": 75,

            # ⚡ ELECTRICITY
            "power failure": 40, "no electricity": 65, "voltage fluctuation": 30,
            "electric pole damage": 55, "sparking wire": 75, "hanging wire": 60,
            "broken electric pole": 70,

            # 🌧 DRAINAGE & FLOOD
            "water stagnation": 55, "flooding": 75, "blocked drain": 50,
            "rainwater accumulation": 60,

            # 🏗 INFRASTRUCTURE
            "broken footpath": 40, "damaged footpath": 40, "broken railing": 50,
            "unsafe building": 80, "wall collapse": 85, "illegal construction": 45,

            # 🏫 PUBLIC SAFETY
            "school zone danger": 75, "hospital access blocked": 80,
            "traffic signal not working": 60, "zebra crossing faded": 30,

            # 🦟 HEALTH & HYGIENE
            "dengue risk": 70, "malaria risk": 65, "public health risk": 75,
            "contaminated food": 80, "dead animal": 60,

            # 🔥 FIRE & GAS
            "fire outbreak": 95, "smoke from transformer": 85,
            "gas cylinder leak": 95, "explosion risk": 100,

            # ⚠ MEDIUM SEVERITY
            "broken street sign": 20, "noise complaint": 15,
            "parking issue": 10, "encroachment": 25
        }
        
        self.category_weights = {
            "Water": 1.8,        # Highest priority - essential service
            "Power": 1.6,        # Second highest - safety critical
            "Safety": 1.5,
            "Roads": 1.2,        # Lower than utilities
            "Sanitation": 1.0,
            "Other": 1.0
        }

    def calculate_urgency(self, text: str, category: str) -> float:
        """
        Calculate urgency score (0-100) based on keyword phrases and category.
        """
        score = 10  # Base score
        text_lower = text.lower() if text else ""
        
        # Check for keyword phrases (sort by length descending to match longer phrases first)
        matched_phrases = []
        for phrase, phrase_score in sorted(self.KEYWORD_SCORES.items(), key=lambda x: len(x[0]), reverse=True):
            if phrase in text_lower:
                matched_phrases.append((phrase, phrase_score))
                score = max(score, phrase_score)  # Use highest matching phrase score
        
        # Apply category weighting
        weight = self.category_weights.get(category, 1.0)
        score = score * weight
        
        # Clamp to 0-100
        return min(max(int(score), 0), 100)

    def calculate_keyword_severity(self, text: str, category: str) -> dict:
        """
        Analyzes text for critical keywords and returns a severity score and reasoning.
        Uses the comprehensive KEYWORD_SCORES dictionary.
        """
        score = 0
        reasoning = []
        text_lower = text.lower()

        # Check for keyword phrases (sort by length descending to match longer phrases first)
        for phrase, phrase_score in sorted(self.KEYWORD_SCORES.items(), key=lambda x: len(x[0]), reverse=True):
            if phrase in text_lower:
                if phrase_score > score:
                    score = phrase_score
                    reasoning = [f"Detected '{phrase}' (Severity: {phrase_score})"]
                elif phrase_score == score:
                    reasoning.append(f"'{phrase}'")

        return {
            "score": score,
            "reasoning": ", ".join(reasoning) if reasoning else "Standard priority based on analysis."
        }

    def haversine_distance(self, lat1, lon1, lat2, lon2):
        """
        Calculate the great circle distance between two points 
        on the earth (specified in decimal degrees)
        """
        # convert decimal degrees to radians 
        lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])

        # haversine formula 
        dlon = lon2 - lon1 
        dlat = lat2 - lat1 
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * asin(sqrt(a)) 
        r = 6371 # Radius of earth in kilometers. Use 6371000 for meters
        return c * r * 1000 # returns meters

    def detect_emerging_risk(self, current_complaint, recent_complaints: List, radius_meters: float = 500, time_window_hours: int = 72) -> bool:
        """
        Detects if this complaint is part of an emerging risk cluster.
        Rule: 5+ similar detection in 500m radius within 72h.
        """
        count = 0
        for comp in recent_complaints:
            # Check time window (assuming filtered by caller, but good to check)
            # diff = current_complaint.created_at - comp.created_at ...
            
            # Check distance
            dist = self.haversine_distance(current_complaint.latitude, current_complaint.longitude, comp.latitude, comp.longitude)
            if dist <= radius_meters:
                count += 1
        
        # If we have 4 neighbors + current one = 5
        return count >= 4

risk_service = RiskService()
