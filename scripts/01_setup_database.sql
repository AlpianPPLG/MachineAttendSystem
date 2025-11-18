-- ============================================
-- FaceAttend Pro - Database Setup Script
-- ============================================
-- Buat Database
CREATE DATABASE IF NOT EXISTS face_attend_db;
USE face_attend_db;

-- ============================================
-- 1. Tabel Karyawan (employees)
-- ============================================
CREATE TABLE IF NOT EXISTS employees (
    id INT PRIMARY KEY AUTO_INCREMENT,
    employee_id VARCHAR(10) UNIQUE NOT NULL,
    full_name VARCHAR(150) NOT NULL,
    department VARCHAR(100),
    position VARCHAR(100),
    -- Menyimpan 128-dimensi face encoding (disimpan sebagai JSON string)
    face_encoding LONGTEXT NOT NULL,
    -- Path ke gambar PNG yang tersimpan secara lokal
    image_path VARCHAR(500) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_employee_id (employee_id),
    INDEX idx_is_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- 2. Tabel Log Kehadiran (attendance_logs)
-- ============================================
CREATE TABLE IF NOT EXISTS attendance_logs (
    id INT PRIMARY KEY AUTO_INCREMENT,
    employee_id INT NOT NULL,
    date DATE NOT NULL,
    check_in_time TIME,
    check_out_time TIME,
    total_duration TIME,
    status ENUM('PRESENT', 'TARDY', 'ABSENT', 'OVERTIME') NOT NULL DEFAULT 'PRESENT',
    liveness_score FLOAT DEFAULT NULL,
    confidence_score FLOAT DEFAULT NULL,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE RESTRICT,
    UNIQUE KEY unique_checkin (employee_id, date),
    INDEX idx_date (date),
    INDEX idx_employee_date (employee_id, date),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- 3. Tabel Pengaturan Sistem (settings)
-- ============================================
CREATE TABLE IF NOT EXISTS settings (
    setting_key VARCHAR(50) PRIMARY KEY,
    setting_value TEXT NOT NULL,
    description TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- 4. Tabel Admin/Users (users)
-- ============================================
CREATE TABLE IF NOT EXISTS users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('ADMIN', 'MANAGER', 'VIEWER') NOT NULL DEFAULT 'VIEWER',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_username (username),
    INDEX idx_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- 5. Tabel Audit Log (audit_logs)
-- ============================================
CREATE TABLE IF NOT EXISTS audit_logs (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    action VARCHAR(100) NOT NULL,
    resource VARCHAR(100),
    resource_id INT,
    old_value TEXT,
    new_value TEXT,
    ip_address VARCHAR(45),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_created_at (created_at),
    INDEX idx_action (action)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Insert Default Settings
-- ============================================
INSERT INTO settings (setting_key, setting_value, description) VALUES
('FACE_RECOGNITION_TOLERANCE', '0.6', 'Ambang batas kesamaan wajah untuk identifikasi (0.0-1.0)'),
('TARDY_TIME', '08:00:00', 'Batas waktu Check-In dianggap Tardy'),
('MAX_WORK_HOURS', '08:00:00', 'Durasi kerja normal harian'),
('LIVENESS_THRESHOLD', '0.7', 'Threshold untuk Liveness Detection'),
('MAX_FACE_ATTEMPTS', '3', 'Maksimal percobaan scan wajah'),
('SYSTEM_NAME', 'FaceAttend Pro', 'Nama sistem aplikasi'),
('CAMERA_RESOLUTION', '640x480', 'Resolusi kamera default')
ON DUPLICATE KEY UPDATE setting_value=VALUES(setting_value);

-- ============================================
-- Insert Default Admin User
-- ============================================
INSERT INTO users (username, password_hash, role) VALUES
('admin', '$2b$12$R9h7cIPz0gi.URNNX3kh2OPST9/PgBkqquzi.Ss7KIUgO2t0jKMm6', 'ADMIN')
ON DUPLICATE KEY UPDATE username=VALUES(username);

COMMIT;
