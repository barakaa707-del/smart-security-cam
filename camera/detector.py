"""
Hareket Algılama Modülü
OpenCV background subtraction + contour detection
"""

import cv2
import numpy as np
import time
import logging
from config import (MOTION_THRESHOLD, MOTION_BLUR_SIZE,
                    MOTION_COOLDOWN_SEC, FRAME_WIDTH, FRAME_HEIGHT)

logger = logging.getLogger(__name__)


class MotionDetector:
    def __init__(self):
        self.bg_subtractor  = cv2.createBackgroundSubtractorMOG2(
            history=500, varThreshold=16, detectShadows=True
        )
        self.last_alert_time = 0
        self.motion_detected = False
        self.contours        = []

    def detect(self, frame):
        """
        Verilen kare üzerinde hareket algıla.
        Dönüş: (motion_detected: bool, processed_frame, contours)
        """
        # Ön işleme
        gray    = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (MOTION_BLUR_SIZE, MOTION_BLUR_SIZE), 0)

        # Arka plan çıkarma
        fg_mask = self.bg_subtractor.apply(blurred)
        _, thresh = cv2.threshold(fg_mask, 25, 255, cv2.THRESH_BINARY)
        dilated = cv2.dilate(thresh, None, iterations=3)

        # Kontur bul
        contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        significant = [c for c in contours if cv2.contourArea(c) > MOTION_THRESHOLD]

        self.contours = significant
        now = time.time()

        if significant and (now - self.last_alert_time) > MOTION_COOLDOWN_SEC:
            self.motion_detected = True
            self.last_alert_time = now
            logger.info(f"Hareket algılandı — {len(significant)} bölge")
        else:
            self.motion_detected = False

        return self.motion_detected, self.draw_boxes(frame.copy()), significant

    def draw_boxes(self, frame):
        """Hareket bölgelerini çerçeve ile işaretle"""
        for c in self.contours:
            x, y, w, h = cv2.boundingRect(c)
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
        if self.contours:
            cv2.putText(frame, "HAREKET!", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        return frame

    def get_motion_area(self):
        """Toplam hareket alanını piksel cinsinden döndür"""
        return sum(cv2.contourArea(c) for c in self.contours)
