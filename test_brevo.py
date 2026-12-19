import os
import requests

from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("BREVO_API_KEY")

SENDER_NAME = os.getenv(
    "BREVO_SENDER_NAME",
    "Barangay Libsong East"
)

SENDER_EMAIL = os.getenv("BREVO_SENDER_EMAIL")

RECIPIENTS = list(dict.fromkeys(
    email.strip()
    for email in os.getenv(
        "BREVO_TEST_RECIPIENTS", ""
    ).split(",")
    if email.strip()
))

URL = "https://api.brevo.com/v3/smtp/email"

headers = {
    "accept": "application/json",
    "api-key": API_KEY,
    "content-type": "application/json"
}

if not API_KEY or not SENDER_EMAIL or not RECIPIENTS:
    raise SystemExit(
        "Incomplete Brevo configuration in .env"
    )

for recipient in RECIPIENTS:

    data = {
        "sender": {
            "name": SENDER_NAME,
            "email": SENDER_EMAIL
        },

        "to": [
            {
                "email": recipient
            }
        ],

        "subject": "Barangay Libsong East - Test Announcement",

        "htmlContent": """
            <h2>Barangay Libsong East</h2>

            <h3>Test Announcement</h3>

            <p>
                This is a test announcement from the
                Barangay Household Profiling and
                Demographic Report System.
            </p>

            <p>
                Thank you!
            </p>
        """
    }

    try:

        response = requests.post(
            URL,
            headers=headers,
            json=data,
            timeout=30
        )

        if response.status_code == 201:

            print(f"ACCEPTED: {recipient}")
            print(response.json())

        else:

            print(f"FAILED: {recipient}")
            print(response.status_code)
            print(response.text)

    except requests.RequestException as error:

        print(f"UNCONFIRMED: {recipient}")
        print(str(error))