
import requests

from html import escape
from flask import current_app
from email_validator import validate_email, EmailNotValidError


RESEND_API_URL = "https://api.resend.com/emails"


# ==========================================
# EMAIL VALIDATION
# ==========================================

def normalize_email(email):

    if not email:
        return None

    try:

        return validate_email(
            email.strip(),
            check_deliverability=False
        ).normalized

    except EmailNotValidError:

        return None


# ==========================================
# REMOVE DUPLICATE EMAILS
# ==========================================

def prepare_recipients(emails):

    recipients = {}

    for email in emails:

        valid_email = normalize_email(email)

        if valid_email:

            recipients.setdefault(
                valid_email.casefold(),
                valid_email
            )

    return list(recipients.values())


# ==========================================
# EMAIL HTML TEMPLATE
# ==========================================

def build_announcement_email(announcement):

    title = escape(announcement.title)

    category = escape(announcement.category)

    content = escape(
        announcement.content
    ).replace("\n", "<br>")

    return f"""
    <!DOCTYPE html>
    <html lang="en">
    <body style="
        margin:0;
        padding:20px;
        background:#f3f5f8;
        font-family:Arial,sans-serif;
        color:#263445;
    ">

        <div style="
            max-width:650px;
            margin:auto;
            background:#ffffff;
            border:1px solid #dce5ed;
        ">

            <div style="
                background:#102d46;
                color:white;
                padding:30px;
                text-align:center;
                border-bottom:5px solid #d6b66a;
            ">

                <p style="font-size:12px;">
                    REPUBLIC OF THE PHILIPPINES
                </p>

                <h1 style="font-size:25px;">
                    BARANGAY LIBSONG EAST
                </h1>

                <p>
                    Municipality of Lingayen,
                    Province of Pangasinan
                </p>

            </div>

            <div style="padding:30px;">

                <p style="
                    color:#806525;
                    font-size:13px;
                    font-weight:bold;
                ">
                    {category}
                </p>

                <h2 style="color:#102d46;">
                    {title}
                </h2>

                <hr style="
                    border:0;
                    border-top:3px solid #d6b66a;
                ">

                <div style="
                    font-size:16px;
                    line-height:1.8;
                    overflow-wrap:anywhere;
                ">
                    {content}
                </div>

                <p style="margin-top:30px;">
                    Thank you for your cooperation.
                </p>

                <p>
                    <strong>
                        Barangay Libsong East
                    </strong>
                </p>

            </div>

            <div style="
                background:#102d46;
                color:#dce5ed;
                padding:25px;
                text-align:center;
                font-size:12px;
            ">

                <p>
                    Official Barangay Notification
                </p>

                <p>
                    Barangay Household Profiling and
                    Demographic Report System
                </p>

                <p>
                    This is a system-generated email.
                </p>

            </div>

        </div>

    </body>
    </html>
    """


# ==========================================
# SEND EMAIL USING RESEND API
# ==========================================

def send_announcement_email(
    recipient,
    announcement,
    idempotency_key
):

    api_key = current_app.config.get(
        "RESEND_API_KEY"
    )

    sender = current_app.config.get(
        "RESEND_FROM_EMAIL"
    )

    if not api_key or not sender:

        return {
            "success": False,
            "error": "Email API is not configured."
        }

    recipient = normalize_email(recipient)

    if not recipient:

        return {
            "success": False,
            "error": "Invalid recipient email."
        }

    # Prevent accidental sending during testing.

    if current_app.config.get(
        "EMAIL_TEST_MODE", True
    ):

        test_recipient = normalize_email(
            current_app.config.get(
                "EMAIL_TEST_RECIPIENT", ""
            )
        )

        if not test_recipient or (
            recipient.casefold()
            != test_recipient.casefold()
        ):

            return {
                "success": False,
                "error": "Recipient blocked by test mode."
            }

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Idempotency-Key": idempotency_key
    }

    payload = {
        "from": sender,
        "to": [recipient],
        "subject": announcement.title,
        "html": build_announcement_email(
            announcement
        ),
        "text": announcement.content
    }

    try:

        response = requests.post(
            RESEND_API_URL,
            headers=headers,
            json=payload,
            timeout=15
        )

        if response.ok:

            data = response.json()

            return {
                "success": True,
                "message_id": data.get("id")
            }

        return {
            "success": False,
            "error": f"API rejected request: HTTP {response.status_code}"
        }

    except requests.RequestException:

        return {
            "success": False,
            "error": "Email API connection failed or timed out."
        }

    except ValueError:

        return {
            "success": False,
            "error": "Invalid response from Email API."
        }

        # ==========================================
# GET EMAIL DELIVERY STATUS
# ==========================================

def get_email_delivery_status(message_id):

    api_key = current_app.config.get(
        "RESEND_API_KEY"
    )

    if not api_key:

        return {
            "success": False,
            "error": "Email API is not configured."
        }

    if not message_id:

        return {
            "success": False,
            "error": "No provider message ID available."
        }

    headers = {
        "Authorization": f"Bearer {api_key}"
    }

    try:

        response = requests.get(
            f"{RESEND_API_URL}/{message_id}",
            headers=headers,
            timeout=15
        )

        if not response.ok:

            return {
                "success": False,
                "error": (
                    f"API request failed: "
                    f"HTTP {response.status_code}"
                )
            }

        data = response.json()

        last_event = data.get(
            "last_event", ""
        )

        status_mapping = {
            "queued": "Pending",
            "scheduled": "Pending",
            "sent": "Sent",
            "delivered": "Delivered",
            "delivery_delayed": "Delayed",
            "bounced": "Bounced",
            "complained": "Complained",
            "opened": "Opened",
            "clicked": "Clicked",
            "failed": "Failed",
            "canceled": "Canceled",
            "suppressed": "Suppressed"
        }

        status = status_mapping.get(
            last_event
        )

        if not status:

            return {
                "success": False,
                "error": "Unknown delivery status."
            }

        return {
            "success": True,
            "status": status
        }

    except requests.RequestException:

        return {
            "success": False,
            "error": "Unable to connect to Resend API."
        }

    except ValueError:

        return {
            "success": False,
            "error": "Invalid API response."
        }
