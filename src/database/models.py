"""
Database Models and ORM-like Operations
Provides abstraction for database queries
"""

import json
from datetime import datetime, date, time
from typing import List, Dict, Optional, Any
import mysql.connector
from src.database.connection import db_connection
from src.logger import setup_logger

logger = setup_logger(__name__)


class Employee:
    """Employee model for database operations"""

    @staticmethod
    def create(
        employee_id: str,
        full_name: str,
        face_encoding: List[float],
        image_path: str,
        department: str = None,
        position: str = None,
    ) -> bool:
        """Create new employee record"""
        conn = db_connection.get_connection()
        cursor = conn.cursor()

        try:
            face_encoding_json = json.dumps(face_encoding)
            query = """
                INSERT INTO employees 
                (employee_id, full_name, face_encoding, image_path, department, position, is_active)
                VALUES (%s, %s, %s, %s, %s, %s, TRUE)
            """
            cursor.execute(
                query,
                (
                    employee_id,
                    full_name,
                    face_encoding_json,
                    image_path,
                    department,
                    position,
                ),
            )
            conn.commit()
            logger.info(f"Employee created: {employee_id} - {full_name}")
            return True
        except mysql.connector.Error as err:
            logger.error(f"Error creating employee: {err}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_by_id(employee_id: int) -> Optional[Dict]:
        """Get employee by ID"""
        conn = db_connection.get_connection()
        cursor = conn.cursor(dictionary=True)

        try:
            query = "SELECT * FROM employees WHERE id = %s AND is_active = TRUE"
            cursor.execute(query, (employee_id,))
            result = cursor.fetchone()
            return result
        except mysql.connector.Error as err:
            logger.error(f"Error fetching employee: {err}")
            return None
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_by_employee_id(employee_id: str) -> Optional[Dict]:
        """Get employee by employee_id"""
        conn = db_connection.get_connection()
        cursor = conn.cursor(dictionary=True)

        try:
            query = (
                "SELECT * FROM employees WHERE employee_id = %s AND is_active = TRUE"
            )
            cursor.execute(query, (employee_id,))
            result = cursor.fetchone()
            return result
        except mysql.connector.Error as err:
            logger.error(f"Error fetching employee by employee_id: {err}")
            return None
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_all_active() -> List[Dict]:
        """Get all active employees"""
        conn = db_connection.get_connection()
        cursor = conn.cursor(dictionary=True)

        try:
            query = "SELECT * FROM employees WHERE is_active = TRUE ORDER BY full_name"
            cursor.execute(query)
            results = cursor.fetchall()
            return results
        except mysql.connector.Error as err:
            logger.error(f"Error fetching all employees: {err}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def update(employee_id: int, **kwargs) -> bool:
        """Update employee record"""
        conn = db_connection.get_connection()
        cursor = conn.cursor()

        try:
            allowed_fields = [
                "full_name",
                "department",
                "position",
                "face_encoding",
                "image_path",
                "is_active",
            ]
            fields = [k for k in kwargs.keys() if k in allowed_fields]

            if not fields:
                return False

            set_clause = ", ".join([f"{field} = %s" for field in fields])
            values = [kwargs[field] for field in fields]
            values.append(employee_id)

            query = f"UPDATE employees SET {set_clause} WHERE id = %s"
            cursor.execute(query, values)
            conn.commit()
            logger.info(f"Employee updated: ID {employee_id}")
            return True
        except mysql.connector.Error as err:
            logger.error(f"Error updating employee: {err}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def deactivate(employee_id: int) -> bool:
        """Deactivate employee"""
        return Employee.update(employee_id, is_active=False)

    @staticmethod
    def get_face_encodings() -> Dict[int, List[float]]:
        """Get all face encodings for face recognition"""
        conn = db_connection.get_connection()
        cursor = conn.cursor(dictionary=True)

        encodings = {}
        try:
            query = "SELECT id, face_encoding FROM employees WHERE is_active = TRUE"
            cursor.execute(query)
            results = cursor.fetchall()

            for row in results:
                encodings[row["id"]] = json.loads(row["face_encoding"])

            return encodings
        except mysql.connector.Error as err:
            logger.error(f"Error fetching face encodings: {err}")
            return {}
        finally:
            cursor.close()
            conn.close()


class AttendanceLog:
    """Attendance log model for database operations"""

    @staticmethod
    def check_in(
        employee_id: int,
        check_in_time: time,
        liveness_score: float = None,
        confidence_score: float = None,
    ) -> bool:
        """Record check-in for employee"""
        conn = db_connection.get_connection()
        cursor = conn.cursor()

        try:
            today = date.today()
            query = """
                INSERT INTO attendance_logs 
                (employee_id, date, check_in_time, status, liveness_score, confidence_score)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE 
                check_in_time = VALUES(check_in_time),
                liveness_score = VALUES(liveness_score),
                confidence_score = VALUES(confidence_score)
            """

            status = "PRESENT"
            cursor.execute(
                query,
                (employee_id, today, check_in_time, status, liveness_score, confidence_score),
            )
            conn.commit()
            logger.info(
                f"Check-in recorded for employee ID {employee_id} at {check_in_time}"
            )
            return True
        except mysql.connector.Error as err:
            logger.error(f"Error recording check-in: {err}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def check_out(employee_id: int, check_out_time: time) -> bool:
        """Record check-out for employee"""
        conn = db_connection.get_connection()
        cursor = conn.cursor()

        try:
            today = date.today()
            query = """
                UPDATE attendance_logs 
                SET check_out_time = %s, updated_at = NOW()
                WHERE employee_id = %s AND date = %s
            """
            cursor.execute(query, (check_out_time, employee_id, today))
            conn.commit()
            logger.info(
                f"Check-out recorded for employee ID {employee_id} at {check_out_time}"
            )
            return True
        except mysql.connector.Error as err:
            logger.error(f"Error recording check-out: {err}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_today_attendance(employee_id: int) -> Optional[Dict]:
        """Get today's attendance for employee"""
        conn = db_connection.get_connection()
        cursor = conn.cursor(dictionary=True)

        try:
            today = date.today()
            query = """
                SELECT * FROM attendance_logs 
                WHERE employee_id = %s AND date = %s
            """
            cursor.execute(query, (employee_id, today))
            result = cursor.fetchone()
            return result
        except mysql.connector.Error as err:
            logger.error(f"Error fetching today's attendance: {err}")
            return None
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_range_attendance(
        employee_id: int = None, start_date: date = None, end_date: date = None
    ) -> List[Dict]:
        """Get attendance records in date range"""
        conn = db_connection.get_connection()
        cursor = conn.cursor(dictionary=True)

        try:
            query = "SELECT * FROM attendance_logs WHERE 1=1"
            params = []

            if employee_id:
                query += " AND employee_id = %s"
                params.append(employee_id)
            if start_date:
                query += " AND date >= %s"
                params.append(start_date)
            if end_date:
                query += " AND date <= %s"
                params.append(end_date)

            query += " ORDER BY date DESC, check_in_time DESC"
            cursor.execute(query, params)
            results = cursor.fetchall()
            return results
        except mysql.connector.Error as err:
            logger.error(f"Error fetching attendance records: {err}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_monthly_report(employee_id: int = None, year: int = None, month: int = None) -> List[Dict]:
        """Get monthly attendance report"""
        conn = db_connection.get_connection()
        cursor = conn.cursor(dictionary=True)

        try:
            query = """
                SELECT 
                    e.employee_id,
                    e.full_name,
                    e.department,
                    e.position,
                    COUNT(CASE WHEN al.status = 'PRESENT' THEN 1 END) as present_days,
                    COUNT(CASE WHEN al.status = 'TARDY' THEN 1 END) as tardy_days,
                    COUNT(CASE WHEN al.status = 'ABSENT' THEN 1 END) as absent_days,
                    COUNT(CASE WHEN al.status = 'OVERTIME' THEN 1 END) as overtime_days,
                    AVG(al.confidence_score) as avg_confidence,
                    COUNT(*) as total_records
                FROM employees e
                LEFT JOIN attendance_logs al ON e.id = al.employee_id
                WHERE 1=1
            """
            params = []

            if employee_id:
                query += " AND e.id = %s"
                params.append(employee_id)

            if year and month:
                query += " AND YEAR(al.date) = %s AND MONTH(al.date) = %s"
                params.extend([year, month])

            query += " GROUP BY e.id ORDER BY e.full_name"

            cursor.execute(query, params)
            results = cursor.fetchall()
            return results
        except mysql.connector.Error as err:
            logger.error(f"Error fetching monthly report: {err}")
            return []
        finally:
            cursor.close()
            conn.close()


class Settings:
    """Application settings model"""

    @staticmethod
    def get(key: str, default: str = None) -> Optional[str]:
        """Get setting value"""
        conn = db_connection.get_connection()
        cursor = conn.cursor(dictionary=True)

        try:
            query = "SELECT setting_value FROM settings WHERE setting_key = %s"
            cursor.execute(query, (key,))
            result = cursor.fetchone()
            return result["setting_value"] if result else default
        except mysql.connector.Error as err:
            logger.error(f"Error fetching setting: {err}")
            return default
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def set(key: str, value: str, description: str = None) -> bool:
        """Set or update setting"""
        conn = db_connection.get_connection()
        cursor = conn.cursor()

        try:
            query = """
                INSERT INTO settings (setting_key, setting_value, description)
                VALUES (%s, %s, %s)
                ON DUPLICATE KEY UPDATE 
                setting_value = VALUES(setting_value),
                description = COALESCE(VALUES(description), description)
            """
            cursor.execute(query, (key, value, description))
            conn.commit()
            logger.info(f"Setting updated: {key} = {value}")
            return True
        except mysql.connector.Error as err:
            logger.error(f"Error updating setting: {err}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_all() -> Dict[str, str]:
        """Get all settings"""
        conn = db_connection.get_connection()
        cursor = conn.cursor(dictionary=True)

        try:
            query = "SELECT setting_key, setting_value FROM settings"
            cursor.execute(query)
            results = cursor.fetchall()
            return {row["setting_key"]: row["setting_value"] for row in results}
        except mysql.connector.Error as err:
            logger.error(f"Error fetching all settings: {err}")
            return {}
        finally:
            cursor.close()
            conn.close()
