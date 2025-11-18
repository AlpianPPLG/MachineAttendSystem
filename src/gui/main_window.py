"""
Main Application Window
Central PyQt6 window handling
"""

from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QStackedWidget,
    QMenuBar,
    QMenu,
)
from PyQt6.QtGui import QIcon, QFont
from PyQt6.QtCore import Qt
from src.logger import setup_logger
from src.config import WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE, COLORS
from src.gui.screens.dashboard import DashboardScreen
from src.gui.screens.registration import RegistrationScreen
from src.gui.screens.attendance import AttendanceScreen
from src.gui.screens.admin_panel import AdminPanelScreen
from src.gui.screens.reports import ReportsScreen
from src.gui.screens.settings import SettingsScreen

logger = setup_logger(__name__)


class MainWindow(QMainWindow):
    """Main application window"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle(WINDOW_TITLE)
        self.setGeometry(100, 100, WINDOW_WIDTH, WINDOW_HEIGHT)
        self.setMinimumSize(1200, 700)

        # Setup UI
        self.setup_ui()
        logger.info("Main window initialized")

    def setup_ui(self):
        """Setup main UI components"""
        # Central widget with stacked layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
   
        # Stacked widget for screens
        self.stacked_widget = QStackedWidget()
        layout.addWidget(self.stacked_widget)

        # Add screens
        self.dashboard_screen = DashboardScreen()
        self.registration_screen = RegistrationScreen()
        self.attendance_screen = AttendanceScreen()
        self.admin_panel_screen = AdminPanelScreen()
        self.reports_screen = ReportsScreen()
        self.settings_screen = SettingsScreen()

        self.stacked_widget.addWidget(self.dashboard_screen)
        self.stacked_widget.addWidget(self.registration_screen)
        self.stacked_widget.addWidget(self.attendance_screen)
        self.stacked_widget.addWidget(self.admin_panel_screen)
        self.stacked_widget.addWidget(self.reports_screen)
        self.stacked_widget.addWidget(self.settings_screen)

        # Setup menu bar
        self.setup_menu_bar()

    def setup_menu_bar(self):
        """Setup application menu bar"""
        menubar = self.menuBar()

        # File menu
        file_menu = menubar.addMenu("File")
        exit_action = file_menu.addAction("Exit")
        exit_action.triggered.connect(self.close)

        # View menu
        view_menu = menubar.addMenu("View")

        dashboard_action = view_menu.addAction("Dashboard")
        dashboard_action.triggered.connect(lambda: self.show_screen("dashboard"))

        registration_action = view_menu.addAction("Registrasi Wajah")
        registration_action.triggered.connect(lambda: self.show_screen("registration"))

        attendance_action = view_menu.addAction("Absensi")
        attendance_action.triggered.connect(lambda: self.show_screen("attendance"))

        # Tools menu
        tools_menu = menubar.addMenu("Tools")

        admin_action = tools_menu.addAction("Admin Panel")
        admin_action.triggered.connect(lambda: self.show_screen("admin"))

        reports_action = tools_menu.addAction("Laporan")
        reports_action.triggered.connect(lambda: self.show_screen("reports"))

        settings_action = tools_menu.addAction("Pengaturan")
        settings_action.triggered.connect(lambda: self.show_screen("settings"))

    def show_screen(self, screen_name: str):
        """Show specific screen"""
        screens = {
            "dashboard": 0,
            "registration": 1,
            "attendance": 2,
            "admin": 3,
            "reports": 4,
            "settings": 5,
        }
        index = screens.get(screen_name, 0)
        self.stacked_widget.setCurrentIndex(index)
        logger.info(f"Showing screen: {screen_name}")