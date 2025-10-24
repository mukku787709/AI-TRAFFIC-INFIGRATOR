"""
Auto-Adaptive Confidence Threshold
Dynamically adjust detection confidence based on performance
"""

import numpy as np
from typing import List, Dict
from collections import deque

class AdaptiveThreshold:
    """Adaptive confidence threshold management"""
    
    def __init__(self, initial_threshold: float = 0.5, 
                 min_threshold: float = 0.2, 
                 max_threshold: float = 0.8):
        """
        Initialize adaptive threshold
        
        Args:
            initial_threshold: Starting confidence threshold
            min_threshold: Minimum allowed threshold
            max_threshold: Maximum allowed threshold
        """
        self.current_threshold = initial_threshold
        self.min_threshold = min_threshold
        self.max_threshold = max_threshold
        
        # Track detection history
        self.detection_history = deque(maxlen=30)
        self.detection_counts = deque(maxlen=30)
        
        # Stability parameters
        self.stability_window = 10
        self.min_detections = 3
        self.max_detections = 15
        
    def get_threshold(self) -> float:
        """Get current adaptive threshold"""
        return self.current_threshold
    
    def update(self, detections: List[Dict]):
        """
        Update threshold based on detection results
        
        Args:
            detections: List of current detections
        """
        num_detections = len(detections)
        
        # Store detection count
        self.detection_counts.append(num_detections)
        
        # Calculate average detection count over stability window
        if len(self.detection_counts) >= self.stability_window:
            avg_detections = np.mean(list(self.detection_counts)[-self.stability_window:])
            
            # Adjust threshold based on detection count
            if avg_detections < self.min_detections:
                # Too few detections - lower threshold
                self.current_threshold = max(
                    self.min_threshold,
                    self.current_threshold - 0.05
                )
            elif avg_detections > self.max_detections:
                # Too many detections - raise threshold
                self.current_threshold = min(
                    self.max_threshold,
                    self.current_threshold + 0.05
                )
            else:
                # Stable - keep current threshold
                pass
    
    def get_statistics(self) -> Dict:
        """Get threshold statistics"""
        if len(self.detection_counts) == 0:
            return {
                'current_threshold': self.current_threshold,
                'avg_detections': 0,
                'trend': 'stable'
            }
        
        avg_detections = np.mean(self.detection_counts)
        
        # Determine trend
        if len(self.detection_counts) >= 2:
            recent_avg = np.mean(list(self.detection_counts)[-5:])
            older_avg = np.mean(list(self.detection_counts)[:-5])
            
            if recent_avg > older_avg * 1.1:
                trend = 'increasing'
            elif recent_avg < older_avg * 0.9:
                trend = 'decreasing'
            else:
                trend = 'stable'
        else:
            trend = 'stable'
        
        return {
            'current_threshold': self.current_threshold,
            'avg_detections': float(avg_detections),
            'trend': trend
        }
    
    def reset(self):
        """Reset adaptive threshold to initial value"""
        self.current_threshold = 0.5
        self.detection_history.clear()
        self.detection_counts.clear()

