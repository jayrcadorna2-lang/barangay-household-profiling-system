"""Brevo transactional email adapter. An API acceptance is not delivery."""
import hashlib
import os
from html import escape
from urllib.parse import urlsplit

import requests
from email_validator import EmailNotValidError, validate_email

BASE_URL = "https://api.brevo.com/v3"
QUEUE_PREFIX = "brevo-"


def prepare_recipients(emails):
    result, seen = [], set()
    for email in emails:
        if not isinstance(email, str) or not email.strip():
            continue
        try:
            value = validate_email(email.strip(), check_deliverability=False).normalized
        except EmailNotValidError:
            continue
        key = value.casefold()
        if key not in seen:
            seen.add(key)
            result.append(value)
    return result


def test_recipients(config):
    values = os.getenv("BREVO_TEST_RECIPIENTS", "").strip()
    return prepare_recipients(values.split(",") if values else [config.get("EMAIL_TEST_RECIPIENT", "")])


def fingerprint(announcement):
    data = f"{announcement.title}\0{announcement.content}"
    return hashlib.sha256(data.encode("utf-8")).hexdigest()[:16]


def config_ready():
    return bool(os.getenv("BREVO_API_KEY", "").strip()
                and os.getenv("BREVO_SENDER_EMAIL", "").strip())


def headers():
    return {"accept": "application/json", "content-type": "application/json",
            "api-key": os.getenv("BREVO_API_KEY", "").strip()}


def announcement_category(announcement):
    return str(getattr(announcement, "category", None) or "General Announcement")


def logo_markup(env_name, filename, alt):
    """Gmail retrieves images from public HTTPS URLs, not local file paths."""
    url = os.getenv(env_name, "").strip()
    if not url:
        base = (os.getenv("EMAIL_PUBLIC_BASE_URL", "").strip()
                or os.getenv("RENDER_EXTERNAL_URL", "").strip())
        if base:
            url = f"{base.rstrip('/')}/static/images/{filename}"
    try:
        parsed = urlsplit(url)
        if parsed.scheme.lower() != "https" or not parsed.hostname or parsed.username or parsed.password:
            return ""
        if parsed.hostname.lower() in ("localhost", "127.0.0.1", "::1"):
            return ""
    except ValueError:
        return ""
    return (
        f'<img src="{escape(url, quote=True)}" alt="{escape(alt, quote=True)}" '
        'width="82" style="display:block;width:100%;max-width:82px;height:auto;'
        'border:0;outline:none;text-decoration:none;color:#ffffff;font-size:11px;" />'
    )


def build_announcement_html(announcement):
    """Email-safe layout with inline CSS and a responsive table wrapper."""
    title = escape(str(announcement.title))
    category = escape(announcement_category(announcement))
    content = escape(str(announcement.content)).replace("\r\n", "\n").replace("\r", "\n").replace("\n", "<br>")
    barangay_logo = logo_markup(
        "BREVO_BARANGAY_LOGO_URL", "logo.png", "Barangay Libsong East seal"
    )
    lingayen_logo = logo_markup(
        "BREVO_LINGAYEN_LOGO_URL", "lingayen_logo.png", "Municipality of Lingayen seal"
    )
    # Symmetric columns keep the government heading centered.
    left_logo = (f'<td class="seal-column" width="92" align="center" valign="middle" style="width:92px;padding-right:8px;">{barangay_logo}</td>'
                 if barangay_logo or lingayen_logo else "")
    right_logo = (f'<td class="seal-column" width="92" align="center" valign="middle" style="width:92px;padding-left:8px;">{lingayen_logo}</td>'
                  if barangay_logo or lingayen_logo else "")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{title}</title>
    <style>
        @media only screen and (max-width:480px) {{
            .seal-column {{ width:58px !important; padding:0 3px !important; }}
            .seal-column img {{ max-width:52px !important; }}
            .government-name {{ font-size:18px !important; line-height:23px !important; }}
        }}
    </style>
