# Mailbox and SMTP experiments

I’m playing around with IMAP for a cron-friendly inbox digest and SMTP for sending a test message. The inbox script opens the mailbox read-only and uses IMAP UIDs to look up messages.

## Set up

Run `python -m pip install -r requirements.txt`. The IMAP settings are read from `.env`. STARTTLS on port 143 is the default. For implicit TLS, set `IMAP_TLS_MODE=implicit` and `IMAP_PORT=993`.

## Check a mailbox

```sh
python inbox.py
python inbox.py --count
python inbox.py --mailbox INBOX --all --limit 10 --details
python inbox.py --uid 42
```

The first command prints up to five unread subjects. Use `--details` to see the UID, sender, and date, then pass a UID from that mailbox to `--uid`.

## Try SMTP

Set `SMTP_HOST`, `SMTP_PORT`, and `SMTP_FROM` for the server and sender you want to test. Port 587 with STARTTLS is the default. For implicit TLS, set `SMTP_TLS_MODE=implicit` and use port 465. Set `SMTP_USER` and `SMTP_PASSWORD` in your shell if the SMTP server requires authentication.

```sh
python send.py --probe
python send.py --to your-address@example.com --subject 'SMTP smoke test'
```

The probe checks TLS and authentication and issues SMTP NOOP. The send command submits one message to the configured server.

Run `python -m unittest` for the offline protocol checks.
