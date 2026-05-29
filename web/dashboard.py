"""
Web Dashboard — Flask + canlı video akışı (MJPEG)
"""

import cv2
import json
import os
import logging
from datetime import datetime
from flask import Flask, Response, render_template, jsonify
from config import WEB_HOST, WEB_PORT, WEB_DEBUG, RECORDINGS_DIR, LOGS_DIR

logger = logging.getLogger(__name__)
app = Flask(__name__)

# Paylaşılan durum (main.py tarafından güncellenir)
state = {
    'frame':         None,
    'motion':        False,
    'faces':         [],
    'events':        [],
    'stats': {
        'total_motion': 0,
        'total_faces':  0,
        'unknown_faces': 0,
        'uptime_start': datetime.now().isoformat()
    }
}


def generate_frames():
    """MJPEG stream üret"""
    while True:
        if state['frame'] is not None:
            _, buffer = cv2.imencode('.jpg', state['frame'], [cv2.IMWRITE_JPEG_QUALITY, 70])
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' +
                   buffer.tobytes() + b'\r\n')


@app.route('/')
def index():
    return render_template('dashboard.html')


@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/api/status')
def status():
    return jsonify({
        'motion':   state['motion'],
        'faces':    state['faces'],
        'stats':    state['stats'],
        'time':     datetime.now().strftime('%H:%M:%S')
    })


@app.route('/api/events')
def events():
    return jsonify(state['events'][-50:])


@app.route('/api/snapshots')
def snapshots():
    files = []
    if os.path.exists(RECORDINGS_DIR):
        for f in sorted(os.listdir(RECORDINGS_DIR), reverse=True)[:20]:
            if f.endswith('.jpg'):
                files.append({'name': f, 'url': f'/recordings/{f}'})
    return jsonify(files)


def run(shared_state):
    """Ana uygulamadan çağrılır — shared_state referansı paylaşılır"""
    state.update(shared_state)
    app.run(host=WEB_HOST, port=WEB_PORT, debug=WEB_DEBUG,
            threaded=True, use_reloader=False)
