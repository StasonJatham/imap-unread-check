import imaplib
import os
import ssl
from email import policy
from email.parser import BytesParser

from dotenv import load_dotenv

load_dotenv()

with imaplib.IMAP4(
    os.environ["IMAP_HOST"], int(os.environ.get("IMAP_PORT", "143")), timeout=10
) as inbox:
    inbox.starttls(ssl.create_default_context())
    inbox.login(os.environ["IMAP_USER"], os.environ["IMAP_PASSWORD"])
    status, _ = inbox.select("INBOX", readonly=True)
    if status != "OK":
        raise RuntimeError("Could not open INBOX")
    status, results = inbox.search(None, "UNSEEN")
    if status != "OK":
        raise RuntimeError("Could not search INBOX")
    for number in results[0].split()[-5:]:
        status, parts = inbox.fetch(number, "(BODY.PEEK[HEADER.FIELDS (SUBJECT)])")
        if status != "OK":
            raise RuntimeError(f"Could not fetch message {number.decode()}")
        for part in parts:
            if isinstance(part, tuple):
                header = BytesParser(policy=policy.default).parsebytes(part[1])
                print(header.get("Subject", "(no subject)"))
