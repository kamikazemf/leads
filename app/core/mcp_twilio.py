from mcp.server.fastmcp import FastMCP
from twilio.rest import Client
import os
import re

# Initialize FastMCP server
mcp = FastMCP("RealEstate-Twilio")

TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")

client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

@mcp.tool()
async def send_whatsapp_message(to_phone: str, body: str) -> str:
    """
    Sends a WhatsApp message to a lead.
    
    Args:
        to_phone: The recipient's phone number in E.164 format.
        body: The message content.
    """
    if not re.match(r'^\+[1-9]\d{1,14}$', to_phone):
        return "Error: Phone number must be in E.164 format (+1234567890)"
    
    try:
        message = client.messages.create(
            from_=f"whatsapp:{TWILIO_PHONE_NUMBER}",
            body=body,
            to=f"whatsapp:{to_phone}"
        )
        return f"WhatsApp message sent successfully. SID: {message.sid}"
    except Exception as e:
        return f"Failed to send WhatsApp message: {str(e)}"

@mcp.tool()
async def send_sms_message(to_phone: str, body: str) -> str:
    """
    Sends an SMS message to a lead.
    
    Args:
        to_phone: The recipient's phone number in E.164 format.
        body: The message content.
    """
    if not re.match(r'^\+[1-9]\d{1,14}$', to_phone):
        return "Error: Phone number must be in E.164 format (+1234567890)"
    
    try:
        message = client.messages.create(
            from_=TWILIO_PHONE_NUMBER,
            body=body,
            to=to_phone
        )
        return f"SMS sent successfully. SID: {message.sid}"
    except Exception as e:
        return f"Failed to send SMS: {str(e)}"

if __name__ == "__main__":
    mcp.run()
