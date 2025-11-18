"""
Helper Utilities
"""

import os
from pathlib import Path
from datetime import datetime, time
from typing import Optional


def format_time(dt: datetime) -> str:
    """Format datetime to readable string"""
    return dt.strftime("%H:%M:%S")


def format_date(dt: datetime) -> str:
    """Format date to readable string"""
    return dt.strftime("%d-%m-%Y")


def save_image(image_data, destination: str) -> bool:
    """Save image to file"""
    try:
        Path(destination).parent.mkdir(parents=True, exist_ok=True)
        if isinstance(image_data, str):
            # If it's a file path, copy it
            import shutil
            shutil.copy(image_data, destination)
        else:
            # If it's numpy array, use cv2 to save
            import cv2
            cv2.imwrite(destination, image_data)
        return True
    except Exception as e:
        return False


def get_file_size(filepath: str) -> str:
    """Get human-readable file size"""
    try:
        size = os.path.getsize(filepath)
        for unit in ["B", "KB", "MB", "GB"]:
            if size < 1024.0:
                return f"{size:.2f} {unit}"
            size /= 1024.0
        return f"{size:.2f} TB"
    except:
        return "Unknown"


def time_to_string(t: time) -> str:
    """Convert time object to string"""
    return t.strftime("%H:%M:%S") if t else "-"


def string_to_time(s: str) -> Optional[time]:
    """Convert string to time object"""
    try:
        return datetime.strptime(s, "%H:%M:%S").time()
    except:
        return None
