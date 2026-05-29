"""
Smart Security Camera — Ana Uygulama
Kullanım:
  python main.py           # Normal çalıştır
  python main.py --encode  # Yüzleri kodla
  python main.py --test    # Kamera testi
"""

import cv2
import os
import sys
import time
import logging
import argparse
import threading
from datetime import datetime

import config
from camera.detector   import MotionDetector
from camera.recognizer import FaceRecognizer
from notifications     import telegram_bot, email_sender
from web.dashboard     import app as web_app, state

# ─── Logging ──────────────────────────────────────────────────────────────────
os.makedirs(config.LOGS_DIR, config.RECORDINGS_DIR, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(os.path.join(config.LOGS_DIR, 'security.log'))
    ]
)
logger = logging.getLogger('main')

os.makedirs(config.RECORDINGS_DIR, exist_ok=True)
os.makedirs(config.LOGS_DIR, exist_ok=True)
os.makedirs(config.KNOWN_FACES_DIR, exist_ok=True)


def is_quiet_hours():
    if not config.QUIET_HOURS_ENABLED:
        return False
    h = datetime.now().hour
    s, e = config.QUIET_HOUR_START, config.QUIET_HOUR_END
    return (s <= h or h < e) if s > e else (s <= h < e)


def save_snapshot(frame):
    ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(config.RECORDINGS_DIR, f"snap_{ts}.jpg")
    cv2.imwrite(path, frame)
    return path


def add_event(message):
    state['events'].append({
        'time':    datetime.now().strftime('%H:%M:%S'),
        'message': message
    })
    if len(state['events']) > 200:
        state['events'].pop(0)


def run_camera():
    logger.info("Kamera başlatılıyor...")
    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH,  config.FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
    cap.set(cv2.CAP_PROP_FPS, config.FPS)

    if not cap.isOpened():
        logger.error("Kamera açılamadı!")
        sys.exit(1)

    detector   = MotionDetector()
    recognizer = FaceRecognizer() if config.FACE_RECOGNITION_ENABLED else None

    face_check_interval = 2.0   # Yüz tanıma her 2 sn
    last_face_check     = 0
    last_notification   = 0
    notif_cooldown      = 30    # Bildirimler arası min. süre (sn)

    logger.info("✅ Sistem hazır. Dashboard: http://0.0.0.0:5000")

    while True:
        ret, frame = cap.read()
        if not ret:
            logger.warning("Kare okunamadı, yeniden bağlanılıyor...")
            time.sleep(1)
            continue

        if config.FLIP_HORIZONTAL: frame = cv2.flip(frame, 1)
        if config.FLIP_VERTICAL:   frame = cv2.flip(frame, 0)

        # Zaman damgası ekle
        ts_text = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
        cv2.putText(frame, ts_text, (10, frame.shape[0]-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 1)

        # Hareket algıla
        motion, annotated, _ = detector.detect(frame)
        state['motion'] = motion
        state['frame']  = annotated

        now = time.time()

        if motion:
            state['stats']['total_motion'] += 1
            add_event("🏃 Hareket algılandı")

            snapshot_path = save_snapshot(frame) if config.SAVE_SNAPSHOTS else None

            # Bildirim (cooldown kontrolü)
            if not is_quiet_hours() and (now - last_notification) > notif_cooldown:
                last_notification = now
                area = detector.get_motion_area()
                if config.TELEGRAM_ENABLED:
                    threading.Thread(target=telegram_bot.alert_motion,
                                     args=(snapshot_path, area), daemon=True).start()
                if config.EMAIL_ENABLED:
                    threading.Thread(target=email_sender.alert_motion,
                                     args=(snapshot_path, area), daemon=True).start()

        # Yüz tanıma (her 2 sn'de bir)
        if recognizer and motion and (now - last_face_check) > face_check_interval:
            last_face_check = now
            faces = recognizer.recognize(frame)
            state['faces'] = faces
            state['stats']['total_faces'] += len(faces)

            for face in faces:
                if not face['known']:
                    state['stats']['unknown_faces'] += 1
                    add_event(f"⚠️ Tanınmayan yüz tespit edildi")
                    if not is_quiet_hours() and config.UNKNOWN_FACE_ALERT:
                        snap = save_snapshot(frame) if config.SAVE_SNAPSHOTS else None
                        if config.TELEGRAM_ENABLED:
                            threading.Thread(target=telegram_bot.alert_unknown_face,
                                             args=(snap,), daemon=True).start()
                        if config.EMAIL_ENABLED:
                            threading.Thread(target=email_sender.alert_unknown_face,
                                             args=(snap,), daemon=True).start()
                else:
                    add_event(f"✅ Tanındı: {face['name']}")

            if faces:
                state['frame'] = recognizer.draw_faces(annotated, faces)
        elif not motion:
            state['faces'] = []

    cap.release()


def main():
    parser = argparse.ArgumentParser(description='Smart Security Camera')
    parser.add_argument('--encode', action='store_true', help='Yüzleri kodla')
    parser.add_argument('--test',   action='store_true', help='Kamera testi')
    args = parser.parse_args()

    if args.encode:
        from camera.recognizer import FaceRecognizer
        FaceRecognizer().encode_known_faces()
        return

    if args.test:
        cap = cv2.VideoCapture(config.CAMERA_INDEX)
        ret, frame = cap.read()
        if ret:
            cv2.imwrite('camera_test.jpg', frame)
            print("✅ Kamera çalışıyor. camera_test.jpg kaydedildi.")
        else:
            print("❌ Kamera açılamadı.")
        cap.release()
        return

    # Kamera thread'i
    cam_thread = threading.Thread(target=run_camera, daemon=True)
    cam_thread.start()

    # Web dashboard (ana thread)
    logger.info(f"🌐 Web dashboard: http://0.0.0.0:{config.WEB_PORT}")
    web_app.run(host=config.WEB_HOST, port=config.WEB_PORT,
                debug=False, threaded=True, use_reloader=False)


if __name__ == '__main__':
    main()
