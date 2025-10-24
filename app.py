"""
FastAPI Backend Server for AI Traffic Intelligence System
Real-time video streaming with WebSocket support
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import cv2
import base64
import asyncio
import json
from typing import List

from detection import TrafficDetector
from tracking import ObjectTracker
from spatial_mapping import SpatialMapper
from heatmap import HeatMapGenerator
from adaptive_threshold import AdaptiveThreshold

app = FastAPI(title="AI Traffic Intelligence System")

# Don't mount static files to avoid conflicts
# app.mount("/static", StaticFiles(directory="frontend"), name="static")

# Initialize components lazily
detector = None
tracker = None
spatial_mapper = None
heatmap_gen = None
adaptive_threshold = None

def initialize_components():
    """Initialize components on first use"""
    global detector, tracker, spatial_mapper, heatmap_gen, adaptive_threshold
    if detector is None:
        detector = TrafficDetector()
        tracker = ObjectTracker()
        spatial_mapper = SpatialMapper()
        heatmap_gen = HeatMapGenerator()
        adaptive_threshold = AdaptiveThreshold()

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: dict, websocket: WebSocket):
        await websocket.send_json(message)

manager = ConnectionManager()

@app.get("/test")
async def test():
    """Test endpoint"""
    return {"message": "Server is working"}

@app.get("/")
async def get_index():
    """Serve the main HTML page"""
    try:
        import os
        file_path = os.path.join("frontend", "index.html")
        print(f"Reading file: {file_path}")
        print(f"File exists: {os.path.exists(file_path)}")
        
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
            print(f"Content length: {len(content)}")
            return HTMLResponse(content=content)
    except FileNotFoundError as e:
        print(f"FileNotFoundError: {e}")
        return HTMLResponse(content="<h1>Frontend not found. Please ensure frontend/index.html exists.</h1>", status_code=404)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return HTMLResponse(content=f"<h1>Error loading page: {str(e)}</h1>", status_code=500)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time video streaming"""
    await manager.connect(websocket)
    
    try:
        # Initialize components if not already done
        initialize_components()
        
        # Initialize camera
        cap = cv2.VideoCapture(0)  # Use 0 for default webcam
        
        if not cap.isOpened():
            await websocket.send_json({
                "type": "error",
                "message": "Failed to open camera"
            })
            return
        
        # Set camera properties
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        cap.set(cv2.CAP_PROP_FPS, 30)
        
        frame_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # Get adaptive confidence threshold
            conf_threshold = adaptive_threshold.get_threshold()
            
            # Run detection
            detections = detector.detect(frame, conf_threshold=conf_threshold)
            
            # Track objects
            tracked_objects = tracker.update(detections, frame)
            
            # Generate bird-eye view
            bird_eye_frame = spatial_mapper.transform(frame, tracked_objects)
            
            # Generate heat map
            heat_map = heatmap_gen.generate(tracked_objects, frame.shape[:2])
            
            # Draw detections on frame
            annotated_frame = detector.draw_results(frame, tracked_objects)
            
            # Calculate statistics
            stats = tracker.get_statistics()
            
            # Encode frame as base64
            _, buffer = cv2.imencode('.jpg', annotated_frame)
            frame_base64 = base64.b64encode(buffer).decode('utf-8')
            
            # Encode bird-eye view
            _, bird_buffer = cv2.imencode('.jpg', bird_eye_frame)
            bird_base64 = base64.b64encode(bird_buffer).decode('utf-8')
            
            # Encode heat map
            _, heat_buffer = cv2.imencode('.jpg', heat_map)
            heat_base64 = base64.b64encode(heat_buffer).decode('utf-8')
            
            # Send data to client
            await websocket.send_json({
                "type": "frame",
                "frame": frame_base64,
                "bird_eye": bird_base64,
                "heat_map": heat_base64,
                "stats": stats,
                "conf_threshold": conf_threshold
            })
            
            # Update adaptive threshold
            adaptive_threshold.update(detections)
            
            # Small delay to prevent overwhelming the client
            await asyncio.sleep(0.033)  # ~30 FPS
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        cap.release()
    except Exception as e:
        print(f"Error: {e}")
        await websocket.send_json({
            "type": "error",
            "message": str(e)
        })

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "AI Traffic Intelligence System"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

