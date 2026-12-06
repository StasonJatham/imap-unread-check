import argparse
import imaplib
import os
import ssl
from email import policy
from email.parser import BytesParser

from dotenv import load_dotenv


def checked(result, operation):
    status, data = result
    if status != "OK":
        raise RuntimeError(f"Could not {operation}")
    return data


def headers(inbox, uid):
    parts = checked(
        inbox.uid("fetch", uid, "(BODY.PEEK[HEADER.FIELDS (SUBJECT FROM DATE)])"),
        f"fetch UID {uid.decode()}",
    )
    for part in parts:
        if isinstance(part, tuple):
            return BytesParser(policy=policy.default).parsebytes(part[1])
    raise RuntimeError(f"Message UID {uid.decode()} is unavailable")


def main():
    parser = argparse.ArgumentParser(description="Check an IMAP mailbox without changing flags")
    parser.add_argument("--mailbox", default="INBOX")
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--all", action="store_true", help="Include read messages")
    parser.add_argument("--details", action="store_true", help="Show UID, sender, and date")
    parser.add_argument("--uid", type=int, help="Look up one message by UID")
    parser.add_argument("--count", action="store_true", help="Print matching message count")
    args = parser.parse_args()
    if args.limit < 1 or (args.uid is not None and not 1 <= args.uid <= 4294967295):
        parser.error("limit must be positive and UID must be in the IMAP UID range")
    if args.uid is not None and (args.count or args.all):
        parser.error("--uid cannot be combined with --count or --all")
    if any(ord(char) < 32 or ord(char) > 126 for char in args.mailbox):
        parser.error("mailbox must use printable ASCII")

    load_dotenv()
    context = ssl.create_default_context()
    mode = os.environ.get("IMAP_TLS_MODE", "starttls")
    host = os.environ["IMAP_HOST"]
    if mode == "starttls":
        connection = imaplib.IMAP4(host, int(os.environ.get("IMAP_PORT", "143")), timeout=10)
    elif mode == "implicit":
        connection = imaplib.IMAP4_SSL(
            host, int(os.environ.get("IMAP_PORT", "993")), ssl_context=context, timeout=10
        )
    else:
        parser.error("IMAP_TLS_MODE must be starttls or implicit")
    with connection as inbox:
        if mode == "starttls":
            inbox.starttls(context)
        inbox.login(os.environ["IMAP_USER"], os.environ["IMAP_PASSWORD"])
        mailbox = args.mailbox.replace("\\", "\\\\").replace('"', '\\"')
        checked(inbox.select(f'"{mailbox}"', readonly=True), "open mailbox")

        if args.uid is not None:
            uids = [str(args.uid).encode()]
        else:
            criteria = "ALL" if args.all else "UNSEEN"
            uids = checked(inbox.uid("search", None, criteria), "search mailbox")[0].split()

        if args.count:
            print(len(uids))
            return

        for uid in uids[-args.limit:]:
            header = headers(inbox, uid)
            subject = header.get("Subject", "(no subject)")
            if args.details or args.uid is not None:
                print(f"{uid.decode()}\t{header.get('From', '(no sender)')}\t"
                      f"{header.get('Date', '(no date)')}\t{subject}")
            else:
                print(subject)


if __name__ == "__main__":
    main()
