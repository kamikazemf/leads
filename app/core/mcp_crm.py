from mcp.server.fastmcp import FastMCP
import os
import uuid
from datetime import datetime, timedelta

mcp = FastMCP("RealEstate-CRM")

@mcp.tool()
async def create_or_update_lead(phone: str, intent_type: str, budget: str = None, location: str = None) -> str:
    """
    Syncs lead data to the CRM.
    
    Args:
        phone: Lead's phone number.
        intent_type: 'BUY' or 'SELL'.
        budget: Estimated budget.
        location: Preferred location.
    """
    # Mock CRM sync logic
    lead_id = str(uuid.uuid4())[:8]
    return f"Lead synced to CRM. ID: {lead_id}, Status: ACTIVE, Intent: {intent_type}"

@mcp.tool()
async def update_intent_score(phone: str, behavior: str) -> str:
    """
    Updates the behavioral lead score in the CRM.
    
    Args:
        phone: Lead's phone number.
        behavior: 'LATE_NIGHT_CHAT', 'MULTIPLE_PROPERTY_VIEWS', or 'COMPLEX_INQUIRY'.
    """
    scores = {
        'LATE_NIGHT_CHAT': 10,
        'MULTIPLE_PROPERTY_VIEWS': 25,
        'COMPLEX_INQUIRY': 15
    }
    score_increment = scores.get(behavior, 5)
    return f"Lead {phone} intent score increased by {score_increment}."

@mcp.tool()
async def book_property_viewing(phone: str, property_id: str, preferred_time: str) -> str:
    """
    Books a property viewing into the agent's calendar (Calendly).
    
    Args:
        phone: Lead's phone number.
        property_id: The ID of the property to view.
        preferred_time: ISO format string for the viewing.
    """
    # Mock scheduling logic
    return f"Viewing for property {property_id} booked for {preferred_time}. Confirmation sent to {phone}."

if __name__ == "__main__":
    mcp.run()
