import smtplib
import os
from email.message import EmailMessage
from dotenv import load_dotenv
import secrets
import string
import cloudinary
import cloudinary.uploader

# Load credentials from .env file
load_dotenv()

EMAIL_ADDRESS = os.getenv("EMAIL_USER")
EMAIL_PASSWORD = os.getenv("EMAIL_PASS")

cloudinary.config(
    cloud_name = os.getenv('CLOUD_NAME'),
    api_key = os.getenv('CLOUD_API_KEY'),
    api_secret = os.getenv('CLOUD_API_SECRET'),
    secure = True
)

def send_email(subject, recipient, body):
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = recipient

    # Plain-text fallback
    msg.set_content("This email contains HTML content. Please enable HTML to view it.")

    # HTML content
    msg.add_alternative(body, subtype="html")

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            smtp.send_message(msg)
        print("Email sent successfully.")
    except Exception as e:
        print("Failed to send email:", e)


def body(name, temp_password):
    return f"""
<!DOCTYPE html>
<html>
  <head>
    <meta charset="UTF-8">
    <title>Temporary Password</title>
  </head>
  <body style="font-family: Arial, sans-serif; background-color: #f8f9fa; padding: 20px;">
    <table style="max-width: 600px; margin: auto; background-color: #ffffff; border: 1px solid #dee2e6; border-radius: 8px; padding: 20px;">
      <tr>
        <td style="text-align: center;">
          <h2 style="color: #0d6efd;">Blueprint Marketing</h2>
          <p style="font-size: 16px; color: #212529;">
            Hello {name},
          </p>
          <p style="font-size: 16px; color: #212529;">
            Here is your temporary password. Please use it to log in and update your password immediately.
          </p>
          <p style="font-size: 18px; font-weight: bold; background-color: #e9ecef; padding: 10px; border-radius: 5px; display: inline-block;">
            {temp_password}
          </p>
          <p style="font-size: 14px; color: #6c757d; margin-top: 30px;">
            If you didn't request this, please ignore this message or contact support.
          </p>
          <p style="font-size: 14px; color: #6c757d;">
            Regards,<br>
            The Blueprint Team
          </p>
        </td>
      </tr>
    </table>
  </body>
</html>
"""



def generate_temp_password(length=10):
    characters = string.ascii_letters + string.digits  # A-Z, a-z, 0-9
    return ''.join(secrets.choice(characters) for _ in range(length))