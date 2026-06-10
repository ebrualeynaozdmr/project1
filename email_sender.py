import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv

load_dotenv()

def send_acceptance_email(receiver_email, candidate_name):
    sender_email = os.getenv("SMTP_EMAIL")
    sender_password = os.getenv("SMTP_PASSWORD")
    
    if not sender_email or not sender_password:
        return False, "SMTP ayarları eksik. Lütfen .env dosyasını kontrol edin."

    if not receiver_email or receiver_email == "":
        return False, "Aday email adresi bulunamadı."

    # E-posta içeriğini oluşturma
    message = MIMEMultipart("alternative")
    message["Subject"] = "İş Başvurunuz Hakkında"
    message["From"] = sender_email
    message["To"] = receiver_email

    # HTML tabanlı şık bir mail içeriği
    html = f"""\
    <html>
      <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
        <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #eee; border-radius: 5px;">
            <p>Merhaba <b>{candidate_name}</b>,</p>
            <p>Son yapmış olduğunuz iş başvurunuzu dikkatle inceledik. Özgeçmişinizdeki bilgi, beceri ve deneyimlerin tam olarak aradığımız kriterlerle örtüştüğünü görmekten mutluluk duyuyoruz.</p>
            <p>Sizleri tanımak ve değerlendirme sürecimizi detaylandırmak için bir sonraki mülakat aşamasına davet ediyoruz. İnsan kaynakları ekibimiz en kısa sürede mülakat planlaması için sizinle ayrıca iletişime geçecektir.</p>
            <p>Değerli vaktiniz ve ilginiz için teşekkür ederiz.</p>
            <br>
            <p>Saygılarımızla,</p>
            <p><b>İnsan Kaynakları Ekibi</b></p>
        </div>
      </body>
    </html>
    """

    part = MIMEText(html, "html")
    message.attach(part)

    try:
        # Gmail için 465 portuyla güvenli SMTP bağlantısı
        context = smtplib.SMTP_SSL("smtp.gmail.com", 465)
        context.login(sender_email, sender_password)
        context.sendmail(sender_email, receiver_email, message.as_string())
        context.quit()
        return True, f"{candidate_name} ({receiver_email}) adresine e-posta başarıyla gönderildi."
    except Exception as e:
        return False, f"E-posta gönderiminde hata: {str(e)}"
