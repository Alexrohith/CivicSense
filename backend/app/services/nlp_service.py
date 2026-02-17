from sentence_transformers import SentenceTransformer, util
import numpy as np

class NLPService:
    def __init__(self):
        self.categories = ["Roads", "Water", "Electricity", "Sanitation", "Safety", "Other"]
        try:
            # Load a lightweight model for efficiency
            self.model = SentenceTransformer('all-MiniLM-L6-v2')
            # Pre-computed embeddings for categories could be used for zero-shot classification 
            # or we use a simple keyword/similarity approach for now.
            self.category_embeddings = self.model.encode(self.categories, convert_to_tensor=True)
        except Exception as e:
            print(f"WARNING: Failed to load NLP model: {e}")
            self.model = None
            self.category_embeddings = None

    def get_embedding(self, text: str) -> list[float]:
        if self.model is None or not text:
            return []
        embedding = self.model.encode(text)
        return embedding.tolist()

    def classify_complaint(self, text: str) -> str:
        """
        Classify text into one of the predefined categories using semantic similarity.
        """
        if self.model is None or not text:
            return "Other"
            
        embedding = self.model.encode(text, convert_to_tensor=True)
        # Compute cosine similarity between text and categories
        cosine_scores = util.cos_sim(embedding, self.category_embeddings)[0]
        
        # Find the category with the highest score
        best_match_idx = np.argmax(cosine_scores.cpu().numpy())
        return self.categories[best_match_idx]

    def check_duplicate(self, current_embedding: list[float], past_embeddings: list[dict], threshold: float = 0.85):
        """
        Check if the current complaint is a duplicate of past complaints.
        past_embeddings: list of dicts {'id': int, 'embedding': list[float]}
        Returns: (is_duplicate: bool, duplicate_group_id: int or None)
        """
        if self.model is None or not current_embedding or not past_embeddings:
            return False, None
            
        curr_emb_tensor = self.model.encode(["placeholder"]) # Dummy to get tensor type, actually we should convert list back to tensor
        # Re-convert list to tensor for calculation (or use numpy)
        curr_emb_array = np.array(current_embedding)
        
        for item in past_embeddings:
            past_emb_array = np.array(item['embedding'])
            
            # Compute cosine similarity
            similarity = util.cos_sim(curr_emb_array, past_emb_array)[0][0].item()
            
            if similarity > threshold:
                return True, item.get('duplicate_group_id') or item['id'] # Return existing group or use the ID of the match as new group
        
        return False, None

nlp_service = NLPService()
