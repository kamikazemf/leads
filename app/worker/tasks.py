import logging
import os

from celery import Celery
from twilio.rest import Client

logger = logging.getLogger(__name__)

redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
celery_app = Celery("tasks", broker=redis_url)

TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")

twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)


@celery_app.task(bind=True, max_retries=2, default_retry_delay=5)
def run_agent_and_reply(self, phone: str, body: str, is_whatsapp: bool = True):
    """
    Run the LangGraph agent pipeline and send the result back to the lead via Twilio.
    Decoupled from the webhook so Twilio gets an immediate ACK.
    """
    # Import here to avoid circular imports and heavy startup cost in the worker
    from langchain_core.messages import HumanMessage
    from app.services.agent_engine import app as agent_app

    try:
        result = agent_app.invoke({
            "messages": [HumanMessage(content=body)],
            "lead_info": {},
            "next_agent": "",
            "compliance_passed": True,
        })
        ai_response = result["messages"][-1].content
    except Exception as exc:
        logger.exception("Agent pipeline failed for %s", phone)
        raise self.retry(exc=exc)

    prefix = "whatsapp:" if is_whatsapp else ""
    try:
        twilio_client.messages.create(
            from_=f"{prefix}{TWILIO_PHONE_NUMBER}",
            body=ai_response,
            to=f"{prefix}{phone}",
        )
    except Exception as exc:
        logger.exception("Twilio send failed for %s", phone)
        raise self.retry(exc=exc)

    return f"Reply sent to {phone}"


@celery_app.task(bind=True, max_retries=2, default_retry_delay=30)
def send_follow_up(self, phone: str, body: str, is_whatsapp: bool = True):
    """Send a scheduled follow-up message to a lead."""
    prefix = "whatsapp:" if is_whatsapp else ""
    try:
        twilio_client.messages.create(
            from_=f"{prefix}{TWILIO_PHONE_NUMBER}",
            body=body,
            to=f"{prefix}{phone}",
        )
        return f"Follow-up sent to {phone}"
    except Exception as exc:
        logger.exception("Follow-up failed for %s", phone)
        raise self.retry(exc=exc)
