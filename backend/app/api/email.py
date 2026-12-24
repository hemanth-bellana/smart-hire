
from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_current_hr_user
from app.models.user import User
from app.schemas.email import EmailRequest
from app.services.email_service import send_email


router = APIRouter(
    prefix="/emails",
    tags=["Email"],
)


@router.post("/send")
def send_candidate_email(
    email_data: EmailRequest,
    current_user: User = Depends(get_current_hr_user),
):
    try:
        send_email(
            recipient=str(email_data.recipient),
            subject=email_data.subject,
            body=email_data.body,
        )

    except RuntimeError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Email delivery failed. Please try again later.",
        )

    return {
        "message": "Email sent successfully",
        "recipient": str(email_data.recipient),
    }
