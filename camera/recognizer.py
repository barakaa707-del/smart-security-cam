"""
Yüz Tanıma Modülü
face_recognition kütüphanesi (dlib tabanlı)
"""

import os
import pickle
import logging
import numpy as np
import face_recognition
from PIL import Image
from config import (KNOWN_FACES_DIR, ENCODINGS_FILE,
                    FACE_TOLERANCE, FACE_MODEL)

logger = logging.getLogger(__name__)


class FaceRecognizer:
    def __init__(self):
        self.known_encodings = []
        self.known_names     = []
        self.load_encodings()

    def load_encodings(self):
        """Kaydedilmiş yüz kodlamalarını yükle"""
        if os.path.exists(ENCODINGS_FILE):
            with open(ENCODINGS_FILE, 'rb') as f:
                data = pickle.load(f)
                self.known_encodings = data['encodings']
                self.known_names     = data['names']
            logger.info(f"{len(self.known_names)} kişi yüklendi: {self.known_names}")
        else:
            logger.warning("Yüz kodlama dosyası bulunamadı. --encode parametresiyle oluşturun.")

    def encode_known_faces(self):
        """known_faces/ klasöründeki tüm yüzleri kodla ve kaydet"""
        encodings, names = [], []
        for filename in os.listdir(KNOWN_FACES_DIR):
            if not filename.lower().endswith(('.jpg', '.jpeg', '.png')):
                continue
            name = os.path.splitext(filename)[0]
            path = os.path.join(KNOWN_FACES_DIR, filename)
            try:
                img  = face_recognition.load_image_file(path)
                encs = face_recognition.face_encodings(img)
                if encs:
                    encodings.append(encs[0])
                    names.append(name)
                    logger.info(f"✅ Kodlandı: {name}")
                else:
                    logger.warning(f"⚠️  Yüz bulunamadı: {filename}")
            except Exception as e:
                logger.error(f"Hata ({filename}): {e}")

        with open(ENCODINGS_FILE, 'wb') as f:
            pickle.dump({'encodings': encodings, 'names': names}, f)
        self.known_encodings = encodings
        self.known_names     = names
        logger.info(f"✅ {len(names)} yüz kodlandı ve kaydedildi.")

    def recognize(self, frame):
        """
        Karedeki yüzleri tanı.
        Dönüş: list of {'name': str, 'known': bool, 'location': tuple}
        """
        rgb   = frame[:, :, ::-1]   # BGR → RGB
        locs  = face_recognition.face_locations(rgb, model=FACE_MODEL)
        encs  = face_recognition.face_encodings(rgb, locs)

        results = []
        for enc, loc in zip(encs, locs):
            name, known = "Tanınmayan", False
            if self.known_encodings:
                matches   = face_recognition.compare_faces(self.known_encodings, enc, FACE_TOLERANCE)
                distances = face_recognition.face_distance(self.known_encodings, enc)
                best_idx  = int(np.argmin(distances))
                if matches[best_idx]:
                    name  = self.known_names[best_idx]
                    known = True
            results.append({'name': name, 'known': known, 'location': loc})
            logger.info(f"Yüz: {name} ({'tanındı' if known else 'TANIMADI'})")

        return results

    def draw_faces(self, frame, faces):
        """Yüzleri kutu ve isimle işaretle"""
        for face in faces:
            top, right, bottom, left = face['location']
            color = (0, 255, 0) if face['known'] else (0, 0, 255)
            cv2_frame = frame
            import cv2
            cv2.rectangle(cv2_frame, (left, top), (right, bottom), color, 2)
            cv2.rectangle(cv2_frame, (left, bottom-30), (right, bottom), color, cv2.FILLED)
            cv2.putText(cv2_frame, face['name'], (left+6, bottom-8),
                        cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
        return frame
