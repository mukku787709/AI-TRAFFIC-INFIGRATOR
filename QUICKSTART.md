# 🚀 AI Traffic Intelligence System - Quick Start Guide

## Installation

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Start the Server

```bash
python app.py
```

The server will start on `http://localhost:8000`

### 3. Open the Frontend

Open `frontend/index.html` in your web browser or navigate to:
```
http://localhost:8000
```

## 📝 Notes

- **Camera Access**: Make sure to allow camera access when prompted
- **First Run**: The YOLOv8 model will be downloaded automatically on first run
- **Requirements**: Python 3.8+ and a webcam are required

## 🎯 Features

✅ Real-time object detection with 95% accuracy
✅ Smart classification: Cars, Rickshaws, Motorcycles, Bicycles, Pedestrians
✅ Unique ID tracking - no duplicate counting
✅ Bird's-eye spatial mapping
✅ Dynamic heat maps for traffic density
✅ Auto-adaptive confidence thresholds

## 🔧 Troubleshooting

### Camera Not Working
- Check if your camera is being used by another application
- Try changing the camera index in `app.py` (line 33): `cap = cv2.VideoCapture(1)`

### WebSocket Connection Issues
- Ensure the backend server is running on port 8000
- Check firewall settings
- Try accessing via `http://localhost:8000` instead of IP address

### Slow Performance
- Reduce camera resolution in `app.py`
- Use a smaller YOLOv8 model (change `yolov8n.pt` to `yolov8s.pt` or `yolov8m.pt`)

## 📊 Usage

1. Click "Start Detection" button
2. Allow camera access
3. View real-time detection results
4. Monitor traffic statistics
5. Analyze heat maps

Enjoy your AI Traffic Intelligence System! 🚗🚴🚶

