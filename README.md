# FaceAttend Pro - Sistem Absensi Karyawan Berbasis Pengenalan Wajah

Aplikasi desktop Python dengan GUI PyQt6 untuk sistem absensi otomatis menggunakan teknologi pengenalan wajah dengan OpenCV dan face_recognition library.

## Fitur Utama

✓ **Registrasi Wajah Karyawan** - Tangkap dan simpan data wajah karyawan dengan face encoding  
✓ **Absensi Real-time** - Sistem pengenalan wajah otomatis untuk pencatatan absensi  
✓ **Liveness Detection** - Deteksi apakah wajah adalah orang asli atau foto/layar  
✓ **Admin Panel** - Manajemen data karyawan (aktivasi/deaktivasi)  
✓ **Laporan Kehadiran** - Generate laporan dan export ke Excel  
✓ **Pengaturan Sistem** - Konfigurasi tolerance, threshold, dan parameter lainnya  
✓ **Database Terpusat** - MySQL untuk penyimpanan data terstruktur

## Tech Stack

- **Backend**: Python 3.9+
- **GUI**: PyQt6
- **Computer Vision**: OpenCV, face_recognition, dlib
- **Database**: MySQL 5.7+
- **Utilities**: pandas (export), bcrypt (hashing), python-dotenv

## Instalasi

Lihat `INSTALLATION_GUIDE.md` untuk panduan instalasi lengkap.

