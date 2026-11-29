"""
Smart Agriculture - Official Account Email Sender
==================================================
Sends formal account-creation emails for Admin/Officer accounts from
the single official Gmail account (kiranandani2005@gmail.com).
Called ONLY after the account has been successfully created in the
central database.
"""
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import config
import email_config

def _get_smtp_settings():
    host = config.SMTP_HOST or getattr(email_config, "SMTP_HOST", "smtp.gmail.com")
    port = config.SMTP_PORT or getattr(email_config, "SMTP_PORT", 587)
    sender_email = config.SMTP_SENDER_EMAIL or getattr(email_config, "SENDER_EMAIL", "kiranandani2005@gmail.com")
    sender_name = config.SMTP_SENDER_NAME or getattr(email_config, "SENDER_NAME", "Smart Agriculture")
    password = config.SMTP_PASSWORD or getattr(email_config, "SENDER_APP_PASSWORD", "")
    use_tls = config.SMTP_USE_TLS
    return {
        "host": host,
        "port": port,
        "sender_email": sender_email,
        "sender_name": sender_name,
        "password": password,
        "use_tls": use_tls
    }


def build_account_email(to_email, name, role, login_email, initial_password):
    """Professional formal welcome email for a newly created Admin/Officer."""
    subject = f"Smart Agriculture - Your New {role.capitalize()} Account Has Been Created"
    role_line = f"Your Role: {role.capitalize()}"
    accent_bg = "#ede7f6" if role == "admin" else "#e3f2fd"
    accent_border = "#4527a0" if role == "admin" else "#1565c0"

    html = f"""
    <html><body style="margin:0;padding:0;background:#f1f8e9;font-family:'Segoe UI',Arial,sans-serif;">
      <div style="max-width:620px;margin:0 auto;padding:28px;">
        <div style="background:#1b5e20;border-radius:16px 16px 0 0;padding:26px;text-align:center;">
          <div style="font-size:34px;">&#127807;</div>
          <h1 style="color:#ffffff;margin:8px 0 2px;font-size:22px;">Smart Agriculture</h1>
          <p style="color:#a5d6a7;margin:0;font-size:13px;">Empowering Farming with Technology</p>
        </div>
        <div style="background:#ffffff;padding:30px 34px;border:1px solid #e0e0e0;">
          <p style="color:#263238;font-size:14px;">Dear <strong>{name}</strong>,</p>
          <p style="color:#455a64;font-size:13.5px;line-height:1.7;">
            Your official account for the <strong>Smart Agriculture</strong> platform has been
            successfully created by the System Administrator. Please find your account
            details below.</p>
          <div style="background:{accent_bg};border-left:4px solid {accent_border};padding:14px 18px;border-radius:8px;margin:18px 0;">
            <p style="margin:0;color:#37474f;font-size:15px;font-weight:700;">{role_line}</p>
          </div>
          <table style="width:100%;border-collapse:collapse;font-size:13.5px;color:#37474f;">
            <tr><td style="padding:9px 12px;background:#fafafa;border:1px solid #eceff1;"><strong>Platform</strong></td>
                <td style="padding:9px 12px;border:1px solid #eceff1;">Smart Agriculture</td></tr>
            <tr><td style="padding:9px 12px;background:#fafafa;border:1px solid #eceff1;"><strong>Full Name</strong></td>
                <td style="padding:9px 12px;border:1px solid #eceff1;">{name}</td></tr>
            <tr><td style="padding:9px 12px;background:#fafafa;border:1px solid #eceff1;"><strong>Assigned Role</strong></td>
                <td style="padding:9px 12px;border:1px solid #eceff1;">{role.capitalize()}</td></tr>
            <tr><td style="padding:9px 12px;background:#fafafa;border:1px solid #eceff1;"><strong>Login Email</strong></td>
                <td style="padding:9px 12px;border:1px solid #eceff1;">{login_email}</td></tr>
            <tr><td style="padding:9px 12px;background:#fafafa;border:1px solid #eceff1;"><strong>Initial Password</strong></td>
                <td style="padding:9px 12px;border:1px solid #eceff1;"><code style="background:#f5f5f5;padding:2px 8px;border-radius:6px;">{initial_password}</code></td></tr>
            <tr><td style="padding:9px 12px;background:#fafafa;border:1px solid #eceff1;"><strong>Login Portal</strong></td>
                <td style="padding:9px 12px;border:1px solid #eceff1;">{role.capitalize()} Login page</td></tr>
          </table>
          <p style="color:#455a64;font-size:13px;line-height:1.7;margin-top:22px;">
            You may now log in to the <strong>{role.capitalize()} Login</strong> portal of the Smart
            Agriculture platform using the credentials above. For security, we recommend
            changing your password after your first login.</p>
          <p style="color:#90a4ae;font-size:12px;">This is an official system-generated email from
            the Smart Agriculture platform. Please do not reply.</p>
          <p style="color:#37474f;font-size:13px;margin-bottom:0;">Warm regards,<br>
            <strong>System Administrator</strong><br>Smart Agriculture Team</p>
        </div>
        <div style="background:#263238;border-radius:0 0 16px 16px;padding:16px;text-align:center;">
          <p style="color:#90a4ae;font-size:11.5px;margin:0;">&copy; Smart Agriculture &middot; Sent officially from {SENDER_EMAIL}</p>
        </div>
      </div>
    </body></html>"""
    text = (f"Smart Agriculture - {role_line}\n\nDear {name},\n\n"
            f"Your {role} account has been created by the System Administrator.\n\n"
            f"Platform: Smart Agriculture\nRole: {role.capitalize()}\n"
            f"Login Email: {login_email}\nInitial Password: {initial_password}\n\n"
            f"Please login via the {role.capitalize()} portal and change your password after first login.\n\n"
            f"- System Administrator, Smart Agriculture\nSent officially from {SENDER_EMAIL}")
    return subject, text, html


def send_account_email(to_email, name, role, login_email, initial_password):
    """Send formal account welcome email using configured SMTP settings. Returns (sent: bool, detail: str)."""
    cfg = _get_smtp_settings()
    subject, text, html = build_account_email(to_email, name, role, login_email, initial_password)
    return send_transactional_email(to_email, subject, text, html)


def send_transactional_email(to_email, subject, text_body, html_body=None):
    """
    Standard transactional email sender with graceful fallback and audit logging.
    Returns (sent: bool, detail: str).
    """
    cfg = _get_smtp_settings()
    msg = MIMEMultipart("alternative")
    msg["From"] = f"{cfg['sender_name']} <{cfg['sender_email']}>"
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(text_body, "plain"))
    if html_body:
        msg.attach(MIMEText(html_body, "html"))

    if not cfg["password"]:
        msg_detail = f"Email recorded as PENDING: SMTP credentials for {cfg['sender_email']} not configured in backend/.env."
        print(f"[EMAIL PENDING] {msg_detail} (Subject: {subject} to {to_email})")
        return False, msg_detail

    try:
        with smtplib.SMTP(cfg["host"], cfg["port"], timeout=20) as server:
            if cfg.get("use_tls", True):
                server.starttls()
            server.login(cfg["sender_email"], cfg["password"])
            server.sendmail(cfg["sender_email"], [to_email], msg.as_string())
        return True, f"Email successfully delivered to {to_email} via {cfg['host']}"
    except Exception as e:
        err_msg = f"SMTP delivery failed to {to_email}: {str(e)}"
        print(f"[EMAIL ERROR] {err_msg}")
        return False, err_msg
