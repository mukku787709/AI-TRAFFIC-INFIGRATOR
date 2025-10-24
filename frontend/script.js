// WebSocket connection and real-time video streaming
let ws = null;
let isDetecting = false;
let frameCount = 0;
let startTime = Date.now();

// Connect to WebSocket server
function connectWebSocket() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.hostname}:8000/ws`;
    
    ws = new WebSocket(wsUrl);
    
    ws.onopen = function() {
        console.log('WebSocket connected');
        updateStatus('Connected', 'green');
    };
    
    ws.onmessage = function(event) {
        const data = JSON.parse(event.data);
        
        if (data.type === 'frame') {
            // Update main video
            document.getElementById('mainVideo').src = 'data:image/jpeg;base64,' + data.frame;
            
            // Update bird-eye view
            document.getElementById('birdEyeView').src = 'data:image/jpeg;base64,' + data.bird_eye;
            
            // Update heat map
            document.getElementById('heatMap').src = 'data:image/jpeg;base64,' + data.heat_map;
            
            // Update statistics
            updateStatistics(data.stats);
            
            // Update confidence threshold
            document.getElementById('confidenceLevel').textContent = data.conf_threshold.toFixed(2);
            
            // Update FPS
            updateFPS();
        } else if (data.type === 'error') {
            console.error('Error:', data.message);
            updateStatus('Error: ' + data.message, 'red');
        }
    };
    
    ws.onclose = function() {
        console.log('WebSocket disconnected');
        updateStatus('Disconnected', 'red');
        
        // Try to reconnect after 3 seconds
        if (isDetecting) {
            setTimeout(connectWebSocket, 3000);
        }
    };
    
    ws.onerror = function(error) {
        console.error('WebSocket error:', error);
        updateStatus('Connection Error', 'red');
    };
}

// Update connection status
function updateStatus(text, color) {
    document.getElementById('status-text').textContent = text;
    const indicator = document.getElementById('status-indicator');
    indicator.style.backgroundColor = color === 'green' ? '#10b981' : '#ef4444';
    
    if (color === 'green') {
        indicator.classList.add('pulse-ring');
    } else {
        indicator.classList.remove('pulse-ring');
    }
}

// Update statistics
function updateStatistics(stats) {
    // Update total objects
    document.getElementById('totalObjects').textContent = stats.total_objects || 0;
    
    // Update class counts
    const classCounts = stats.class_counts || {};
    document.getElementById('carCount').textContent = classCounts.car || 0;
    document.getElementById('motorcycleCount').textContent = classCounts.motorcycle || 0;
    document.getElementById('rickshawCount').textContent = classCounts.rickshaw || 0;
    document.getElementById('bicycleCount').textContent = classCounts.bicycle || 0;
    document.getElementById('personCount').textContent = classCounts.person || 0;
    
    // Update total tracks
    document.getElementById('totalTracks').textContent = stats.total_tracks || 0;
}

// Update FPS counter
function updateFPS() {
    frameCount++;
    const elapsed = (Date.now() - startTime) / 1000;
    const fps = (frameCount / elapsed).toFixed(1);
    document.getElementById('fpsCounter').textContent = fps + ' FPS';
}

// Start detection
function startDetection() {
    if (ws && ws.readyState === WebSocket.OPEN) {
        isDetecting = true;
        document.getElementById('startBtn').disabled = true;
        document.getElementById('startBtn').classList.add('cursor-not-allowed', 'opacity-50');
        document.getElementById('stopBtn').disabled = false;
        document.getElementById('stopBtn').classList.remove('cursor-not-allowed', 'opacity-50');
        document.getElementById('stopBtn').classList.add('bg-gradient-to-r', 'from-red-500', 'to-pink-600', 'hover:shadow-lg', 'hover:scale-105');
        
        updateStatus('Detecting...', 'green');
        
        // Reset FPS counter
        frameCount = 0;
        startTime = Date.now();
    } else {
        alert('Please wait for connection to establish...');
    }
}

// Stop detection
function stopDetection() {
    isDetecting = false;
    document.getElementById('startBtn').disabled = false;
    document.getElementById('startBtn').classList.remove('cursor-not-allowed', 'opacity-50');
    document.getElementById('stopBtn').disabled = true;
    document.getElementById('stopBtn').classList.add('cursor-not-allowed', 'opacity-50');
    document.getElementById('stopBtn').classList.remove('bg-gradient-to-r', 'from-red-500', 'to-pink-600', 'hover:shadow-lg', 'hover:scale-105');
    
    // Reset video displays
    document.getElementById('mainVideo').src = 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" width="640" height="480"%3E%3Crect fill="%23111" width="640" height="480"/%3E%3Ctext fill="%23333" x="50%25" y="50%25" text-anchor="middle" dominant-baseline="middle" font-family="monospace" font-size="20"%3EDetection Stopped%3C/text%3E%3C/svg%3E';
    document.getElementById('birdEyeView').src = 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" width="640" height="480"%3E%3Crect fill="%23111" width="640" height="480"/%3E%3Ctext fill="%23333" x="50%25" y="50%25" text-anchor="middle" dominant-baseline="middle" font-family="monospace" font-size="20"%3EDetection Stopped%3C/text%3E%3C/svg%3E';
    document.getElementById('heatMap').src = 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" width="640" height="480"%3E%3Crect fill="%23111" width="640" height="480"/%3E%3Ctext fill="%23333" x="50%25" y="50%25" text-anchor="middle" dominant-baseline="middle" font-family="monospace" font-size="20"%3EDetection Stopped%3C/text%3E%3C/svg%3E';
    
    // Reset statistics
    document.getElementById('totalObjects').textContent = '0';
    document.getElementById('carCount').textContent = '0';
    document.getElementById('motorcycleCount').textContent = '0';
    document.getElementById('rickshawCount').textContent = '0';
    document.getElementById('bicycleCount').textContent = '0';
    document.getElementById('personCount').textContent = '0';
    document.getElementById('totalTracks').textContent = '0';
    document.getElementById('fpsCounter').textContent = '0 FPS';
    
    updateStatus('Stopped', 'yellow');
}

// Initialize on page load
window.addEventListener('load', function() {
    console.log('Initializing AI Traffic Intelligence System...');
    connectWebSocket();
});

// Handle page visibility for performance
document.addEventListener('visibilitychange', function() {
    if (document.hidden) {
        // Page is hidden, pause some operations
        console.log('Page hidden');
    } else {
        // Page is visible, resume operations
        console.log('Page visible');
    }
});

// Smooth animations for statistics
function animateValue(element, start, end, duration) {
    let startTimestamp = null;
    const step = (timestamp) => {
        if (!startTimestamp) startTimestamp = timestamp;
        const progress = Math.min((timestamp - startTimestamp) / duration, 1);
        element.textContent = Math.floor(progress * (end - start) + start);
        if (progress < 1) {
            window.requestAnimationFrame(step);
        }
    };
    window.requestAnimationFrame(step);
}

