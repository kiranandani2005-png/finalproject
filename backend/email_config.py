"""
Smart Agriculture - Official Email Configuration
=================================================
kiranandani2005@gmail.com is the SINGLE official sender account for
all Admin/Officer account-related emails. No other/personal Gmail
accounts may be used as sender.

IMPORTANT: To actually send emails through Gmail, you must enable
2-Step Verification on kiranandani2005@gmail.com and create a
16-character "App Password" (Google Account > Security > App Passwords),
then paste it below. While SENDER_APP_PASSWORD is empty, the system
still creates accounts successfully and records the email as "pending"
(no email is lost silently - it is audited).
"""
SENDER_EMAIL = "kiranandani2005@gmail.com"
SENDER_NAME = "Smart Agriculture"
SENDER_APP_PASSWORD = ""   # <-- paste the 16-char Gmail App Password here
SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587
