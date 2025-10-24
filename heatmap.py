"""
Dynamic Heat Map Generation
Generate traffic density heat maps
"""

import cv2
import numpy as np
from typing import List, Dict, Tuple
from collections import defaultdict

class HeatMapGenerator:
    """Generate dynamic heat maps for traffic density"""
    
    def __init__(self, decay_rate: float = 0.95):
        """
        Initialize heat map generator
        
        Args:
            decay_rate: Rate at which heat map decays over time
        """
        self.decay_rate = decay_rate
        self.accumulated_heat = None
        self.colormap = cv2.COLORMAP_JET
        
    def generate(self, tracked_objects: List[Dict], frame_shape: Tuple[int, int]) -> np.ndarray:
        """
        Generate heat map from tracked objects
        
        Args:
            tracked_objects: List of tracked objects
            frame_shape: (height, width) of the frame
            
        Returns:
            Heat map visualization
        """
        height, width = frame_shape
        
        # Initialize accumulated heat if not exists
        if self.accumulated_heat is None:
            self.accumulated_heat = np.zeros((height, width), dtype=np.float32)
        
        # Decay existing heat
        self.accumulated_heat *= self.decay_rate
        
        # Create current heat map
        current_heat = np.zeros((height, width), dtype=np.float32)
        
        # Add heat for each tracked object
        for obj in tracked_objects:
            center = obj['center']
            
            # Create Gaussian heat spot
            heat_value = 1.0
            radius = 50
            
            # Ensure coordinates are within bounds
            x, y = int(center[0]), int(center[1])
            if 0 <= x < width and 0 <= y < height:
                # Create Gaussian kernel
                kernel_size = radius * 2 + 1
                kernel = self._create_gaussian_kernel(kernel_size, sigma=radius/3)
                
                # Calculate position to place kernel
                kx_min = max(0, x - radius)
                kx_max = min(width, x + radius + 1)
                ky_min = max(0, y - radius)
                ky_max = min(height, y + radius + 1)
                
                # Adjust kernel range
                kx_start = max(0, radius - x)
                kx_end = kx_start + (kx_max - kx_min)
                ky_start = max(0, radius - y)
                ky_end = ky_start + (ky_max - ky_min)
                
                # Apply kernel
                current_heat[ky_min:ky_max, kx_min:kx_max] += kernel[ky_start:ky_end, kx_start:kx_end]
        
        # Accumulate heat
        self.accumulated_heat += current_heat
        
        # Normalize heat map
        max_val = np.max(self.accumulated_heat)
        if max_val > 0:
            normalized_heat = self.accumulated_heat / max_val
        else:
            normalized_heat = self.accumulated_heat
        
        # Convert to uint8
        heat_uint8 = (normalized_heat * 255).astype(np.uint8)
        
        # Apply colormap
        heat_color = cv2.applyColorMap(heat_uint8, self.colormap)
        
        # Blend with original (optional)
        # You can blend with the original frame if needed
        
        return heat_color
    
    def _create_gaussian_kernel(self, size: int, sigma: float) -> np.ndarray:
        """Create a Gaussian kernel"""
        kernel = np.zeros((size, size), dtype=np.float32)
        center = size // 2
        
        for i in range(size):
            for j in range(size):
                x = i - center
                y = j - center
                kernel[i, j] = np.exp(-(x**2 + y**2) / (2 * sigma**2))
        
        # Normalize
        kernel = kernel / np.max(kernel)
        
        return kernel
    
    def reset(self):
        """Reset accumulated heat map"""
        self.accumulated_heat = None
    
    def get_density_stats(self) -> Dict:
        """Get density statistics"""
        if self.accumulated_heat is None:
            return {
                'mean_density': 0,
                'max_density': 0,
                'active_zones': 0
            }
        
        mean_density = np.mean(self.accumulated_heat)
        max_density = np.max(self.accumulated_heat)
        
        # Count active zones (regions with density > threshold)
        threshold = max_density * 0.3
        active_zones = np.sum(self.accumulated_heat > threshold)
        
        return {
            'mean_density': float(mean_density),
            'max_density': float(max_density),
            'active_zones': int(active_zones)
        }

