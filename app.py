import os
import csv
import smtplib
import socks
import socket
from flask import Flask, render_template, request, send_from_directory
from werkzeug.utils import secure_filename
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime

UPLOAD_FOLDER = 'uploads'
LOG_FOLDER = 'logs'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(LOG_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.secret_key = 'secret'

# Set global SOCKS5 proxy
socks.setdefaultproxy(
    socks.SOCKS5,
    "att.targetedproxies.com", 20021,
    True,
    "iw1a95",
    "4lkenl"
)
socket.socket = socks.socksocket

# Hardcoded SMTP Credentials
SMTP_SERVER = 'mail.primeschart.org'
SMTP_PORT = 587
SENDER_EMAIL = 'finance@primeschart.org'
SENDER_PASSWORD = 'QpB,n@jAj_.6;O3h'

@app.route('/')
def index():
    return render_template('index.html', message=None, results=[])

@app.route('/send-emails', methods=['POST'])
def send_emails():
    subject = request.form['subject']
    body = request.form['body']
    attachment = request.files.get('attachment')
    recipient_csv = request.files.get('csv')

    if not all([subject, body, recipient_csv]):
        return render_template('index.html', error='All required fields must be filled.')

    # Save attachment
    attachment_path = None
    attachment_filename = ""
    if attachment and attachment.filename:
        attachment_filename = secure_filename(attachment.filename)
        attachment_path = os.path.join(UPLOAD_FOLDER, attachment_filename)
        attachment.save(attachment_path)

    # Load recipients
    try:
        csv_content = recipient_csv.stream.read().decode('utf-8-sig')
        reader = csv.reader(csv_content.splitlines())
        recipients = [row[0].strip() for row in reader if row]
    except Exception as e:
        return render_template('index.html', error=f'CSV error: {e}')

    log_path = os.path.join(LOG_FOLDER, 'email_log.csv')
    with open(log_path, 'w', newline='', encoding='utf-8') as log_file:
        log_writer = csv.writer(log_file)
        log_writer.writerow(['Recipient', 'Status', 'Timestamp'])

        results = []

        for recipient in recipients:
            msg = MIMEMultipart()
            msg['From'] = SENDER_EMAIL
            msg['To'] = recipient
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'html'))

            if attachment_path:
                with open(attachment_path, "rb") as f:
                    part = MIMEBase('application', 'octet-stream')
                    part.set_payload(f.read())
                    encoders.encode_base64(part)
                    part.add_header('Content-Disposition', f'attachment; filename="{attachment_filename}"')
                    msg.attach(part)

            try:
                server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
                server.starttls()
                server.login(SENDER_EMAIL, SENDER_PASSWORD)
                server.send_message(msg)
                status = 'Sent'
            except Exception as e:
                status = f'Failed - {e}'
            finally:
                if 'server' in locals():
                    server.quit()

            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            log_writer.writerow([recipient, status, timestamp])
            results.append({'recipient': recipient, 'status': status, 'timestamp': timestamp})

    return render_template('index.html', results=results)

@app.route('/download-log')
def download_log():
    return send_from_directory(LOG_FOLDER, 'email_log.csv', as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)