Quick Start:
\`\`\`bash
# 1. Setup virtual environment
python -m venv venv
source venv/bin/activate  # atau venv\Scripts\activate (Windows)

# 2. Install dependencies
pip install -r requirements.txt

# 3. Setup database
mysql -u root -p < scripts/01_setup_database.sql

# 4. Konfigurasi .env
cp .env.example .env
# Edit .env dengan settings Anda

# 5. Jalankan aplikasi
python main.py
\`\`\`

## Struktur Proyek

\`\`\`
face-attend-pro/
├── main.py                      # Entry point aplikasi
├── requirements.txt             # Python dependencies
├── README.md                    # File ini
├── INSTALLATION_GUIDE.md        # Panduan instalasi
├── .env.example                 # Template environment config
│
├── scripts/
│   ├── 01_setup_database.sql    # Database schema
│   └── init_db.py               # Python DB init script
│
├── src/
│   ├── __init__.py
│   ├── config.py                # Konfigurasi aplikasi
│   ├── logger.py                # Setup logging
│   │
│   ├── database/
│   │   ├── __init__.py
│   │   ├── connection.py        # Database connection manager
│   │   └── models.py            # Data models & queries
│   │
│   ├── face_recognition/
│   │   ├── __init__.py
│   │   ├── face_detector.py     # Face detection (OpenCV)
│   │   ├── face_encoder.py      # Face encoding (face_recognition)
│   │   └── liveness.py          # Liveness detection
│   │
│   ├── gui/
│   │   ├── __init__.py
│   │   ├── main_window.py       # Main application window
│   │   └── screens/
│   │       ├── __init__.py
│   │       ├── dashboard.py     # Dashboard screen
│   │       ├── registration.py  # Face registration screen
│   │       ├── attendance.py    # Attendance recording screen
│   │       ├── admin_panel.py   # Admin management
│   │       ├── reports.py       # Reports & export
│   │       └── settings.py      # System settings
│   │
│   └── utils/
│       ├── __init__.py
│       ├── validators.py        # Input validation
│       └── helpers.py           # Utility functions
│
├── data/
│   ├── faces/                   # Foto wajah karyawan
│   ├── logs/                    # Application logs
│   ├── exports/                 # Export files
│   └── cache/                   # Cache files
│
└── tests/                       # Unit tests (opsional)
\`\`\`

## Penggunaan

### 1. Registrasi Karyawan Baru
1. Buka aplikasi → Menu "View" → "Registrasi Wajah"
2. Isi data karyawan (ID, Nama, Departemen, Posisi)
3. Klik "Mulai Kamera"
4. Klik "Ambil Foto Wajah" ketika wajah terdeteksi
5. Klik "Daftar Karyawan" untuk menyimpan

### 2. Absensi Karyawan
1. Menu "View" → "Absensi"
2. Klik "Mulai Scan Wajah"
3. Hadapkan wajah ke kamera
4. Sistem otomatis mengenali dan mencatat absensi

### 3. Generate Laporan
1. Menu "Tools" → "Laporan"
2. Pilih rentang tanggal dan karyawan (opsional)
3. Klik "Generate Report"
4. Klik "Export to Excel" untuk menyimpan

### 4. Admin Panel
1. Menu "Tools" → "Admin Panel"
2. Lihat semua karyawan, status, dan informasi
3. Bisa deaktivasi karyawan jika diperlukan

### 5. Pengaturan Sistem
1. Menu "Tools" → "Pengaturan"
2. Ubah tolerance, liveness threshold, tardy time, dll
3. Klik "Simpan Pengaturan"

## Database Schema

### Tabel: employees
\`\`\`sql
- id (INT PRIMARY KEY)
- employee_id (VARCHAR UNIQUE)
- full_name (VARCHAR)
- department (VARCHAR)
- position (VARCHAR)
- face_encoding (LONGTEXT - JSON)
- image_path (VARCHAR)
- is_active (BOOLEAN)
- created_at, updated_at (TIMESTAMP)
\`\`\`

### Tabel: attendance_logs
\`\`\`sql
- id (INT PRIMARY KEY)
- employee_id (INT FOREIGN KEY)
- date (DATE)
- check_in_time, check_out_time (TIME)
- total_duration (TIME)
- status (ENUM: PRESENT, TARDY, ABSENT, OVERTIME)
- liveness_score, confidence_score (FLOAT)
- created_at, updated_at (TIMESTAMP)
\`\`\`

### Tabel: settings
\`\`\`sql
- setting_key (VARCHAR PRIMARY KEY)
- setting_value (TEXT)
- description (TEXT)
\`\`\`

### Tabel: users
\`\`\`sql
- id (INT PRIMARY KEY)
- username (VARCHAR UNIQUE)
- password_hash (VARCHAR)
- role (ENUM: ADMIN, MANAGER, VIEWER)
- is_active (BOOLEAN)
\`\`\`

### Tabel: audit_logs
\`\`\`sql
- id (INT PRIMARY KEY)
- user_id (INT FOREIGN KEY)
- action, resource (VARCHAR)
- old_value, new_value (TEXT)
- created_at (TIMESTAMP)
\`\`\`

## Konfigurasi

Edit file `.env` untuk mengubah settings:

\`\`\`ini
# Database
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=face_attend_db

# App
APP_DEBUG=False
APP_LOG_LEVEL=INFO

# Camera
CAMERA_ID=0
CAMERA_WIDTH=640
CAMERA_HEIGHT=480

# Face Recognition
FACE_TOLERANCE=0.6          # 0.0-1.0 (lower = stricter)
LIVENESS_THRESHOLD=0.7      # 0.0-1.0
\`\`\`

## Troubleshooting

### Error: "No module named 'cv2'"
\`\`\`bash
pip install --upgrade opencv-python
\`\`\`

### Error: "Failed to connect to MySQL"
- Pastikan MySQL server running
- Verifikasi username, password, dan port
- Check firewall settings

### Error: "No faces detected"
- Pastikan pencahayaan cukup
- Posisikan wajah langsung ke kamera
- Coba dari jarak 30-60cm

### Performance Issues
- Reduce CAMERA_WIDTH/HEIGHT di .env
- Disable debug mode
- Close other applications

## Default Login

**Username**: admin  
**Password**: admin123  

**PENTING**: Ubah password setelah login pertama!

## Lisensi

MIT License - Lihat LICENSE file untuk detail

## Support

Untuk bug reports, feature requests, atau pertanyaan:
1. Check documentation
2. Review INSTALLATION_GUIDE.md
3. Contact: [your-email]

---

**FaceAttend Pro v1.0** - Modern Employee Attendance System with Face Recognition
