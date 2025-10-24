"""
YOLOv8 Detection Engine
Real-time object detection with smart classification
"""

import cv2
import numpy as np
from ultralytics import YOLO
from typing import List, Tuple, Dict

class TrafficDetector:
    """AI-powered traffic detection using YOLOv8"""
    
    # Class mapping for traffic objects
    CLASS_MAPPING = {
        'car': ['car', 'truck', 'bus', 'van'],
        'rickshaw': ['auto-rickshaw'],
        'motorcycle': ['motorcycle', 'motorbike'],
        'bicycle': ['bicycle', 'bike'],
        'person': ['person']
    }
    
    def __init__(self, model_path='yolov8n.pt'):
        """Initialize YOLOv8 model"""
        print("Loading YOLOv8 model...")
        self.model = YOLO(model_path)
        print("Model loaded successfully!")
        
    def detect(self, frame: np.ndarray, conf_threshold: float = 0.5) -> List[Dict]:
        """
        Detect objects in frame
        
        Args:
            frame: Input image frame
            conf_threshold: Confidence threshold for detection
            
        Returns:
            List of detected objects with bounding boxes and class information
        """
        # Run YOLOv8 inference
        results = self.model(frame, conf=conf_threshold, verbose=False)
        
        detections = []
        for result in results:
            boxes = result.boxes
            
            for box in boxes:
                # Get bounding box coordinates
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                
                # Get confidence and class
                confidence = float(box.conf[0].cpu().numpy())
                class_id = int(box.cls[0].cpu().numpy())
                class_name = self.model.names[class_id]
                
                # Map to our traffic classes
                traffic_class = self._map_to_traffic_class(class_name)
                
                if traffic_class:
                    detections.append({
                        'bbox': [int(x1), int(y1), int(x2), int(y2)],
                        'confidence': confidence,
                        'class': traffic_class,
                        'class_id': class_id
                    })
        
        return detections
    
    def _map_to_traffic_class(self, class_name: str) -> str:
        """Map YOLO classes to our traffic classes"""
        class_name_lower = class_name.lower()
        
        for traffic_class, variants in self.CLASS_MAPPING.items():
            if any(variant in class_name_lower for variant in variants):
                return traffic_class
        
        return None
    
    def draw_results(self, frame: np.ndarray, tracked_objects: List[Dict]) -> np.ndarray:
        """
        Draw detection results on frame
        
        Args:
            frame: Input frame
            tracked_objects: List of tracked objects with IDs
            
        Returns:
            Annotated frame
        """
        annotated = frame.copy()
        
        # Colors for different classes
        colors = {
            'car': (0, 255, 0),           # Green
            'rickshaw': (255, 0, 0),     # Blue
            'motorcycle': (0, 165, 255),  # Orange
            'bicycle': (255, 0, 255),     # Magenta
            'person': (0, 0, 255)         # Red
        }
        
        for obj in tracked_objects:
            bbox = obj['bbox']
            class_name = obj['class']
            track_id = obj['track_id']
            confidence = obj['confidence']
            
            x1, y1, x2, y2 = bbox
            color = colors.get(class_name, (255, 255, 255))
            
            # Draw bounding box
            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
            
            # Draw label with ID
            label = f"{class_name.upper()} #{track_id}"
            label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)
            
            # Draw label background
            cv2.rectangle(annotated, (x1, y1 - label_size[1] - 10),
                         (x1 + label_size[0], y1), color, -1)
            
            # Draw label text
            cv2.putText(annotated, label, (x1, y1 - 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
            
            # Draw confidence
            conf_text = f"{confidence:.2f}"
            cv2.putText(annotated, conf_text, (x1, y2 + 15),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
        
        return annotated

