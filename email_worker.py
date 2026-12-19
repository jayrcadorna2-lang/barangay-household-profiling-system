"""Run in a second terminal: python email_worker.py"""
from datetime import datetime
from time import sleep

from app import create_app, db
from app.models import Announcement, EmailDeliveryLog
from app.services.brevo_service import (
    QUEUE_PREFIX, config_ready, fingerprint, send_announcement_email, test_recipients,
)

app = create_app()


def process_one():
    """Return idle, processed or pause. Never auto-retry uncertain requests."""
    with app.app_context():
        if not config_ready():
            print("Brevo credentials missing; queue is unchanged.", flush=True)
            return "pause"
        test_mode = app.config.get("EMAIL_TEST_MODE", True)
        query = EmailDeliveryLog.query.filter(
            EmailDeliveryLog.status == "Pending",
            EmailDeliveryLog.operation_key.startswith(QUEUE_PREFIX)
        )
        if test_mode:
            query = query.filter(EmailDeliveryLog.is_test.is_(True))
        log = query.order_by(EmailDeliveryLog.id.asc()).first()
        if log is None:
            return "idle"
        log_id = log.id
        # A durable claim prevents a second worker or process restart from
        # sending the same queued item. A crash leaves it Unconfirmed.
        count = EmailDeliveryLog.query.filter_by(id=log_id, status="Pending").update(
            {"status": "Unconfirmed", "error_message": "Dispatch in progress; verify provider logs before resending.",
             "updated_at": datetime.utcnow()}, synchronize_session=False
        )
        db.session.commit()
        if count != 1:
            return "processed"
        log = db.session.get(EmailDeliveryLog, log_id)
        announcement = db.session.get(Announcement, log.announcement_id)
        if not announcement or not announcement.is_published or fingerprint(announcement) != log.operation_key.rsplit("-", 1)[-1]:
            log.status = "Canceled"
            log.error_message = "Announcement was unpublished, deleted or edited after queueing."
            result = {}
        elif log.is_test and log.recipient_email.casefold() not in {x.casefold() for x in test_recipients(app.config)}:
            log.status = "Canceled"
            log.error_message = "Recipient is no longer on the test allowlist."
            result = {}
        else:
            result = send_announcement_email(log.recipient_email, announcement, log.operation_key)
            if result["success"]:
                log.status = "Accepted"
                log.provider_message_id = result["message_id"]
                log.error_message = None
            elif result.get("pause"):
                # These are confirmed rejections; keep the email queued.
                log.status = "Pending"
                log.error_message = result["error"]
            elif result.get("uncertain"):
                log.status = "Unconfirmed"
                log.error_message = result["error"]
            else:
                log.status = "Failed"
                log.error_message = result["error"]
        log.updated_at = datetime.utcnow()
        db.session.commit()
        print(f"Email log #{log_id}: {log.status}", flush=True)
        if result.get("pause") or result.get("uncertain"):
            print("Worker paused. Review Brevo logs/configuration before starting again.", flush=True)
            return "pause"
        return "processed"


if __name__ == "__main__":
    print("Brevo email worker running. Press Ctrl+C to stop.", flush=True)
    try:
        while True:
            outcome = process_one()
            if outcome == "pause":
                break
            sleep(3 if outcome == "idle" else 1)
    except KeyboardInterrupt:
        print("\nWorker stopped. Pending emails remain queued.", flush=True)
