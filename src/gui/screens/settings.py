"""
Settings Screen
Application settings management
"""

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QMessageBox,
    QSpinBox,
    QDoubleSpinBox,
    QFormLayout,
    QFrame,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from src.config import COLORS
from src.database.models import Settings
from src.logger import setup_logger

logger = setup_logger(__name__)


class SettingsScreen(QWidget):
    """Application settings screen"""

    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.load_settings()

    def setup_ui(self):
        """Setup settings UI"""
        main_layout = QVBoxLayout()

        header_label = QLabel("Pengaturan Sistem")
        header_font = QFont()
        header_font.setPointSize(18)
        header_font.setBold(True)
        header_label.setFont(header_font)
        main_layout.addWidget(header_label)

        # Settings form
        form_layout = QFormLayout()

        # Face Recognition Tolerance
        form_layout.addWidget(QLabel("Face Recognition Settings"))
        self.tolerance_spinbox = QDoubleSpinBox()
        self.tolerance_spinbox.setRange(0.0, 1.0)
        self.tolerance_spinbox.setSingleStep(0.05)
        form_layout.addRow("Face Recognition Tolerance:", self.tolerance_spinbox)

        # Liveness Threshold
        self.liveness_spinbox = QDoubleSpinBox()
        self.liveness_spinbox.setRange(0.0, 1.0)
        self.liveness_spinbox.setSingleStep(0.05)
        form_layout.addRow("Liveness Detection Threshold:", self.liveness_spinbox)

        # Tardy Time
        form_layout.addWidget(QLabel("\nAttendance Settings"))
        self.tardy_time_input = QLineEdit()
        self.tardy_time_input.setPlaceholderText("HH:MM:SS")
        form_layout.addRow("Batas Waktu Terlambat:", self.tardy_time_input)

        # Max Work Hours
        self.work_hours_input = QLineEdit()
        self.work_hours_input.setPlaceholderText("HH:MM:SS")
        form_layout.addRow("Durasi Kerja Normal:", self.work_hours_input)

        # System Settings
        form_layout.addWidget(QLabel("\nSystem Settings"))
        self.max_attempts_spinbox = QSpinBox()
        self.max_attempts_spinbox.setRange(1, 10)
        form_layout.addRow("Max Face Attempts:", self.max_attempts_spinbox)

        main_layout.addLayout(form_layout)
        main_layout.addStretch()

        # Save button
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        btn_save = QPushButton("Simpan Pengaturan")
        btn_save.setFixedHeight(40)
        btn_save.setFixedWidth(150)
        btn_save.setStyleSheet(
            f"background-color: {COLORS['success']}; color: white; border: none; border-radius: 5px; font-weight: bold;"
        )
        btn_save.clicked.connect(self.save_settings)
        button_layout.addWidget(btn_save)

        btn_reset = QPushButton("Reset ke Default")
        btn_reset.setFixedHeight(40)
        btn_reset.setFixedWidth(150)
        btn_reset.setStyleSheet(
            f"background-color: {COLORS['warning']}; color: white; border: none; border-radius: 5px; font-weight: bold;"
        )
        btn_reset.clicked.connect(self.reset_settings)
        button_layout.addWidget(btn_reset)

        main_layout.addLayout(button_layout)

        self.setLayout(main_layout)

    def load_settings(self):
        """Load settings from database"""
        try:
            tolerance = Settings.get("FACE_RECOGNITION_TOLERANCE", "0.6")
            self.tolerance_spinbox.setValue(float(tolerance))

            liveness = Settings.get("LIVENESS_THRESHOLD", "0.7")
            self.liveness_spinbox.setValue(float(liveness))

            tardy_time = Settings.get("TARDY_TIME", "08:00:00")
            self.tardy_time_input.setText(tardy_time)

            work_hours = Settings.get("MAX_WORK_HOURS", "08:00:00")
            self.work_hours_input.setText(work_hours)

            max_attempts = Settings.get("MAX_FACE_ATTEMPTS", "3")
            self.max_attempts_spinbox.setValue(int(max_attempts))

            logger.info("Settings loaded")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal memuat pengaturan: {str(e)}")
            logger.error(f"Error loading settings: {e}")

    def save_settings(self):
        """Save settings to database"""
        try:
            Settings.set("FACE_RECOGNITION_TOLERANCE", str(self.tolerance_spinbox.value()))
            Settings.set("LIVENESS_THRESHOLD", str(self.liveness_spinbox.value()))
            Settings.set("TARDY_TIME", self.tardy_time_input.text())
            Settings.set("MAX_WORK_HOURS", self.work_hours_input.text())
            Settings.set("MAX_FACE_ATTEMPTS", str(self.max_attempts_spinbox.value()))

            QMessageBox.information(self, "Success", "Pengaturan berhasil disimpan!")
            logger.info("Settings saved successfully")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal menyimpan pengaturan: {str(e)}")
            logger.error(f"Error saving settings: {e}")

    def reset_settings(self):
        """Reset settings to default"""
        reply = QMessageBox.question(
            self,
            "Confirm",
            "Reset semua pengaturan ke default?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.load_settings()
            QMessageBox.information(self, "Success", "Pengaturan direset ke default")
            logger.info("Settings reset to default")
