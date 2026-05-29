"""
Smart Security Camera — Tüm Ayarlar
config.py dosyasını kendi bilgilerinizle güncelleyin.
"""

import os

# ─── Kamera ───────────────────────────────────────────────────────────────────
CAMERA_INDEX      = 0          # 0 = Pi Camera / USB cam
FRAME_WIDTH       = 1280
FRAME_HEIGHT      = 720
FPS               = 20
FLIP_HORIZONTAL   = False
FLIP_VERTICAL     = False

# ─── Hareket Algılama ─────────────────────────────────────────────────────────
MOTION_THRESHOLD        = 500    # Min. değişen piksel sayısı
MOTION_BLUR_SIZE        = 21     # Gaussian blur kernel
MOTION_COOLDOWN_SEC     = 3      # Arka arkaya uyarı arası bekleme
RECORD_SECONDS_AFTER    = 10     # Hareketten sonra kaç sn kaydet

# ─── Yüz Tanıma ───────────────────────────────────────────────────────────────
FACE_RECOGNITION_ENABLED   = True
FACE_TOLERANCE             = 0.55    # Düşük = daha sıkı eşleşme
FACE_MODEL                 = "hog"   # "hog" (hızlı) veya "cnn" (doğru)
UNKNOWN_FACE_ALERT         = True    # Tanınmayan yüzde uyarı gönder
KNOWN_FACES_DIR            = "known_faces"
ENCODINGS_FILE             = "known_faces/encodings.pkl"

# ─── Telegram ─────────────────────────────────────────────────────────────────
TELEGRAM_ENABLED  = True
TELEGRAM_TOKEN    = os.getenv("TELEGRAM_TOKEN", "YOUR_BOT_TOKEN")
TELEGRAM_CHAT_ID  = os.getenv("TELEGRAM_CHAT_ID", "YOUR_CHAT_ID")
TELEGRAM_SEND_PHOTO = True    # Fotoğrafla bildirim gönder

# ─── E-posta ──────────────────────────────────────────────────────────────────
EMAIL_ENABLED   = True
EMAIL_FROM      = os.getenv("EMAIL_FROM",     "your@gmail.com")
EMAIL_PASSWORD  = os.getenv("EMAIL_PASSWORD", "your_app_password")
EMAIL_TO        = os.getenv("EMAIL_TO",       "alert@email.com")
EMAIL_SMTP_HOST = "smtp.gmail.com"
EMAIL_SMTP_PORT = 587

# ─── Kayıt ────────────────────────────────────────────────────────────────────
RECORDINGS_DIR         = "recordings"
LOGS_DIR               = "logs"
SAVE_SNAPSHOTS         = True
MAX_RECORDING_DAYS     = 7     # Eski kayıtları otomatik sil

# ─── Web Dashboard ────────────────────────────────────────────────────────────
WEB_HOST    = "0.0.0.0"
WEB_PORT    = 5000
WEB_DEBUG   = False

# ─── Sessiz Saatler ───────────────────────────────────────────────────────────
QUIET_HOURS_ENABLED = False
QUIET_HOUR_START    = 23   # 23:00
QUIET_HOUR_END      = 7    # 07:00
