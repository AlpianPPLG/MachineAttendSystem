"""
Admin Panel Screen
Admin management interface
"""

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QMessageBox,
    QInputDialog,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from src.config import COLORS
from src.database.models import Employee
from src.logger import setup_logger

logger = setup_logger(__name__)


class AdminPanelScreen(QWidget):
    """Admin panel for managing employees"""

    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.load_employees()

    def setup_ui(self):
        """Setup admin panel UI"""
        main_layout = QVBoxLayout()

        header_label = QLabel("Admin Panel - Manajemen Karyawan")
        header_font = QFont()
        header_font.setPointSize(18)
        header_font.setBold(True)
        header_label.setFont(header_font)
        main_layout.addWidget(header_label)

        # Employees table
        self.employees_table = QTableWidget()
        self.employees_table.setColumnCount(7)
        self.employees_table.setHorizontalHeaderLabels(
            ["ID", "Employee ID", "Nama", "Departemen", "Posisi", "Status", "Action"]
        )
        self.employees_table.setColumnWidth(0, 50)
        self.employees_table.setColumnWidth(1, 100)
        self.employees_table.setColumnWidth(2, 150)
        self.employees_table.setColumnWidth(3, 120)
        self.employees_table.setColumnWidth(4, 120)
        self.employees_table.setColumnWidth(5, 80)
        self.employees_table.setColumnWidth(6, 100)
        main_layout.addWidget(self.employees_table)

        # Action buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        btn_refresh = QPushButton("Refresh")
        btn_refresh.setFixedHeight(40)
        btn_refresh.setFixedWidth(120)
        btn_refresh.setStyleSheet(
            f"background-color: {COLORS['info']}; color: white; border: none; border-radius: 5px;"
        )
        btn_refresh.clicked.connect(self.load_employees)
        button_layout.addWidget(btn_refresh)

        btn_deactivate = QPushButton("Deactivate")
        btn_deactivate.setFixedHeight(40)
        btn_deactivate.setFixedWidth(120)
        btn_deactivate.setStyleSheet(
            f"background-color: {COLORS['warning']}; color: white; border: none; border-radius: 5px;"
        )
        btn_deactivate.clicked.connect(self.deactivate_employee)
        button_layout.addWidget(btn_deactivate)

        main_layout.addLayout(button_layout)

        self.setLayout(main_layout)

    def load_employees(self):
        """Load employees into table"""
        try:
            employees = Employee.get_all_active()
            self.employees_table.setRowCount(len(employees))

            for row, emp in enumerate(employees):
                self.employees_table.setItem(row, 0, QTableWidgetItem(str(emp["id"])))
                self.employees_table.setItem(row, 1, QTableWidgetItem(emp["employee_id"]))
                self.employees_table.setItem(row, 2, QTableWidgetItem(emp["full_name"]))
                self.employees_table.setItem(row, 3, QTableWidgetItem(emp.get("department", "-")))
                self.employees_table.setItem(row, 4, QTableWidgetItem(emp.get("position", "-")))
                status = "Active" if emp.get("is_active") else "Inactive"
                self.employees_table.setItem(row, 5, QTableWidgetItem(status))

                # Action button placeholder
                self.employees_table.setItem(row, 6, QTableWidgetItem("..."))

            logger.info(f"Loaded {len(employees)} employees")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal memuat data: {str(e)}")
            logger.error(f"Error loading employees: {e}")

    def deactivate_employee(self):
        """Deactivate selected employee"""
        current_row = self.employees_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Warning", "Pilih karyawan terlebih dahulu")
            return

        employee_id = int(self.employees_table.item(current_row, 0).text())
        employee_name = self.employees_table.item(current_row, 2).text()

        reply = QMessageBox.question(
            self,
            "Confirm",
            f"Nonaktifkan karyawan {employee_name}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                Employee.deactivate(employee_id)
                QMessageBox.information(self, "Success", "Karyawan berhasil dinonaktifkan")
                self.load_employees()
                logger.info(f"Employee deactivated: ID {employee_id}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Gagal menonaktifkan: {str(e)}")
                logger.error(f"Error deactivating employee: {e}")
