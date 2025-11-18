"""
Liveness Detection Module
Detects if face in frame is real (not a photograph/screen)
"""

import cv2
import numpy as np
from typing import Tuple
from src.logger import setup_logger

logger = setup_logger(__name__)


class LivenessDetector:
    """Simple liveness detection using eye blink and motion detection"""

    def __init__(self):
        """Initialize liveness detector"""
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )
        self.eye_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_eye.xml"
        )
        self.blink_threshold = 20
        logger.info("Liveness detector initialized")

    def detect_blink(self, frame: np.ndarray, face_rect: Tuple[int, int, int, int]) -> Tuple[bool, float]:
        """
        Detect eye blink in frame

        Args:
            frame: Input image frame
            face_rect: Face rectangle (x, y, w, h)

        Returns:
            Tuple of (blink_detected, confidence_score)
        """
        try:
            x, y, w, h = face_rect
            roi_face = frame[y : y + h, x : x + w]
            roi_gray = cv2.cvtColor(roi_face, cv2.COLOR_BGR2GRAY)

            eyes = self.eye_cascade.detectMultiScale(roi_gray, scaleFactor=1.1, minNeighbors=5)

            # High blink detection if eyes are not detected (closed eyes)
            blink_detected = len(eyes) < 2
            confidence = 0.8 if blink_detected else 0.3

            return (blink_detected, confidence)
        except Exception as err:
            logger.error(f"Error detecting blink: {err}")
            return (False, 0.0)

    def detect_motion(self, frame1: np.ndarray, frame2: np.ndarray, threshold: int = 5000) -> Tuple[bool, float]:
        """
        Detect motion/movement between frames

        Args:
            frame1: First frame
            frame2: Second frame
            threshold: Pixel difference threshold for motion

        Returns:
            Tuple of (motion_detected, confidence_score)
        """
        try:
            gray1 = cv2.cvtColor(frame1, cv2.COLOR_BGR2GRAY)
            gray2 = cv2.cvtColor(frame2, cv2.COLOR_BGR2GRAY)

            diff = cv2.absdiff(gray1, gray2)
            _, thresh = cv2.threshold(diff, 30, 255, cv2.THRESH_BINARY)
            motion_pixels = cv2.countNonZero(thresh)

            motion_detected = motion_pixels > threshold
            confidence = min(motion_pixels / threshold, 1.0)

            return (motion_detected, confidence)
        except Exception as err:
            logger.error(f"Error detecting motion: {err}")
            return (False, 0.0)

    def detect_face_brightness(self, frame: np.ndarray, face_rect: Tuple[int, int, int, int]) -> Tuple[bool, float]:
        """
        Detect if face has adequate brightness

        Args:
            frame: Input image frame
            face_rect: Face rectangle (x, y, w, h)

        Returns:
            Tuple of (adequate_brightness, confidence_score)
        """
        try:
            x, y, w, h = face_rect
            roi_face = frame[y : y + h, x : x + w]
            roi_gray = cv2.cvtColor(roi_face, cv2.COLOR_BGR2GRAY)

            # Calculate average brightness
            brightness = np.mean(roi_gray)

            # Check if brightness is in acceptable range (not too dark, not too bright)
            adequate = 50 < brightness < 200
            confidence = 1.0 - (abs(brightness - 125) / 125)  # Optimal brightness at 125

            return (adequate, confidence)
        except Exception as err:
            logger.error(f"Error detecting brightness: {err}")
            return (False, 0.0)

    def check_liveness(self, frames: list, face_rects: list) -> Tuple[bool, float]:
        """
        Comprehensive liveness check

        Args:
            frames: List of consecutive frames
            face_rects: List of corresponding face rectangles

        Returns:
            Tuple of (is_alive, liveness_score)
        """
        try:
            if len(frames) < 2 or not face_rects:
                return (False, 0.0)

            scores = []

            # Check motion between frames
            for i in range(len(frames) - 1):
                motion_detected, motion_score = self.detect_motion(frames[i], frames[i + 1])
                scores.append(motion_score)

            # Check blink in last frame
            if face_rects[-1] is not None:
                blink_detected, blink_score = self.detect_blink(frames[-1], face_rects[-1])
                scores.append(blink_score)

            # Check brightness in last frame
            if face_rects[-1] is not None:
                brightness_ok, brightness_score = self.detect_face_brightness(
                    frames[-1], face_rects[-1]
                )
                scores.append(brightness_score)

            if not scores:
                return (False, 0.0)

            # Average score
            liveness_score = np.mean(scores)
            is_alive = liveness_score > 0.5

            return (is_alive, liveness_score)
        except Exception as err:
            logger.error(f"Error checking liveness: {err}")
            return (False, 0.0)
