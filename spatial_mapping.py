"""
Bird-Eye View Spatial Mapping
Convert camera view to bird-eye perspective
"""

import cv2
import numpy as np
from typing import List, Dict, Tuple

class SpatialMapper:
    """Bird-eye view transformation"""
    
    def __init__(self):
        """Initialize spatial mapper"""
        # Define source points (camera view corners)
        # These should be adjusted based on your camera setup
        self.src_points = np.array([
            [50, 480],      # Bottom-left
            [630, 480],     # Bottom-right
            [630, 200],     # Top-right
            [50, 200]       # Top-left
        ], dtype=np.float32)
        
        # Define destination points (bird-eye view)
        self.dst_points = np.array([
            [50, 480],      # Bottom-left
            [630, 480],     # Bottom-right
            [630, 50],      # Top-right
            [50, 50]        # Top-left
        ], dtype=np.float32)
        
        # Calculate transformation matrix
        self.M = cv2.getPerspectiveTransform(self.src_points, self.dst_points)
        self.M_inv = cv2.getPerspectiveTransform(self.dst_points, self.src_points)
        
    def transform(self, frame: np.ndarray, tracked_objects: List[Dict]) -> np.ndarray:
        """
        Transform frame to bird-eye view
        
        Args:
            frame: Input frame
            tracked_objects: List of tracked objects
            
        Returns:
            Bird-eye view frame with projected objects
        """
        # Apply perspective transformation
        height, width = frame.shape[:2]
        bird_eye = cv2.warpPerspective(frame, self.M, (width, height))
        
        # Project tracked objects onto bird-eye view
        for obj in tracked_objects:
            bbox = obj['bbox']
            center = obj['center']
            
            # Transform center point
            transformed_center = self._transform_point(center)
            
            # Draw projected object
            cv2.circle(bird_eye, transformed_center, 10, (0, 255, 0), -1)
            
            # Draw bounding box corners
            corners = [
                (bbox[0], bbox[1]),  # Top-left
                (bbox[2], bbox[1]),  # Top-right
                (bbox[2], bbox[3]),  # Bottom-right
                (bbox[0], bbox[3])   # Bottom-left
            ]
            
            transformed_corners = [self._transform_point(c) for c in corners]
            
            # Draw bounding box
            for i in range(4):
                cv2.line(bird_eye, transformed_corners[i], 
                        transformed_corners[(i + 1) % 4], (0, 255, 0), 2)
            
            # Draw track ID
            cv2.putText(bird_eye, f"#{obj['track_id']}", 
                       (transformed_center[0] - 10, transformed_center[1] - 15),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        
        return bird_eye
    
    def _transform_point(self, point: Tuple[int, int]) -> Tuple[int, int]:
        """Transform a point from camera view to bird-eye view"""
        # Convert to homogeneous coordinates
        pt = np.array([[point[0], point[1]]], dtype=np.float32)
        pt = np.array([pt])
        
        # Apply transformation
        transformed = cv2.perspectiveTransform(pt, self.M)
        
        return (int(transformed[0][0][0]), int(transformed[0][0][1]))
    
    def update_mapping(self, src_points: np.ndarray, dst_points: np.ndarray):
        """Update the perspective transformation mapping"""
        self.src_points = src_points
        self.dst_points = dst_points
        self.M = cv2.getPerspectiveTransform(self.src_points, self.dst_points)
        self.M_inv = cv2.getPerspectiveTransform(self.dst_points, self.src_points)

