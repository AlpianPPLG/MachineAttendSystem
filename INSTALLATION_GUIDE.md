# FaceAttend Pro - Installation Guide

## Prerequisites
- Python 3.9 atau lebih tinggi
- MySQL Server 5.7 atau lebih tinggi
- Webcam/Camera
- Git (opsional)

## Step-by-Step Installation

### 1. Clone atau Download Project
\`\`\`bash
git clone <repository-url>
cd face-attend-pro
\`\`\`

### 2. Buat Virtual Environment
\`\`\`bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
\`\`\`

### 3. Install Dependencies
\`\`\`bash
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
\`\`\`

### 4. Setup Database MySQL
\`\`\`bash
# Buka MySQL Command Line atau MySQL Workbench
# Login ke MySQL sebagai root user

mysql -u root -p
\`\`\`

Kemudian jalankan SQL script:
\`\`\`bash
source scripts/01_setup_database.sql;
\`\`\`

Atau copy-paste semua SQL commands dari `scripts/01_setup_database.sql` ke MySQL editor.

### 5. Konfigurasi Environment Variables
Buat file `.env` di root directory:
\`\`\`
# Database Configuration
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=face_attend_db
DB_PORT=3306

# Application Settings
APP_DEBUG=False
APP_LOG_LEVEL=INFO
APP_THEME=dark

# Camera Settings
CAMERA_ID=0
CAMERA_WIDTH=640
CAMERA_HEIGHT=480

# Face Recognition Settings
FACE_TOLERANCE=0.6
LIVENESS_THRESHOLD=0.7
\`\`\`

### 6. Buat Directory Struktur
\`\`\`bash
mkdir -p data/faces
mkdir -p data/logs
mkdir -p data/exports
mkdir -p data/cache
\`\`\`

### 7. Jalankan Aplikasi
\`\`\`bash
python main.py
\`\`\`

## Database Installation Troubleshooting

### Jika error "Access denied for user 'root'@'localhost'"
\`\`\`bash
mysql -u root -p -e "SELECT 1;"
# Masukkan password MySQL Anda
\`\`\`

### Jika error "Unknown database 'face_attend_db'"
\`\`\`bash
mysql -u root -p < scripts/01_setup_database.sql
\`\`\`

### Reset Database (Jika diperlukan)
\`\`\`bash
mysql -u root -p -e "DROP DATABASE IF EXISTS face_attend_db;"
mysql -u root -p < scripts/01_setup_database.sql
\`\`\`

## Verifikasi Installation

### 1. Test Python & Dependencies
\`\`\`bash
python -c "import cv2, face_recognition, PyQt6; print('All dependencies OK')"
\`\`\`

### 2. Test MySQL Connection
\`\`\`bash
mysql -u root -p -h localhost -e "USE face_attend_db; SELECT COUNT(*) FROM settings;"
\`\`\`

### 3. Test Camera
Jalankan aplikasi - klik "Test Camera" di settings untuk verifikasi webcam

## Troubleshooting

### Issue: "No module named 'cv2'"
\`\`\`bash
pip install --upgrade opencv-python
\`\`\`

### Issue: "Failed to connect to MySQL"
- Pastikan MySQL Server running: `mysql.server start` (macOS) atau Services (Windows)
- Verifikasi credentials di `.env`
- Check MySQL port (default 3306)

### Issue: "Camera not detected"
- Verifikasi camera terpasang
- Check device manager/system preferences
- Coba camera ID 0, 1, 2 di settings

### Issue: "dlib installation fails"
Windows/Mac:
\`\`\`bash
# Pastikan Visual C++ Build Tools installed (Windows)
pip install cmake
pip install dlib
\`\`\`

## Default Login Credentials
- Username: `admin`
- Password: `admin123`

**PENTING: Ubah password default setelah login pertama!**

## Struktur Direktori
\`\`\`
face-attend-pro/
├── main.py                 # Entry point aplikasi
├── requirements.txt        # Python dependencies
├── .env                    # Environment configuration (dibuat manual)
├── INSTALLATION_GUIDE.md   # File ini
├── scripts/
│   ├── 01_setup_database.sql  # Database schema
│   └── init_db.py          # Python script untuk setup DB
├── src/
│   ├── __init__.py
│   ├── config.py           # Konfigurasi aplikasi
│   ├── logger.py           # Logging setup
│   ├── database/
│   │   ├── connection.py   # Database connection manager
│   │   └── models.py       # Data models
│   ├── face_recognition/
│   │   ├── face_detector.py
│   │   ├── face_encoder.py
│   │   └── liveness.py
│   ├── gui/
│   │   ├── main_window.py
│   │   ├── screens/
│   │   └── components/
│   └── utils/
│       ├── validators.py
│       └── helpers.py
├── data/
│   ├── faces/              # Menyimpan foto karyawan
│   ├── logs/               # Application logs
│   ├── exports/            # Export laporan
│   └── cache/              # Cache files
└── tests/                  # Unit tests
\`\`\`

## Next Steps
1. Baca dokumentasi feature di `FEATURES.md`
2. Jalankan aplikasi: `python main.py`
3. Login dengan credentials default
4. Mulai registrasi karyawan
5. Test fitur attendance

---
*FaceAttend Pro v1.0 - Attendance System with Face Recognition*
