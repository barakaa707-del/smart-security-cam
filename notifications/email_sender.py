"""
E-posta Bildirim Modülü (Gmail SMTP)
"""

import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from datetime import datetime
from config import EMAIL_FROM, EMAIL_PASSWORD, EMAIL_TO, EMAIL_SMTP_HOST, EMAIL_SMTP_PORT

logger = logging.getLogger(__name__)


def send_alert(subject, body, image_path=None):
    try:
        msg = MIMEMultipart()
        msg['From']    = EMAIL_FROM
        msg['To']      = EMAIL_TO
        msg['Subject'] = subject

        msg.attach(MIMEText(body, 'html'))

        if image_path:
            with open(image_path, 'rb') as f:
                img = MIMEImage(f.read())
                img.add_header('Content-Disposition', 'attachment', filename='snapshot.jpg')
                msg.attach(img)

        with smtplib.SMTP(EMAIL_SMTP_HOST, EMAIL_SMTP_PORT) as server:
            server.starttls()
            server.login(EMAIL_FROM, EMAIL_PASSWORD)
            server.send_message(msg)

        logger.info(f"E-posta gönderildi: {subject}")

    except Exception as e:
        logger.error(f"E-posta hatası: {e}")


def alert_motion(snapshot_path=None, area=0):
    now = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    send_alert(
        subject="🚨 Güvenlik Kamerası — Hareket Algılandı",
        body=f"""
        <h2 style="color:#e74c3c">🚨 Hareket Algılandı!</h2>
        <p><b>Saat:</b> {now}</p>
        <p><b>Hareket Alanı:</b> {area:.0f} piksel²</p>
        <p>Güvenlik kameranız hareket tespit etti. Ekte anlık görüntü bulunmaktadır.</p>
        <hr><p style="color:#888;font-size:12px">Smart Security Camera System</p>
        """,
        image_path=snapshot_path
    )


def alert_unknown_face(snapshot_path=None):
    now = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    send_alert(
        subject="⚠️ Güvenlik Kamerası — Tanınmayan Yüz",
        body=f"""
        <h2 style="color:#e67e22">⚠️ Tanınmayan Kişi Tespit Edildi!</h2>
        <p><b>Saat:</b> {now}</p>
        <p>Kimliği doğrulanamayan bir kişi kamera önünde görüntülendi.</p>
        <p>Ekte anlık görüntü bulunmaktadır.</p>
        <hr><p style="color:#888;font-size:12px">Smart Security Camera System</p>
        """,
        image_path=snapshot_path
    )
