import torch
from torchvision import models, transforms
from PIL import Image
import os

class ImageService:
    def __init__(self):
        # Load pre-trained MobileNetV2
        self.weights = models.MobileNet_V2_Weights.DEFAULT
        self.model = models.mobilenet_v2(weights=self.weights)
        self.model.eval()
        
        # Define the transforms needed for the model
        self.preprocess = self.weights.transforms()
        self.categories = self.weights.meta["categories"]

    def classify_image(self, file_path: str) -> tuple[str, float]:
        """
        Classify image and return (label, confidence_score).
        """
        if not os.path.exists(file_path):
            return "unknown", 0.0

        try:
            input_image = Image.open(file_path).convert('RGB')
            input_tensor = self.preprocess(input_image)
            input_batch = input_tensor.unsqueeze(0) # Create a mini-batch as expected by the model

            if torch.cuda.is_available():
                input_batch = input_batch.to('cuda')
                self.model.to('cuda')

            with torch.no_grad():
                output = self.model(input_batch)
            
            # The output has unnormalized scores. To get probabilities, you can run a softmax on it.
            probabilities = torch.nn.functional.softmax(output[0], dim=0)
            
            # Get top 1 result
            top_prob, top_catid = torch.topk(probabilities, 1)
            
            label = self.categories[top_catid[0].item()]
            confidence = top_prob[0].item()
            
            return label, confidence

        except Exception as e:
            print(f"Error classifying image: {e}")
            return "error", 0.0

image_service = ImageService()
