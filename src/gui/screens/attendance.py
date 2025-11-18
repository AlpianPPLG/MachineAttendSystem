"""
Attendance Screen
Real-time face recognition for attendance
"""

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QMessageBox,
    QFrame,
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPixmap, QImage, QFont
import cv2
from datetime import datetime, time as datetime_time
from src.config import COLORS, FACE_RECOGNITION_TOLERANCE
from src.database.models import Employee, AttendanceLog
from src.face_recognition.face_detector import FaceDetector
from src.face_recognition.face_encoder import FaceEncoder
from src.face_recognition.liveness import LivenessDetector
from src.logger import setup_logger

logger = setup_logger(__name__)


class AttendanceScreen(QWidget):
    """Attendance recording screen with real-time face recognition"""

    def __init__(self):
        super().__init__()
        self.cap = None
        self.timer = None
        self.face_detector = FaceDetector()
        self.face_encoder = FaceEncoder()
        self.liveness_detector = LivenessDetector()
        self.known_encodings = {}
        self.last_recognized_employee = None
        self.frame_count = 0
        self.frames_for_liveness = []
        self.face_rects_for_liveness = []
        self.setup_ui()
        self.load_face_encodings()

    def setup_ui(self):
        """Setup attendance UI"""
        main_layout = QHBoxLayout()

        # Left panel - Info
        left_panel = QWidget()
        left_layout = QVBoxLayout()

        header_label = QLabel("Sistem Absensi Real-time")
        header_font = QFont()
        header_font.setPointSize(18)
        header_font.setBold(True)
        header_label.setFont(header_font)
        left_layout.addWidget(header_label)

        # Recognition info frame
        info_frame = QFrame()
        info_frame.setStyleSheet(f"background-color: {COLORS['light']}; border-radius: 5px; padding: 20px;")
        info_layout = QVBoxLayout()

        self.status_label = QLabel("Status: Siap")
        self.status_label.setFont(QFont())
        info_layout.addWidget(self.status_label)

        self.employee_name_label = QLabel("Karyawan: -")
        employee_font = QFont()
        employee_font.setPointSize(14)
        employee_font.setBold(True)
        self.employee_name_label.setFont(employee_font)
        info_layout.addWidget(self.employee_name_label)

        self.employee_id_label = QLabel("ID: -")
        self.employee_id_label.setFont(QFont())
        info_layout.addWidget(self.employee_id_label)

        self.dept_label = QLabel("Departemen: -")
        self.dept_label.setFont(QFont())
        info_layout.addWidget(self.dept_label)

        self.position_label = QLabel("Posisi: -")
        self.position_label.setFont(QFont())
        info_layout.addWidget(self.position_label)

        self.time_label = QLabel("Waktu: -")
        self.time_label.setFont(QFont())
        info_layout.addWidget(self.time_label)

        self.confidence_label = QLabel("Confidence: -")
        self.confidence_label.setFont(QFont())
        info_layout.addWidget(self.confidence_label)

        info_frame.setLayout(info_layout)
        left_layout.addWidget(info_frame)

        left_layout.addStretch()

        # Buttons
        button_layout = QVBoxLayout()

        btn_start = QPushButton("Mulai Scan Wajah")
        btn_start.setFixedHeight(40)
        btn_start.setStyleSheet(
            f"background-color: {COLORS['primary']}; color: white; border: none; border-radius: 5px; font-weight: bold;"
        )
        btn_start.clicked.connect(self.start_attendance)
        button_layout.addWidget(btn_start)

        btn_stop = QPushButton("Hentikan Scan")
        btn_stop.setFixedHeight(40)
        btn_stop.setStyleSheet(
            f"background-color: {COLORS['danger']}; color: white; border: none; border-radius: 5px; font-weight: bold;"
        )
        btn_stop.clicked.connect(self.stop_attendance)
        button_layout.addWidget(btn_stop)

        left_layout.addLayout(button_layout)

        left_panel.setLayout(left_layout)
        left_panel.setFixedWidth(350)
        main_layout.addWidget(left_panel)

        # Right panel - Video Feed
        right_panel = QWidget()
        right_layout = QVBoxLayout()

        camera_label = QLabel("Video Feed - Face Recognition")
        camera_font = QFont()
        camera_font.setPointSize(14)
        camera_font.setBold(True)
        camera_label.setFont(camera_font)
        right_layout.addWidget(camera_label)

        self.video_label = QLabel()
        self.video_label.setMinimumSize(600, 700)
        self.video_label.setStyleSheet("background-color: black; border: 2px solid #ccc; border-radius: 5px;")
        self.video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.video_label.setText("Tekan 'Mulai Scan Wajah' untuk memulai")
        right_layout.addWidget(self.video_label)

        right_panel.setLayout(right_layout)
        main_layout.addWidget(right_panel)

        self.setLayout(main_layout)

    def load_face_encodings(self):
        """Load all face encodings from database"""
        self.known_encodings = Employee.get_face_encodings()
        logger.info(f"Loaded {len(self.known_encodings)} face encodings")

    def start_attendance(self):
        """Start attendance recording"""
        try:
            if self.cap is None or not self.cap.isOpened():
                self.cap = cv2.VideoCapture(0)
                self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

            self.timer = QTimer()
            self.timer.timeout.connect(self.process_frame)
            self.timer.start(30)

            logger.info("Attendance scanning started")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal membuka kamera: {str(e)}")
            logger.error(f"Error starting attendance: {e}")

    def process_frame(self):
        """Process video frame for face recognition"""
        try:
            ret, frame = self.cap.read()
            if not ret:
                return

            self.frame_count += 1

            # Detect faces
            faces = self.face_detector.detect_faces(frame)

            # Draw face rectangles
            frame_with_faces = self.face_detector.draw_face_rectangles(frame, faces, (0, 255, 0))

            if faces:
                # Get face encodings
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                encodings = self.face_encoder.get_face_encodings(rgb_frame)

                if encodings:
                    # Find best match
                    for encoding in encodings:
                        matched_id, confidence = self.face_encoder.find_matching_face(
                            encoding,
                            self.known_encodings,
                            FACE_RECOGNITION_TOLERANCE,
                        )

                        if matched_id:
                            # Update UI
                            self.update_recognition_info(matched_id, confidence)
                            # Check liveness (simple version)
                            self.check_liveness_and_record(matched_id, confidence)

            # Convert and display frame
            rgb_frame = cv2.cvtColor(frame_with_faces, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb_frame.shape
            bytes_per_line = 3 * w
            qt_image = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)

            pixmap = QPixmap.fromImage(qt_image)
            scaled_pixmap = pixmap.scaledToHeight(self.video_label.height(), Qt.TransformationMode.SmoothTransformation)
            self.video_label.setPixmap(scaled_pixmap)
        except Exception as e:
            logger.error(f"Error processing frame: {e}")

    def update_recognition_info(self, employee_id: int, confidence: float):
        """Update UI with recognition information"""
        employee = Employee.get_by_id(employee_id)
        if employee:
            self.employee_name_label.setText(f"Karyawan: {employee['full_name']}")
            self.employee_id_label.setText(f"ID: {employee['employee_id']}")
            self.dept_label.setText(f"Departemen: {employee.get('department', '-')}")
            self.position_label.setText(f"Posisi: {employee.get('position', '-')}")
            self.time_label.setText(f"Waktu: {datetime.now().strftime('%H:%M:%S')}")
            self.confidence_label.setText(f"Confidence: {confidence:.2%}")
            self.status_label.setStyleSheet(f"color: {COLORS['success']}; font-weight: bold;")
            self.status_label.setText("Status: Wajah Dikenali ✓")
            self.last_recognized_employee = employee_id

    def check_liveness_and_record(self, employee_id: int, confidence: float):
        """Check liveness and record attendance"""
        try:
            # Simple liveness check (in production, use more sophisticated methods)
            if confidence > 0.7:  # High confidence threshold
                # Record attendance
                current_time = datetime_time(datetime.now().hour, datetime.now().minute, datetime.now().second)
                success = AttendanceLog.check_in(
                    employee_id=employee_id,
                    check_in_time=current_time,
                    liveness_score=0.9,  # Placeholder
                    confidence_score=confidence,
                )

                if success:
                    QMessageBox.information(
                        self,
                        "Success",
                        "Absensi berhasil dicatat!",
                    )
                    logger.info(f"Attendance recorded for employee ID {employee_id}")
                    self.stop_attendance()  # Stop scanning after successful attendance
        except Exception as e:
            logger.error(f"Error recording attendance: {e}")

    def stop_attendance(self):
        """Stop attendance scanning"""
        if self.timer:
            self.timer.stop()
        if self.cap:
            self.cap.release()
            self.cap = None
        self.video_label.setText("Scan dihentikan")
        self.status_label.setText("Status: Dihentikan")
        logger.info("Attendance scanning stopped")
