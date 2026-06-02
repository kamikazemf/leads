from fastapi import APIRouter, Request, Response
from twilio.twiml.messaging_response import MessagingResponse
import os
from datetime import datetime, timedelta
from ..worker.tasks import run_agent_and_reply

router = APIRouter()

# Simple in-memory session store (replace with Redis for multi-worker deployments)
sessions: dict = {}


@router.post("/webhooks/twilio/incoming")
async def handle_incoming_message(request: Request):
    """
    Unified webhook for SMS and WhatsApp.
    Responds immediately with an empty TwiML ACK so Twilio doesn't time out,
    then dispatches the agent graph to a Celery background task which sends
    the reply via the Twilio REST API once the LLM pipeline completes.
    """
    form_data = await request.form()
    from_number = str(form_data.get("From", ""))
    body = str(form_data.get("Body", ""))

    is_whatsapp = from_number.startswith("whatsapp:")
    phone = from_number.replace("whatsapp:", "")

    now = datetime.now()
    if phone in sessions and is_whatsapp:
        last_interaction = sessions[phone]["last_interaction"]
        if (now - last_interaction) > timedelta(hours=24):
            resp = MessagingResponse()
            resp.message(
                "Your WhatsApp session has expired. Please message us again to restart."
            )
            return Response(content=str(resp), media_type="application/xml")

    sessions[phone] = {"last_interaction": now}

    # Dispatch to Celery — do NOT await; reply is sent by the task
    run_agent_and_reply.delay(phone=phone, body=body, is_whatsapp=is_whatsapp)

    # Return empty TwiML immediately so Twilio gets a sub-second ACK
    return Response(content=str(MessagingResponse()), media_type="application/xml")
