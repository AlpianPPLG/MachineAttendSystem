"""
Reports Screen
Generate and view attendance reports
"""

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QDateEdit,
    QComboBox,
    QMessageBox,
)
from PyQt6.QtCore import QDate
from PyQt6.QtGui import QFont
from datetime import datetime, date
from src.config import COLORS
from src.database.models import Employee, AttendanceLog
from src.logger import setup_logger

logger = setup_logger(__name__)


class ReportsScreen(QWidget):
    """Reports generation screen"""

    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        """Setup reports UI"""
        main_layout = QVBoxLayout()

        header_label = QLabel("Laporan Kehadiran")
        header_font = QFont()
        header_font.setPointSize(18)
        header_font.setBold(True)
        header_label.setFont(header_font)
        main_layout.addWidget(header_label)

        # Filter section
        filter_layout = QHBoxLayout()

        filter_layout.addWidget(QLabel("Dari Tanggal:"))
        self.date_from = QDateEdit()
        self.date_from.setDate(QDate.currentDate().addMonths(-1))
        self.date_from.setCalendarPopup(True)
        filter_layout.addWidget(self.date_from)

        filter_layout.addWidget(QLabel("Hingga Tanggal:"))
        self.date_to = QDateEdit()
        self.date_to.setDate(QDate.currentDate())
        self.date_to.setCalendarPopup(True)
        filter_layout.addWidget(self.date_to)

        filter_layout.addWidget(QLabel("Karyawan:"))
        self.combo_employee = QComboBox()
        self.combo_employee.addItem("Semua Karyawan", None)
        employees = Employee.get_all_active()
        for emp in employees:
            self.combo_employee.addItem(emp["full_name"], emp["id"])
        filter_layout.addWidget(self.combo_employee)

        btn_generate = QPushButton("Generate Report")
        btn_generate.setFixedHeight(35)
        btn_generate.setStyleSheet(
            f"background-color: {COLORS['primary']}; color: white; border: none; border-radius: 5px;"
        )
        btn_generate.clicked.connect(self.generate_report)
        filter_layout.addWidget(btn_generate)

        main_layout.addLayout(filter_layout)

        # Report table
        self.report_table = QTableWidget()
        self.report_table.setColumnCount(8)
        self.report_table.setHorizontalHeaderLabels(
            ["ID", "Employee ID", "Nama", "Departemen", "Check-In", "Check-Out", "Status", "Confidence"]
        )
        main_layout.addWidget(self.report_table)

        # Export buttons
        export_layout = QHBoxLayout()
        export_layout.addStretch()

        btn_export_excel = QPushButton("Export to Excel")
        btn_export_excel.setFixedHeight(40)
        btn_export_excel.setFixedWidth(150)
        btn_export_excel.setStyleSheet(
            f"background-color: {COLORS['success']}; color: white; border: none; border-radius: 5px;"
        )
        btn_export_excel.clicked.connect(self.export_excel)
        export_layout.addWidget(btn_export_excel)

        main_layout.addLayout(export_layout)

        self.setLayout(main_layout)

    def generate_report(self):
        """Generate attendance report"""
        try:
            date_from = self.date_from.date().toPyDate()
            date_to = self.date_to.date().toPyDate()
            employee_id = self.combo_employee.currentData()

            records = AttendanceLog.get_range_attendance(
                employee_id=employee_id, start_date=date_from, end_date=date_to
            )

            self.report_table.setRowCount(len(records))

            for row, record in enumerate(records):
                employee = Employee.get_by_id(record["employee_id"])
                self.report_table.setItem(row, 0, QTableWidgetItem(str(record["id"])))
                self.report_table.setItem(row, 1, QTableWidgetItem(employee["employee_id"]))
                self.report_table.setItem(row, 2, QTableWidgetItem(employee["full_name"]))
                self.report_table.setItem(row, 3, QTableWidgetItem(employee.get("department", "-")))
                self.report_table.setItem(row, 4, QTableWidgetItem(str(record["check_in_time"] or "-")))
                self.report_table.setItem(row, 5, QTableWidgetItem(str(record["check_out_time"] or "-")))
                self.report_table.setItem(row, 6, QTableWidgetItem(record["status"]))
                confidence = record.get("confidence_score", 0)
                self.report_table.setItem(row, 7, QTableWidgetItem(f"{confidence:.2%}"))

            logger.info(f"Report generated: {len(records)} records")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal membuat laporan: {str(e)}")
            logger.error(f"Error generating report: {e}")

    def export_excel(self):
        """Export report to Excel"""
        try:
            import pandas as pd
            from pathlib import Path
            from src.config import EXPORTS_DIR

            # Collect data
            rows = []
            for row in range(self.report_table.rowCount()):
                row_data = []
                for col in range(self.report_table.columnCount()):
                    item = self.report_table.item(row, col)
                    row_data.append(item.text() if item else "")
                rows.append(row_data)

            # Create DataFrame
            columns = [self.report_table.horizontalHeaderItem(i).text() for i in range(self.report_table.columnCount())]
            df = pd.DataFrame(rows, columns=columns)

            # Save to Excel
            filename = f"attendance_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            filepath = EXPORTS_DIR / filename

            df.to_excel(str(filepath), index=False)

            QMessageBox.information(
                self, "Success", f"Laporan berhasil diekspor ke:\n{filepath}"
            )
            logger.info(f"Report exported: {filepath}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal mengekspor: {str(e)}")
            logger.error(f"Error exporting: {e}")
