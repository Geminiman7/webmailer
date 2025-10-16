import smtplib
from email.message import EmailMessage

msg = EmailMessage()
msg['Subject'] = 'COngratulation'
msg['From'] = 'info@permitsfets.online'
msg['To'] = 'arrowphoto10919412ogboru@gmail.com'
msg.set_content('Thank you')

# SMTP Setup
server = smtplib.SMTP( 'mail.permitsfets.online', 587)
server.starttls()
server.login('info@permitsfets.online' 'kWRK3mF{da^')
server.send_message(msg)
server.quit()
