
from unittest.mock import MagicMock, patch

import pytest

from app.services.email_service import send_email


@patch("app.services.email_service.smtplib.SMTP")
def test_send_email_success(mock_smtp):
    smtp_instance = MagicMock()
    mock_smtp.return_value.__enter__.return_value = smtp_instance

    send_email(
        recipient="candidate@example.com",
        subject="Interview Invitation",
        body="Your interview has been scheduled.",
    )

    mock_smtp.assert_called_once()
    smtp_instance.send_message.assert_called_once()

    sent_message = smtp_instance.send_message.call_args[0][0]

    assert sent_message["To"] == "candidate@example.com"
    assert sent_message["Subject"] == "Interview Invitation"
    assert "Your interview has been scheduled." in sent_message.get_content()


@patch("app.services.email_service.smtplib.SMTP")
def test_send_email_smtp_failure(mock_smtp):
    mock_smtp.side_effect = OSError("SMTP server unavailable")

    with pytest.raises(RuntimeError, match="Unable to send email"):
        send_email(
            recipient="candidate@example.com",
            subject="Interview Invitation",
            body="Your interview has been scheduled.",
        )
