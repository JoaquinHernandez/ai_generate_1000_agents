import email
import imaplib
import json
import os
import smtplib
from email.header import decode_header
from email.message import EmailMessage
from typing import Callable, Dict


def _is_dry_run() -> bool:
    return os.getenv("DRY_RUN", "true").lower() == "true"


def _decode_mime(value: str) -> str:
    if not value:
        return ""
    return "".join(
        part.decode(enc or "utf-8", errors="replace") if isinstance(part, bytes) else part
        for part, enc in decode_header(value)
    )


def tool_read_emails(folder: str = "INBOX", limit: int = 3) -> str:
    addr = os.getenv("EMAIL_ADDRESS", "")
    pwd = os.getenv("EMAIL_APP_PASSWORD", "")
    if _is_dry_run() or not addr or not pwd:
        return f"[DRY_RUN] Simulated reading {limit} emails from {folder}."

    host = os.getenv("IMAP_HOST", "imap.gmail.com")
    port = int(os.getenv("IMAP_PORT", "993"))
    with imaplib.IMAP4_SSL(host, port) as mail:
        mail.login(addr, pwd)
        mail.select(folder, readonly=True)
        _, data = mail.search(None, "ALL")
        ids = data[0].split()[-limit:]
        out = []
        for msg_id in ids:
            _, msg_data = mail.fetch(msg_id, "(RFC822)")
            msg = email.message_from_bytes(msg_data[0][1])
            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() == "text/plain":
                        body = part.get_payload(decode=True).decode("utf-8", errors="replace")
                        break
            else:
                body = msg.get_payload(decode=True).decode("utf-8", errors="replace")
            out.append(
                {
                    "from": _decode_mime(msg.get("From", "")),
                    "subject": _decode_mime(msg.get("Subject", "")),
                    "snippet": body[:300],
                }
            )
        return json.dumps(out, ensure_ascii=False)


def tool_send_email(to: str, subject: str, body: str) -> str:
    addr = os.getenv("EMAIL_ADDRESS", "")
    pwd = os.getenv("EMAIL_APP_PASSWORD", "")
    if _is_dry_run() or not addr or not pwd:
        return f"[DRY_RUN] Drafted email to '{to}' | Subject: '{subject}'"

    host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    port = int(os.getenv("SMTP_PORT", "465"))
    msg = EmailMessage()
    msg["From"] = addr
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)
    with smtplib.SMTP_SSL(host, port) as server:
        server.login(addr, pwd)
        server.send_message(msg)
    return f"Sent email to '{to}' | Subject: '{subject}'"


def tool_summarize_text(text: str) -> str:
    return f"[SUMMARY] {text[:240]}"


def tool_create_note(title: str, content: str) -> str:
    return f"[NOTE_DRAFT] Title='{title}' ({len(content)} chars)"


TOOL_REGISTRY: Dict[str, Callable[..., str]] = {
    "read_emails": tool_read_emails,
    "send_email": tool_send_email,
    "summarize_text": tool_summarize_text,
    "create_note": tool_create_note,
}

SENSITIVE_TOOLS = {"send_email"}