</head>
<body style="margin:0;padding:0;background-color:#f2f4f7;color:#152c40;font-family:Arial,Helvetica,sans-serif;">
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#f2f4f7" style="background-color:#f2f4f7;width:100%;">
        <tr>
            <td align="center" style="padding:20px 12px;">
                <table role="presentation" width="650" cellpadding="0" cellspacing="0" border="0" bgcolor="#ffffff" style="width:100%;max-width:650px;background-color:#ffffff;border:1px solid #e0e4e8;">
                    <tr>
                        <td align="center" bgcolor="#102d42" style="background-color:#102d42;color:#ffffff;padding:42px 22px;border-bottom:5px solid #d4b366;">
                            <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="width:100%;table-layout:fixed;">
                                <tr>
                                    {left_logo}
                                    <td align="center" valign="middle" style="color:#ffffff;">
                                        <p style="margin:0 0 16px;font-size:12px;line-height:18px;color:#ffffff;">REPUBLIC OF THE PHILIPPINES</p>
                                        <h1 class="government-name" style="margin:0 0 16px;font-size:23px;line-height:30px;font-weight:700;color:#ffffff;">BARANGAY LIBSONG EAST</h1>
                                        <p style="margin:0;font-size:13px;line-height:20px;color:#ffffff;">Municipality of Lingayen, Province of Pangasinan</p>
                                    </td>
                                    {right_logo}
                                </tr>
                            </table>
                        </td>
                    </tr>
                    <tr>
                        <td bgcolor="#ffffff" style="background-color:#ffffff;padding:40px 30px 42px;">
                            <p style="margin:0 0 16px;color:#806416;font-size:14px;line-height:20px;font-weight:700;">{category}</p>
                            <h2 style="margin:0 0 10px;color:#102d42;font-size:21px;line-height:28px;font-weight:700;overflow-wrap:anywhere;">{title}</h2>
                            <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0">
                                <tr><td height="3" bgcolor="#d4b366" style="height:3px;font-size:0;line-height:0;background-color:#d4b366;">&nbsp;</td></tr>
                            </table>
                            <p style="margin:10px 0 32px;color:#152c40;font-size:16px;line-height:25px;overflow-wrap:anywhere;word-break:break-word;">{content}</p>
                            <p style="margin:0 0 10px;font-size:14px;line-height:21px;color:#152c40;">Thank you for your cooperation.</p>
                            <p style="margin:0;font-size:14px;line-height:21px;font-weight:700;color:#152c40;">Barangay Libsong East</p>
                        </td>
                    </tr>
                    <tr>
                        <td align="center" bgcolor="#102d42" style="background-color:#102d42;color:#ffffff;padding:30px 20px;">
                            <p style="margin:0 0 10px;color:#ffffff;font-size:12px;line-height:18px;">Official Barangay Notification</p>
                            <p style="margin:0;color:#ffffff;font-size:12px;line-height:18px;">Barangay Household Profiling and Demographic Report System</p>
                        </td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>
</body>
</html>"""


def send_announcement_email(recipient, announcement, operation_key):
    if not config_ready():
        return {"success": False, "pause": True, "error": "Brevo API key or sender is missing."}
    payload = {
        "sender": {"name": os.getenv("BREVO_SENDER_NAME", "Barangay Libsong East"),
                   "email": os.getenv("BREVO_SENDER_EMAIL").strip()},
        "to": [{"email": recipient}],
        "subject": announcement.title.replace("\r", " ").replace("\n", " "),
        "textContent": (
            f"Barangay Libsong East\n{announcement_category(announcement)}\n\n"
            f"{announcement.title}\n\n{announcement.content}\n\n"
            "Thank you for your cooperation.\nBarangay Libsong East"
        ),
        "htmlContent": build_announcement_html(announcement),
        "tags": ["barangay-announcement"],
        "headers": {"X-Mailin-custom": f"operation:{operation_key}"},
    }
    try:
        response = requests.post(f"{BASE_URL}/smtp/email", headers=headers(),
                                 json=payload, timeout=(5, 20))
    except requests.RequestException:
        return {"success": False, "uncertain": True,
                "error": "Request timed out or connection failed; verify Brevo logs before resending."}
    if response.status_code == 201:
        try:
            message_id = response.json().get("messageId")
        except (ValueError, AttributeError):
            message_id = None
        if isinstance(message_id, str) and message_id.strip():
            return {"success": True, "message_id": message_id}
        return {"success": False, "uncertain": True,
                "error": "Invalid response after acceptance; check Brevo logs."}
    try:
        error_code = response.json().get("code", "")
    except (ValueError, AttributeError):
        error_code = ""
    if response.status_code in (401, 402, 403, 429) or error_code in (
        "not_enough_credits", "permission_denied", "unauthorized", "account_under_validation"
    ):
        return {"success": False, "pause": True,
                "error": f"Brevo HTTP {response.status_code}; check credentials, quota or rate limits."}
    if response.status_code >= 500 or 200 <= response.status_code < 300:
        return {"success": False, "uncertain": True,
                "error": f"Brevo HTTP {response.status_code}; outcome unconfirmed."}
    return {"success": False, "error": f"Brevo rejected the email (HTTP {response.status_code}). See provider logs."}


EVENT_STATUS = {
    "request": "Accepted", "sent": "Sent", "delivered": "Delivered",
    "opened": "Opened", "uniqueopened": "Opened", "clicks": "Clicked",
    "click": "Clicked", "deferred": "Delayed", "softbounce": "Delayed",
    "hardbounce": "Bounced", "blocked": "Suppressed", "spam": "Complained",
    "invalid": "Failed", "error": "Failed", "unsubscribed": "Suppressed",
}


def get_brevo_delivery_status(message_id):
    if not config_ready():
        return {"success": False, "error": "Brevo credentials are missing."}
    try:
        response = requests.get(
            f"{BASE_URL}/smtp/statistics/events", headers=headers(),
            params={"messageId": message_id, "days": 30, "limit": 100, "sort": "desc"},
            timeout=(5, 20),
        )
        if response.status_code != 200:
            return {"success": False, "error": f"Brevo status lookup returned HTTP {response.status_code}."}
        events = response.json().get("events", [])
        # Require the exact message ID; do not assign another recipient's status.
        matches = [event for event in events if isinstance(event, dict)
                   and str(event.get("messageId", "")).strip("<>") == str(message_id).strip("<>")]
        for event in matches:
            key = str(event.get("event", "")).lower().replace("_", "").replace(" ", "")
            status = EVENT_STATUS.get(key)
            if status:
                return {"success": True, "status": status}
    except (requests.RequestException, ValueError, AttributeError, TypeError):
        return {"success": False, "error": "Unable to read Brevo delivery events."}
    return {"success": False, "error": "No matching recent Brevo delivery event yet. Check again later or see Brevo logs."}
