"""
Face Registration Screen
Register new employees with face capture
"""

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QLineEdit,
    QComboBox,
    QMessageBox,
    QFrame,
    QGridLayout,
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QPixmap, QImage, QFont, QFont
import cv2
import numpy as np
from datetime import datetime
from pathlib import Path
from src.config import COLORS, FACES_DIR, FACE_RECOGNITION_TOLERANCE
from src.database.models import Employee
from src.face_recognition.face_detector import FaceDetector
from src.face_recognition.face_encoder import FaceEncoder
from src.logger import setup_logger
from src.utils.validators import (
    validate_employee_id,
    validate_full_name,
    validate_department,
    validate_position,
)

logger = setup_logger(__name__)


class RegistrationScreen(QWidget):
    """Face registration screen"""

    face_captured = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.cap = None
        self.timer = None
        self.face_detector = FaceDetector()
        self.face_encoder = FaceEncoder()
        self.captured_face = None
        self.setup_ui()

    def setup_ui(self):
        """Setup registration UI"""
        main_layout = QHBoxLayout()

        # Left panel - Form
        left_panel = QWidget()
        left_layout = QVBoxLayout()

        header_label = QLabel("Registrasi Karyawan Baru")
        header_font = QFont()
        header_font.setPointSize(18)
        header_font.setBold(True)
        header_label.setFont(header_font)
        left_layout.addWidget(header_label)

        # Form fields
        form_layout = QGridLayout()

        # Employee ID
        form_layout.addWidget(QLabel("ID Karyawan:"), 0, 0)
        self.input_employee_id = QLineEdit()
        self.input_employee_id.setPlaceholderText("Contoh: EMP001")
        form_layout.addWidget(self.input_employee_id, 0, 1)

        # Full Name
        form_layout.addWidget(QLabel("Nama Lengkap:"), 1, 0)
        self.input_full_name = QLineEdit()
        self.input_full_name.setPlaceholderText("Contoh: John Doe")
        form_layout.addWidget(self.input_full_name, 1, 1)

        # Department
        form_layout.addWidget(QLabel("Departemen:"), 2, 0)
        self.combo_department = QComboBox()
        self.combo_department.addItems(["IT", "HR", "Finance", "Operations", "Sales"])
        form_layout.addWidget(self.combo_department, 2, 1)

        # Position
        form_layout.addWidget(QLabel("Posisi:"), 3, 0)
        self.combo_position = QComboBox()
        self.combo_position.addItems(["Manager", "Developer", "Staff", "Intern"])
        form_layout.addWidget(self.combo_position, 3, 1)

        left_layout.addLayout(form_layout)
        left_layout.addStretch()

        # Buttons
        button_layout = QVBoxLayout()

        btn_start_camera = QPushButton("Mulai Kamera")
        btn_start_camera.setFixedHeight(40)
        btn_start_camera.setStyleSheet(
            f"background-color: {COLORS['primary']}; color: white; border: none; border-radius: 5px; font-weight: bold;"
        )
        btn_start_camera.clicked.connect(self.start_camera)
        button_layout.addWidget(btn_start_camera)

        btn_capture_face = QPushButton("Ambil Foto Wajah")
        btn_capture_face.setFixedHeight(40)
        btn_capture_face.setStyleSheet(
            f"background-color: {COLORS['success']}; color: white; border: none; border-radius: 5px; font-weight: bold;"
        )
        btn_capture_face.clicked.connect(self.capture_face)
        button_layout.addWidget(btn_capture_face)

        btn_register = QPushButton("Daftar Karyawan")
        btn_register.setFixedHeight(40)
        btn_register.setStyleSheet(
            f"background-color: {COLORS['primary']}; color: white; border: none; border-radius: 5px; font-weight: bold;"
        )
        btn_register.clicked.connect(self.register_employee)
        button_layout.addWidget(btn_register)

        btn_stop_camera = QPushButton("Hentikan Kamera")
        btn_stop_camera.setFixedHeight(40)
        btn_stop_camera.setStyleSheet(
            f"background-color: {COLORS['danger']}; color: white; border: none; border-radius: 5px; font-weight: bold;"
        )
        btn_stop_camera.clicked.connect(self.stop_camera)
        button_layout.addWidget(btn_stop_camera)

        left_layout.addLayout(button_layout)

        left_panel.setLayout(left_layout)
        left_panel.setFixedWidth(350)
        main_layout.addWidget(left_panel)

        # Right panel - Camera Feed
        right_panel = QWidget()
        right_layout = QVBoxLayout()

        camera_label = QLabel("Video Feed")
        camera_font = QFont()
        camera_font.setPointSize(14)
        camera_font.setBold(True)
        camera_label.setFont(camera_font)
        right_layout.addWidget(camera_label)

        self.video_label = QLabel()
        self.video_label.setMinimumSize(600, 400)
        self.video_label.setStyleSheet("background-color: black; border: 2px solid #ccc; border-radius: 5px;")
        self.video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.video_label.setText("Tekan 'Mulai Kamera' untuk memulai")
        right_layout.addWidget(self.video_label)

        # Captured face preview
        captured_label = QLabel("Wajah Tertangkap")
        captured_font = QFont()
        captured_font.setPointSize(12)
        captured_font.setBold(True)
        captured_label.setFont(captured_font)
        right_layout.addWidget(captured_label)

        self.captured_face_label = QLabel()
        self.captured_face_label.setMinimumSize(600, 300)
        self.captured_face_label.setStyleSheet("background-color: #f0f0f0; border: 2px solid #ccc; border-radius: 5px;")
        self.captured_face_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.captured_face_label.setText("Belum ada wajah yang tertangkap")
        right_layout.addWidget(self.captured_face_label)

        right_panel.setLayout(right_layout)
        main_layout.addWidget(right_panel)

        self.setLayout(main_layout)

    def start_camera(self):
        """Start camera stream"""
        try:
            if self.cap is None or not self.cap.isOpened():
                self.cap = cv2.VideoCapture(0)
                self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

            self.timer = QTimer()
            self.timer.timeout.connect(self.update_frame)
            self.timer.start(30)

            logger.info("Camera started")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal membuka kamera: {str(e)}")
            logger.error(f"Error starting camera: {e}")

    def update_frame(self):
        """Update video frame"""
        try:
            ret, frame = self.cap.read()
            if ret:
                # Detect faces
                faces = self.face_detector.detect_faces(frame)

                # Draw face rectangles
                frame_with_faces = self.face_detector.draw_face_rectangles(frame, faces)

                # Convert to RGB for display
                rgb_frame = cv2.cvtColor(frame_with_faces, cv2.COLOR_BGR2RGB)
                h, w, ch = rgb_frame.shape
                bytes_per_line = 3 * w
                qt_image = QImage(
                    rgb_frame.data, w, h, bytes_per_line, QImage.Format.Format_RGB888
                )

                # Scale image to fit label
                pixmap = QPixmap.fromImage(qt_image)
                scaled_pixmap = pixmap.scaledToWidth(
                    self.video_label.width(), Qt.TransformationMode.SmoothTransformation
                )
                self.video_label.setPixmap(scaled_pixmap)
        except Exception as e:
            logger.error(f"Error updating frame: {e}")

    def capture_face(self):
        """Capture face from current frame"""
        if self.cap is None or not self.cap.isOpened():
            QMessageBox.warning(self, "Warning", "Mulai kamera terlebih dahulu")
            return

        try:
            ret, frame = self.cap.read()
            if ret:
                faces = self.face_detector.detect_faces(frame)
                if not faces:
                    QMessageBox.warning(self, "Warning", "Wajah tidak terdeteksi. Coba lagi!")
                    return

                # Get the first (largest) face
                face_rect = faces[0]
                face_region = self.face_detector.get_face_region(frame, face_rect)

                if face_region is not None:
                    self.captured_face = face_region
                    # Display captured face
                    rgb_face = cv2.cvtColor(face_region, cv2.COLOR_BGR2RGB)
                    h, w, ch = rgb_face.shape
                    bytes_per_line = 3 * w
                    qt_image = QImage(
                        rgb_face.data,
                        w,
                        h,
                        bytes_per_line,
                        QImage.Format.Format_RGB888,
                    )
                    pixmap = QPixmap.fromImage(qt_image)
                    scaled_pixmap = pixmap.scaledToWidth(
                        self.captured_face_label.width(),
                        Qt.TransformationMode.SmoothTransformation,
                    )
                    self.captured_face_label.setPixmap(scaled_pixmap)
                    QMessageBox.information(self, "Success", "Wajah berhasil tertangkap!")
                    logger.info("Face captured successfully")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal menangkap wajah: {str(e)}")
            logger.error(f"Error capturing face: {e}")

    def register_employee(self):
        """Register employee with captured face"""
        # Validate input
        employee_id = self.input_employee_id.text().strip()
        full_name = self.input_full_name.text().strip()
        department = self.combo_department.currentText()
        position = self.combo_position.currentText()

        # Validation checks
        valid, msg = validate_employee_id(employee_id)
        if not valid:
            QMessageBox.warning(self, "Warning", msg)
            return

        valid, msg = validate_full_name(full_name)
        if not valid:
            QMessageBox.warning(self, "Warning", msg)
            return

        valid, msg = validate_department(department)
        if not valid:
            QMessageBox.warning(self, "Warning", msg)
            return

        valid, msg = validate_position(position)
        if not valid:
            QMessageBox.warning(self, "Warning", msg)
            return

        if self.captured_face is None:
            QMessageBox.warning(self, "Warning", "Silakan ambil foto wajah terlebih dahulu")
            return

        try:
            # Save face image
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            image_filename = f"{employee_id}_{timestamp}.png"
            image_path = FACES_DIR / image_filename
            cv2.imwrite(str(image_path), self.captured_face)

            # Encode face
            rgb_face = cv2.cvtColor(self.captured_face, cv2.COLOR_BGR2RGB)
            encodings = self.face_encoder.get_face_encodings(rgb_face)

            if not encodings:
                QMessageBox.warning(
                    self, "Error", "Gagal mengenkode wajah. Coba ambil foto lagi."
                )
                return

            face_encoding = encodings[0]

            # Save to database
            success = Employee.create(
                employee_id=employee_id,
                full_name=full_name,
                face_encoding=list(face_encoding),
                image_path=str(image_path),
                department=department,
                position=position,
            )

            if success:
                QMessageBox.information(
                    self,
                    "Success",
                    f"Karyawan {full_name} berhasil didaftar!",
                )
                # Clear form
                self.input_employee_id.clear()
                self.input_full_name.clear()
                self.captured_face = None
                self.captured_face_label.setText("Belum ada wajah yang tertangkap")
                logger.info(f"Employee registered: {employee_id}")
            else:
                QMessageBox.critical(
                    self, "Error", "Gagal menyimpan data karyawan ke database"
                )
        except Exception as e:
            QMessageBox.critical(
                self, "Error", f"Gagal mendaftar karyawan: {str(e)}"
            )
            logger.error(f"Error registering employee: {e}")

    def stop_camera(self):
        """Stop camera stream"""
        if self.timer:
            self.timer.stop()
        if self.cap:
            self.cap.release()
            self.cap = None
        self.video_label.setText("Kamera dihentikan")
        logger.info("Camera stopped")
