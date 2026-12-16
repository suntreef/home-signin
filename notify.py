import os, smtplib
from email.mime.text import MIMEText
from email.header import Header

def notify(subject, body):
    """可选邮件通知：配置 SMTP_HOST/SMTP_USER/SMTP_PASS 后启用。
    默认收件人 fjj@muse.ai（哆啦B梦邮箱，收到后会在聊天里转告）。"""
    host = os.environ.get("SMTP_HOST", "")
    user = os.environ.get("SMTP_USER", "")
    pwd = os.environ.get("SMTP_PASS", "")
    to = os.environ.get("NOTIFY_TO", "fjj@muse.ai")
    if not (host and user and pwd):
        return "未配置SMTP，跳过邮件通知"
    port = int(os.environ.get("SMTP_PORT", "465"))
    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = Header(subject, "utf-8")
    msg["From"] = user
    msg["To"] = to
    with smtplib.SMTP_SSL(host, port, timeout=20) as s:
        s.login(user, pwd)
        s.sendmail(user, [to], msg.as_string())
    return f"已发通知邮件到 {to}"
