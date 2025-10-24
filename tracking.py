"""
Object Tracking System
Unique ID tracking with DeepSORT-like algorithm
"""

import cv2
import numpy as np
from scipy.spatial.distance import euclidean
from typing import List, Dict, Tuple
from collections import defaultdict

class ObjectTracker:
    """Multi-object tracker with unique ID assignment"""
    
    def __init__(self, max_distance: float = 100.0):
        """
        Initialize tracker
        
        Args:
            max_distance: Maximum distance for tracking association
        """
        self.tracks = {}  # {track_id: Track}
        self.next_id = 0
        self.max_distance = max_distance
        self.max_age = 30  # Frames to keep lost tracks
        
    def update(self, detections: List[Dict], frame: np.ndarray) -> List[Dict]:
        """
        Update tracker with new detections
        
        Args:
            detections: List of new detections
            frame: Current frame
            
        Returns:
            List of tracked objects with IDs
        """
        # Predict existing tracks
        for track_id, track in self.tracks.items():
            track.predict()
        
        # Associate detections with tracks
        matches, unmatched_dets, unmatched_trks = self._associate_detections_to_tracks(detections)
        
        # Update matched tracks
        for det_idx, trk_idx in matches:
            self.tracks[trk_idx].update(detections[det_idx])
        
        # Create new tracks for unmatched detections
        for det_idx in unmatched_dets:
            self._create_track(detections[det_idx])
        
        # Remove old tracks
        self._remove_old_tracks()
        
        # Return tracked objects
        tracked_objects = []
        for track_id, track in self.tracks.items():
            if track.is_confirmed():
                tracked_objects.append({
                    'track_id': track_id,
                    'bbox': track.get_bbox(),
                    'class': track.class_name,
                    'confidence': track.confidence,
                    'center': track.get_center()
                })
        
        return tracked_objects
    
    def _associate_detections_to_tracks(self, detections: List[Dict]) -> Tuple[List, List, List]:
        """Associate detections with existing tracks using IoU and distance"""
        if len(self.tracks) == 0 or len(detections) == 0:
            return [], list(range(len(detections))), []
        
        # Calculate IoU matrix
        iou_matrix = np.zeros((len(detections), len(self.tracks)))
        for i, det in enumerate(detections):
            for j, (track_id, track) in enumerate(self.tracks.items()):
                iou_matrix[i, j] = self._calculate_iou(det['bbox'], track.get_bbox())
        
        # Calculate distance matrix
        dist_matrix = np.zeros((len(detections), len(self.tracks)))
        for i, det in enumerate(detections):
            det_center = self._get_bbox_center(det['bbox'])
            for j, (track_id, track) in enumerate(self.tracks.items()):
                track_center = track.get_center()
                dist_matrix[i, j] = euclidean(det_center, track_center)
        
        # Combine IoU and distance (higher IoU = better, lower distance = better)
        cost_matrix = 1 - iou_matrix + dist_matrix / self.max_distance
        
        # Greedy matching
        matches = []
        unmatched_dets = list(range(len(detections)))
        unmatched_trks = list(range(len(self.tracks)))
        
        # Sort by cost
        indices = np.unravel_index(np.argsort(cost_matrix, axis=None), cost_matrix.shape)
        
        for i, j in zip(indices[0], indices[1]):
            if i in unmatched_dets and j in unmatched_trks:
                matches.append((i, j))
                unmatched_dets.remove(i)
                unmatched_trks.remove(j)
        
        return matches, unmatched_dets, unmatched_trks
    
    def _calculate_iou(self, bbox1: List[int], bbox2: List[int]) -> float:
        """Calculate Intersection over Union"""
        x1_min, y1_min, x1_max, y1_max = bbox1
        x2_min, y2_min, x2_max, y2_max = bbox2
        
        # Calculate intersection
        inter_x_min = max(x1_min, x2_min)
        inter_y_min = max(y1_min, y2_min)
        inter_x_max = min(x1_max, x2_max)
        inter_y_max = min(y1_max, y2_max)
        
        if inter_x_max < inter_x_min or inter_y_max < inter_y_min:
            return 0.0
        
        inter_area = (inter_x_max - inter_x_min) * (inter_y_max - inter_y_min)
        
        # Calculate union
        area1 = (x1_max - x1_min) * (y1_max - y1_min)
        area2 = (x2_max - x2_min) * (y2_max - y2_min)
        union_area = area1 + area2 - inter_area
        
        return inter_area / union_area if union_area > 0 else 0.0
    
    def _get_bbox_center(self, bbox: List[int]) -> Tuple[int, int]:
        """Get center point of bounding box"""
        x1, y1, x2, y2 = bbox
        return ((x1 + x2) // 2, (y1 + y2) // 2)
    
    def _create_track(self, detection: Dict):
        """Create a new track"""
        track = Track(detection, self.next_id)
        self.tracks[self.next_id] = track
        self.next_id += 1
    
    def _remove_old_tracks(self):
        """Remove tracks that haven't been seen for a while"""
        tracks_to_remove = []
        for track_id, track in self.tracks.items():
            if track.time_since_update > self.max_age:
                tracks_to_remove.append(track_id)
        
        for track_id in tracks_to_remove:
            del self.tracks[track_id]
    
    def get_statistics(self) -> Dict:
        """Get tracking statistics"""
        class_counts = defaultdict(int)
        for track in self.tracks.values():
            if track.is_confirmed():
                class_counts[track.class_name] += 1
        
        return {
            'total_objects': len([t for t in self.tracks.values() if t.is_confirmed()]),
            'class_counts': dict(class_counts),
            'total_tracks': self.next_id
        }


class Track:
    """Single object track"""
    
    def __init__(self, detection: Dict, track_id: int):
        self.track_id = track_id
        self.bbox = detection['bbox']
        self.class_name = detection['class']
        self.confidence = detection['confidence']
        self.hits = 1
        self.time_since_update = 0
        self.history = []
        
    def predict(self):
        """Predict next position"""
        self.time_since_update += 1
        
    def update(self, detection: Dict):
        """Update track with new detection"""
        self.bbox = detection['bbox']
        self.confidence = detection['confidence']
        self.hits += 1
        self.time_since_update = 0
        self.history.append(self.get_center())
        
        # Keep only last 10 positions
        if len(self.history) > 10:
            self.history.pop(0)
    
    def get_bbox(self) -> List[int]:
        """Get current bounding box"""
        return self.bbox
    
    def get_center(self) -> Tuple[int, int]:
        """Get center point"""
        x1, y1, x2, y2 = self.bbox
        return ((x1 + x2) // 2, (y1 + y2) // 2)
    
    def is_confirmed(self) -> bool:
        """Check if track is confirmed"""
        return self.hits >= 3

