# 🔒 Smart Security Camera — Akıllı Güvenlik Kamerası

Raspberry Pi üzerinde çalışan, hareket algılama + yüz tanıma + anlık bildirim + canlı web dashboard özelliklerine sahip tam kapsamlı güvenlik sistemi.

## ✨ Özellikler

- 🎥 Gerçek zamanlı kamera akışı (Pi Camera / USB)
- 🏃 OpenCV ile hareket algılama
- 👤 face_recognition ile yüz tanıma (tanınan / tanınmayan kişi ayrımı)
- 📸 Hareket/yüz tespitinde otomatik fotoğraf & video kaydı
- 📱 Telegram anlık bildirim (fotoğraflı)
- 📧 E-posta bildirimi (Gmail SMTP)
- 🌐 Flask canlı web dashboard (LAN üzerinden erişim)
- 📊 Olay geçmişi ve istatistikler
- 🔇 Sessiz saatler & hassasiyet ayarları

## 🔧 Donanım

| Bileşen | Açıklama |
|---------|----------|
| Raspberry Pi 4 (2GB+) | Ana işlem birimi |
| Pi Camera v2 / USB Webcam | Görüntü kaynağı |
| MicroSD 32GB+ | İşletim sistemi ve kayıtlar |
| İnternet bağlantısı | Bildirimler için |

## 📁 Proje Yapısı

```
smart-security-cam/
├── camera/
│   ├── detector.py       # Hareket algılama (OpenCV)
│   └── recognizer.py     # Yüz tanıma (face_recognition)
├── notifications/
│   ├── telegram_bot.py   # Telegram bildirimleri
│   └── email_sender.py   # E-posta bildirimleri
├── web/
│   ├── dashboard.py      # Flask web sunucusu
│   ├── templates/        # HTML şablonları
│   └── static/           # CSS / JS
├── main.py               # Ana uygulama
├── config.py             # Tüm ayarlar
├── known_faces/          # Tanınan kişi fotoğrafları
├── recordings/           # Kaydedilen videolar
├── logs/                 # Olay logları
└── requirements.txt
```

## 🚀 Kurulum

```bash
# Sistem kütüphaneleri
sudo apt update
sudo apt install -y python3-pip cmake libopenblas-dev liblapack-dev \
    libx11-dev libgtk-3-dev python3-picamera2

# Python paketleri
pip3 install -r requirements.txt
```

### Ayarlar

`config.py` dosyasını düzenleyin:
```python
TELEGRAM_TOKEN   = "YOUR_BOT_TOKEN"
TELEGRAM_CHAT_ID = "YOUR_CHAT_ID"
EMAIL_FROM       = "your@gmail.com"
EMAIL_PASSWORD   = "app_password"
EMAIL_TO         = "alert@email.com"
```

### Tanınan yüzler ekle

```bash
# known_faces/ klasörüne kişi başına bir fotoğraf ekle
cp ali.jpg known_faces/Ali.jpg
cp zeynep.jpg known_faces/Zeynep.jpg
python3 main.py --encode  # Yüzleri kodla
```

### Çalıştır

```bash
python3 main.py
# Web dashboard: http://raspberrypi.local:5000
```

### Otomatik başlatma (systemd)

```bash
sudo cp smart-cam.service /etc/systemd/system/
sudo systemctl enable smart-cam
sudo systemctl start smart-cam
```

## 📡 Web Dashboard

Aynı ağdaki herhangi bir cihazdan erişin:
```
http://raspberrypi.local:5000
http://192.168.1.X:5000
```

---

**Geliştirici:** Anas Baraka  
**GitHub:** [barakaa707-del](https://github.com/barakaa707-del)  
**LinkedIn:** [anas-baraka-1956ba34a](https://www.linkedin.com/in/anas-baraka-1956ba34a/)
