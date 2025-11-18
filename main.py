"""
FaceAttend Pro - Main Entry Point
"""

import sys
import logging
from PyQt6.QtWidgets import QApplication
from src.gui.main_window import MainWindow
from src.logger import setup_logger

logger = setup_logger(__name__)

def main():
    """Application entry point"""
    logger.info("=" * 50)
    logger.info("Starting FaceAttend Pro Application")
    logger.info("=" * 50)

    try:
        app = QApplication(sys.argv)

        # Create and show main window
        window = MainWindow()
        window.show()

        logger.info("Application started successfully")

        sys.exit(app.exec())
    except Exception as e:
        logger.critical(f"Fatal error: {e}")
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
