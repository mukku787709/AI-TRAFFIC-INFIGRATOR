"""
Configuration file for AI Traffic Intelligence System
"""

# Camera Settings
CAMERA_INDEX = 0  # Change to 1, 2, etc. if using external cameras
CAMERA_WIDTH = 1280
CAMERA_HEIGHT = 720
CAMERA_FPS = 30

# YOLOv8 Model Settings
MODEL_PATH = 'yolov8n.pt'  # Options: yolov8n.pt (nano), yolov8s.pt (small), yolov8m.pt (medium)
CONFIDENCE_THRESHOLD = 0.5

# Tracking Settings
MAX_TRACK_DISTANCE = 100.0
MAX_TRACK_AGE = 30  # Frames to keep lost tracks
MIN_HITS_TO_CONFIRM = 3

# Spatial Mapping Settings
BIRD_EYE_ENABLED = True
SOURCE_POINTS = [
    [50, 480],      # Bottom-left
    [630, 480],     # Bottom-right
    [630, 200],     # Top-right
    [50, 200]       # Top-left
]

DESTINATION_POINTS = [
    [50, 480],      # Bottom-left
    [630, 480],     # Bottom-right
    [630, 50],      # Top-right
    [50, 50]        # Top-left
]

# Heat Map Settings
HEAT_MAP_DECAY_RATE = 0.95
HEAT_MAP_KERNEL_SIZE = 50

# Adaptive Threshold Settings
ADAPTIVE_THRESHOLD_ENABLED = True
INITIAL_THRESHOLD = 0.5
MIN_THRESHOLD = 0.2
MAX_THRESHOLD = 0.8
MIN_DETECTIONS = 3
MAX_DETECTIONS = 15
STABILITY_WINDOW = 10

# Server Settings
SERVER_HOST = '0.0.0.0'
SERVER_PORT = 8000
WEBSOCKET_PATH = '/ws'

# UI Settings
UI_THEME = 'dark'  # Options: 'dark', 'light'
SHOW_TRACK_ID = True
SHOW_CONFIDENCE = True

# Performance Settings
FRAME_SKIP = 0  # Skip every N frames for better performance (0 = no skip)
ENABLE_GPU = True  # Use GPU if available

# Traffic Classes
TRAFFIC_CLASSES = {
    'car': ['car', 'truck', 'bus', 'van'],
    'rickshaw': ['auto-rickshaw'],
    'motorcycle': ['motorcycle', 'motorbike'],
    'bicycle': ['bicycle', 'bike'],
    'person': ['person']
}

# Colors for Visualization
CLASS_COLORS = {
    'car': (0, 255, 0),           # Green
    'rickshaw': (255, 0, 0),     # Blue
    'motorcycle': (0, 165, 255),  # Orange
    'bicycle': (255, 0, 255),     # Magenta
    'person': (0, 0, 255)         # Red
}

