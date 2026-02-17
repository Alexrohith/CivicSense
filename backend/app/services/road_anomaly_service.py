from ultralytics import YOLO
import os

class RoadAnomalyService:
    def __init__(self):
        model_path = os.path.join("app", "models", "best.pt")
        self.model = YOLO(model_path)

    def detect(self, image_path: str):
        results = self.model(image_path)

        detections = []

        # Get image dimensions (YOLO results have orig_shape)
        orig_shape = results[0].orig_shape # (height, width)
        img_area = orig_shape[0] * orig_shape[1]

        for result in results:
            for box in result.boxes:
                cls_id = int(box.cls[0])
                label = result.names[cls_id]
                confidence = float(box.conf[0])
                
                # Calculate Bounding Box Area
                # box.xyxy[0] is [x1, y1, x2, y2]
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                bbox_area = (x2 - x1) * (y2 - y1)
                
                # Severity = (BBox Area / Image Area) * 100
                # Modified: Scale up so 33% area = 100 score (Factor 300)
                # Previously 20% area = 100 score (Factor 500)
                severity_ratio = bbox_area / img_area
                severity_score = min(int(severity_ratio * 300), 100)
                
                detections.append({
                    "label": label,
                    "confidence": confidence,
                    "severity_score": severity_score,
                    "bbox_area_ratio": severity_ratio
                })

        return detections


road_anomaly_service = RoadAnomalyService()
