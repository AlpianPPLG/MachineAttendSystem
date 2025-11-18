"""
Face Encoding Module
Handles face encoding using face_recognition library
"""

import face_recognition
import cv2
import numpy as np
from typing import List, Optional, Tuple
from src.logger import setup_logger

logger = setup_logger(__name__)


class FaceEncoder:
    """Face encoding using face_recognition library (powered by dlib)"""

    def __init__(self):
        """Initialize face encoder"""
        logger.info("Face encoder initialized")

    def get_face_encodings(self, frame: np.ndarray, face_locations: List = None) -> List[List[float]]:
        """
        Get face encodings from frame

        Args:
            frame: Input image frame (RGB format)
            face_locations: Optional pre-detected face locations

        Returns:
            List of face encodings (128-dimensional vectors)
        """
        try:
            if face_locations is None:
                face_locations = face_recognition.face_locations(
                    frame, model="hog"  # Use HOG model for speed
                )

            if not face_locations:
                return []

            encodings = face_recognition.face_encodings(frame, face_locations)
            return encodings
        except Exception as err:
            logger.error(f"Error getting face encodings: {err}")
            return []

    def encode_face_from_image_path(self, image_path: str) -> Optional[List[float]]:
        """
        Encode face from image file

        Args:
            image_path: Path to image file

        Returns:
            Face encoding (128-dimensional vector) or None
        """
        try:
            image = face_recognition.load_image_file(image_path)
            encodings = self.get_face_encodings(image)

            if encodings:
                return list(encodings[0])
            else:
                logger.warning(f"No face found in image: {image_path}")
                return None
        except Exception as err:
            logger.error(f"Error encoding face from image: {err}")
            return None

    def compare_faces(
        self, encoding1: List[float], encoding2: List[float], tolerance: float = 0.6
    ) -> bool:
        """
        Compare two face encodings

        Args:
            encoding1: First face encoding
            encoding2: Second face encoding
            tolerance: Distance threshold (lower = stricter)

        Returns:
            True if faces match, False otherwise
        """
        try:
            result = face_recognition.compare_faces(
                [encoding1], encoding2, tolerance=tolerance
            )
            return result[0] if result else False
        except Exception as err:
            logger.error(f"Error comparing faces: {err}")
            return False

    def get_face_distance(self, encoding1: List[float], encoding2: List[float]) -> float:
        """
        Get Euclidean distance between two face encodings

        Args:
            encoding1: First face encoding
            encoding2: Second face encoding

        Returns:
            Distance between encodings (lower = more similar)
        """
        try:
            distance = face_recognition.face_distance([encoding1], encoding2)
            return float(distance[0]) if distance.size > 0 else 1.0
        except Exception as err:
            logger.error(f"Error calculating face distance: {err}")
            return 1.0

    def find_matching_face(
        self, test_encoding: List[float], known_encodings: dict, tolerance: float = 0.6
    ) -> Tuple[Optional[int], float]:
        """
        Find matching face from known encodings

        Args:
            test_encoding: Encoding to test
            known_encodings: Dict of {employee_id: encoding}
            tolerance: Distance threshold

        Returns:
            Tuple of (matched_employee_id, confidence_score) or (None, 0.0)
        """
        try:
            best_match_id = None
            best_distance = 1.0

            for emp_id, encoding in known_encodings.items():
                distance = self.get_face_distance(test_encoding, encoding)
                if distance < best_distance:
                    best_distance = distance
                    best_match_id = emp_id if distance <= tolerance else None

            confidence = 1.0 - best_distance  # Convert distance to confidence score
            return (best_match_id, confidence)
        except Exception as err:
            logger.error(f"Error finding matching face: {err}")
            return (None, 0.0)
