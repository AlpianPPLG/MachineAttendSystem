"""
Dashboard Screen
Home screen showing system status and quick actions
"""

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QGridLayout,
    QFrame,
)
from PyQt6.QtCore import Qt, QDateTime
from PyQt6.QtGui import QFont
from src.config import COLORS
from src.database.models import Employee, AttendanceLog
from src.logger import setup_logger

logger = setup_logger(__name__)


class DashboardScreen(QWidget):
    """Dashboard screen with system overview"""

    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        """Setup dashboard UI"""
        main_layout = QVBoxLayout()

        # Header
        header_label = QLabel("Dashboard")
        header_font = QFont()
        header_font.setPointSize(24)
        header_font.setBold(True)
        header_label.setFont(header_font)
        main_layout.addWidget(header_label)

        # Stats grid
        stats_layout = QGridLayout()
        stats_layout.setSpacing(20)

        # Get statistics
        employees = Employee.get_all_active()
        total_employees = len(employees)
        today_attendance = AttendanceLog.get_range_attendance()

        # Stats cards
        self.add_stat_card(
            stats_layout,
            0,
            0,
            "Total Karyawan",
            str(total_employees),
            COLORS["primary"],
        )
        self.add_stat_card(stats_layout, 0, 1, "Hadir Hari Ini", "0", COLORS["success"])
        self.add_stat_card(
            stats_layout, 0, 2, "Terlambat Hari Ini", "0", COLORS["warning"]
        )
        self.add_stat_card(
            stats_layout, 0, 3, "Absen Hari Ini", "0", COLORS["danger"]
        )

        main_layout.addLayout(stats_layout)
        main_layout.addStretch()

        # Quick action buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        btn_register = QPushButton("Registrasi Karyawan Baru")
        btn_register.setFixedHeight(40)
        btn_register.setFixedWidth(200)
        btn_register.setStyleSheet(f"background-color: {COLORS['primary']}; color: white; border: none; border-radius: 5px;")
        button_layout.addWidget(btn_register)

        btn_attendance = QPushButton("Catat Absensi")
        btn_attendance.setFixedHeight(40)
        btn_attendance.setFixedWidth(200)
        btn_attendance.setStyleSheet(f"background-color: {COLORS['success']}; color: white; border: none; border-radius: 5px;")
        button_layout.addWidget(btn_attendance)

        main_layout.addLayout(button_layout)

        self.setLayout(main_layout)

    def add_stat_card(self, layout, row, col, title, value, color):
        """Add statistic card to layout"""
        card = QFrame()
        card.setStyleSheet(f"background-color: {color}; border-radius: 5px; padding: 20px;")
        card.setFixedHeight(120)

        card_layout = QVBoxLayout()

        title_label = QLabel(title)
        title_font = QFont()
        title_font.setPointSize(12)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: white;")
        card_layout.addWidget(title_label)

        value_label = QLabel(value)
        value_font = QFont()
        value_font.setPointSize(28)
        value_font.setBold(True)
        value_label.setFont(value_font)
        value_label.setStyleSheet("color: white;")
        card_layout.addWidget(value_label)

        card.setLayout(card_layout)
        layout.addWidget(card, row, col)
