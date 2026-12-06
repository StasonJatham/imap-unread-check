import argparse
import os
import smtplib
import ssl
from email.message import EmailMessage

from dotenv import load_dotenv


def submit(host, port, mode, user, password, message):
    context = ssl.create_default_context()
    if mode == "implicit":
        connection = smtplib.SMTP_SSL(host, port, timeout=10, context=context)
    else:
        connection = smtplib.SMTP(host, port, timeout=10)
    with connection as smtp:
        if mode == "starttls":
            smtp.starttls(context=context)
        if user:
            smtp.login(user, password)
        if message is not None:
            smtp.send_message(message)
        elif smtp.noop()[0] != 250:
            raise RuntimeError("SMTP server did not accept NOOP")


def main():
    parser = argparse.ArgumentParser(description="Send one test email over TLS")
    mode_group = parser.add_mutually_exclusive_group(required=True)
    mode_group.add_argument("--probe", action="store_true", help="Check SMTP without sending")
    mode_group.add_argument("--to", help="Send to this address")
    parser.add_argument("--subject", default="Python SMTP test")
    parser.add_argument("--body", default="This is a test from the Python SMTP script.")
    args = parser.parse_args()

    load_dotenv()
    host = os.environ.get("SMTP_HOST")
    mode = os.environ.get("SMTP_TLS_MODE", "starttls")
    user, password = os.environ.get("SMTP_USER"), os.environ.get("SMTP_PASSWORD")
    if not host or mode not in {"starttls", "implicit"}:
        parser.error("set SMTP_HOST and use starttls or implicit for SMTP_TLS_MODE")
    if bool(user) != bool(password):
        parser.error("set both SMTP_USER and SMTP_PASSWORD, or leave both empty")
    port = int(os.environ.get("SMTP_PORT", "587" if mode == "starttls" else "465"))

    message = None
    if args.to:
        sender = os.environ.get("SMTP_FROM") or user
        if not sender:
            parser.error("set SMTP_FROM to the sender address")
        message = EmailMessage()
        message["From"] = sender
        message["To"] = args.to
        if len(message["To"].addresses) != 1 or not message["To"].addresses[0].domain:
            parser.error("--to must contain one email address")
        message["Subject"] = args.subject
        message.set_content(args.body)

    submit(host, port, mode, user, password, message)
    print("SMTP probe succeeded" if args.probe else "Test email submitted")


if __name__ == "__main__":
    main()
