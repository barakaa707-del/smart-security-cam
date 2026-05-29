"""
Telegram Bildirim Modülü
"""

import logging
import requests
from config import TELEGRAM_TOKEN, TELEGRAM_CHAT_ID, TELEGRAM_SEND_PHOTO

logger = logging.getLogger(__name__)
BASE_URL = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"


def send_message(text):
    try:
        r = requests.post(f"{BASE_URL}/sendMessage",
                          json={"chat_id": TELEGRAM_CHAT_ID, "text": text, "parse_mode": "HTML"},
                          timeout=10)
        r.raise_for_status()
        logger.info("Telegram mesajı gönderildi")
    except Exception as e:
        logger.error(f"Telegram hata: {e}")


def send_photo(image_path, caption=""):
    try:
        with open(image_path, 'rb') as f:
            r = requests.post(f"{BASE_URL}/sendPhoto",
                              data={"chat_id": TELEGRAM_CHAT_ID, "caption": caption},
                              files={"photo": f},
                              timeout=15)
        r.raise_for_status()
        logger.info("Telegram fotoğraf gönderildi")
    except Exception as e:
        logger.error(f"Telegram fotoğraf hatası: {e}")


def alert_motion(snapshot_path=None, area=0):
    text = (f"🚨 <b>HAREKET ALGILANDI</b>\n"
            f"📐 Alan: {area:.0f} px²\n"
            f"🕐 Saat: {__import__('datetime').datetime.now().strftime('%H:%M:%S')}")
    if snapshot_path and TELEGRAM_SEND_PHOTO:
        send_photo(snapshot_path, caption=text)
    else:
        send_message(text)


def alert_unknown_face(snapshot_path=None):
    text = (f"⚠️ <b>TANILINMAYAN YÜZ</b>\n"
            f"👤 Kimlik doğrulanamadı\n"
            f"🕐 {__import__('datetime').datetime.now().strftime('%H:%M:%S')}")
    if snapshot_path and TELEGRAM_SEND_PHOTO:
        send_photo(snapshot_path, caption=text)
    else:
        send_message(text)


def alert_known_face(name, snapshot_path=None):
    text = (f"✅ <b>Tanınan Kişi: {name}</b>\n"
            f"🕐 {__import__('datetime').datetime.now().strftime('%H:%M:%S')}")
    send_message(text)
