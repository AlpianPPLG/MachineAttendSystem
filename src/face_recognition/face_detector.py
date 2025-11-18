"""
Face Detection Module
Handles face detection using OpenCV and dlib
"""

import cv2
import numpy as np
from typing import List, Tuple, Optional
from src.logger import setup_logger

logger = setup_logger(__name__)


class FaceDetector:
    """Face detection using OpenCV's pre-trained Haar Cascade classifier"""

    def __init__(self):
        """Initialize face detector with pre-trained cascade classifier"""
        cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        self.face_cascade = cv2.CascadeClassifier(cascade_path)
        logger.info("Face detector initialized")

    def detect_faces(
        self, frame: np.ndarray, scale_factor: float = 1.1, min_neighbors: int = 5
    ) -> List[Tuple[int, int, int, int]]:
        """
        Detect faces in frame

        Args:
            frame: Input image frame (BGR format from OpenCV)
            scale_factor: Scale factor for cascade classifier
            min_neighbors: Minimum neighbors for cascade classifier

        Returns:
            List of face rectangles [(x, y, w, h), ...]
        """
        try:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(
                gray, scaleFactor=scale_factor, minNeighbors=min_neighbors, minSize=(30, 30)
            )
            return list(faces)
        except Exception as err:
            logger.error(f"Error detecting faces: {err}")
            return []

    def draw_face_rectangles(
        self, frame: np.ndarray, faces: List[Tuple[int, int, int, int]], color: Tuple[int, int, int] = (0, 255, 0)
    ) -> np.ndarray:
        """
        Draw rectangles around detected faces

        Args:
            frame: Input image frame
            faces: List of face rectangles
            color: Color in BGR format

        Returns:
            Frame with drawn rectangles
        """
        frame_copy = frame.copy()
        for x, y, w, h in faces:
            cv2.rectangle(frame_copy, (x, y), (x + w, y + h), color, 2)
        return frame_copy

    def get_face_region(
        self, frame: np.ndarray, face_rect: Tuple[int, int, int, int]
    ) -> Optional[np.ndarray]:
        """
        Extract face region from frame

        Args:
            frame: Input image frame
            face_rect: Face rectangle (x, y, w, h)

        Returns:
            Cropped face image or None
        """
        try:
            x, y, w, h = face_rect
            # Add padding for better face encoding
            padding = 20
            x_start = max(0, x - padding)
            y_start = max(0, y - padding)
            x_end = min(frame.shape[1], x + w + padding)
            y_end = min(frame.shape[0], y + h + padding)

            face_region = frame[y_start:y_end, x_start:x_end]
            return face_region if face_region.size > 0 else None
        except Exception as err:
            logger.error(f"Error extracting face region: {err}")
            return None
