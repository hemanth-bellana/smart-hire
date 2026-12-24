
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.deps import get_current_hr_user
from app.api.routes.email import router


@pytest.fixture
def setup_email_route():
    app = FastAPI()
    app.include_router(router)

    hr_user = SimpleNamespace(
        id=1,
        email="hr@example.com",
        role="HR",
    )

    app.dependency_overrides[get_current_hr_user] = (
        lambda: hr_user
    )

    return {
        "client": TestClient(app),
        "hr_user": hr_user,
    }


def test_hr_can_send_email(setup_email_route):
    client = setup_email_route["client"]

    with patch(
        "app.api.routes.email.send_email"
    ) as mock_send_email:
        response = client.post(
            "/emails/send",
            json={
                "recipient": "candidate@example.com",
                "subject": "Interview Invitation",
                "body": "Your interview has been scheduled.",
            },
        )

    assert response.status_code == 200
    assert response.json()["message"] == "Email sent successfully"

    mock_send_email.assert_called_once_with(
        recipient="candidate@example.com",
        subject="Interview Invitation",
        body="Your interview has been scheduled.",
    )


def test_email_api_rejects_candidate():
    app = FastAPI()
    app.include_router(router)

    candidate_user = SimpleNamespace(
        id=2,
        email="candidate@example.com",
        role="CANDIDATE",
    )

    from app.api.deps import get_current_user

    app.dependency_overrides[get_current_user] = (
    lambda: candidate_user
)

    from app.api.deps import get_current_user

    app.dependency_overrides[get_current_user] = (
        lambda: candidate_user
    )

    client = TestClient(app)

    response = client.post(
        "/emails/send",
        json={
            "recipient": "another@example.com",
            "subject": "Interview",
            "body": "Test email",
        },
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "HR access required"


def test_email_api_requires_authentication():
    app = FastAPI()
    app.include_router(router)

    client = TestClient(app)

    response = client.post(
        "/emails/send",
        json={
            "recipient": "candidate@example.com",
            "subject": "Interview",
            "body": "Test email",
        },
    )

    assert response.status_code == 401


def test_email_api_returns_502_when_smtp_fails(
    setup_email_route,
):
    client = setup_email_route["client"]

    with patch(
        "app.api.routes.email.send_email",
        side_effect=RuntimeError("SMTP unavailable"),
    ):
        response = client.post(
            "/emails/send",
            json={
                "recipient": "candidate@example.com",
                "subject": "Interview",
                "body": "Test email",
            },
        )

    assert response.status_code == 502
    assert response.json()["detail"] == (
        "Email delivery failed. Please try again later."
    )
