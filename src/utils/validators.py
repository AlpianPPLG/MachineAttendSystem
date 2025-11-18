"""
Validation Utilities
"""

import re
from typing import Tuple


def validate_employee_id(employee_id: str) -> Tuple[bool, str]:
    """Validate employee ID format"""
    if not employee_id or len(employee_id) < 3:
        return False, "Employee ID harus minimal 3 karakter"
    if not re.match(r"^[A-Z0-9_-]+$", employee_id):
        return False, "Employee ID hanya boleh mengandung huruf besar, angka, underscore, dan dash"
    return True, ""


def validate_full_name(full_name: str) -> Tuple[bool, str]:
    """Validate full name"""
    if not full_name or len(full_name) < 3:
        return False, "Nama harus minimal 3 karakter"
    if len(full_name) > 150:
        return False, "Nama maksimal 150 karakter"
    return True, ""


def validate_department(department: str) -> Tuple[bool, str]:
    """Validate department name"""
    if not department or len(department) < 2:
        return False, "Departemen harus minimal 2 karakter"
    return True, ""


def validate_position(position: str) -> Tuple[bool, str]:
    """Validate position name"""
    if not position or len(position) < 2:
        return False, "Posisi harus minimal 2 karakter"
    return True, ""
