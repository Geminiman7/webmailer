import socks
import socket
import smtplib
import csv
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# --- SETUP PROXY ---
socks.set_default_proxy(
    socks.SOCKS5,
    "att.targetedproxies.com", 20021,
    True,
    "iw1a95",
    "4lkenl"
)
socket.socket = socks.socksocket
print("SOCKS5 proxy configured.")

# --- SMTP DETAILS ---
SMTP_SERVER = 'mail.kinachartpro.com'
SMTP_PORT = 587
SENDER_EMAIL = 'support@kinachartpro.com'
SENDER_PASSWORD = 'tiEGW8k4XgY6!tHU'

# --- EMAIL CONTENT ---
SUBJECT = "Test Bulk Email"
BODY = "Please ignore this message if you are not the intended recipient."



# File containing recipients (one email per line)
RECIPIENTS_CSV = "recipients.csv"


# --- READ RECIPIENTS ---
def read_recipients(filename):
    recipients = []
    with open(filename, newline='') as f:
        reader = csv.reader(f)
        for row in reader:
            if row and '@' in row[0]:
                recipients.append(row[0].strip())
    return recipients


# --- SEND EMAIL ---
def send_email(to_address):
    msg = MIMEMultipart()
    msg['From'] = SENDER_EMAIL
    msg['To'] = to_address
    msg['Subject'] = SUBJECT
    msg.attach(MIMEText(BODY, 'plain','uft-8'))

    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
        server.starttls()  # For TLS
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, to_address, msg.as_string())


# --- MAIN ---
def main():
    recipients = read_recipients(RECIPIENTS_CSV)
    print(f"Loaded {len(recipients)} recipients from {RECIPIENTS_CSV}")

    for recipient in recipients:
        try:
            print(f"Sending to {recipient}...")
            send_email(recipient)
            print(f"✅ Sent to {recipient}")
        except Exception as e:
            print(f"❌ Failed for {recipient}: {e}")

if __name__ == "__main__":
    main()