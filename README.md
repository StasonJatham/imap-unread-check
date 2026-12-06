# Unread mail check

I’m playing around with a small inbox checker I can run from cron. It prints up to five unread subjects and leaves the messages unread.

Install with `python -m pip install -r requirements.txt`, check the connection settings in `.env` against your IMAP server, which needs to support STARTTLS. Run `python inbox.py`.
