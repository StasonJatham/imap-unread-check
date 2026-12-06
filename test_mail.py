import ssl
import unittest
from email.message import EmailMessage
from unittest.mock import Mock, call, patch

from inbox import headers
from send import submit


class MailTest(unittest.TestCase):
    def test_fetch_uses_uid_and_peek(self):
        imap = Mock()
        imap.uid.return_value = ("OK", [(b"metadata", b"Subject: Weekly notes\r\n\r\n")])
        self.assertEqual(headers(imap, b"42")["Subject"], "Weekly notes")
        imap.uid.assert_called_once_with("fetch", b"42", "(BODY.PEEK[HEADER.FIELDS (SUBJECT FROM DATE)])")

    @patch("send.smtplib.SMTP")
    def test_smtp_upgrades_before_login_and_send(self, smtp):
        client = smtp.return_value.__enter__.return_value
        message = EmailMessage()
        submit("smtp.example.com", 587, "starttls", "user", "password", message)

        tls, login, send = client.method_calls
        self.assertEqual(tls[0], "starttls")
        self.assertEqual(tls.kwargs["context"].verify_mode, ssl.CERT_REQUIRED)
        self.assertTrue(tls.kwargs["context"].check_hostname)
        self.assertEqual(login, call.login("user", "password"))
        self.assertEqual(send, call.send_message(message))

    @patch("send.smtplib.SMTP_SSL")
    def test_probe_does_not_send(self, smtp):
        client = smtp.return_value.__enter__.return_value
        client.noop.return_value = (250, b"OK")
        submit("smtp.example.com", 465, "implicit", None, None, None)
        self.assertEqual(client.method_calls, [call.noop()])


if __name__ == "__main__":
    unittest.main()
