import httpx
import os
import logging

logger = logging.getLogger(__name__)

HUBSPOT_ACCESS_TOKEN = os.getenv("HUBSPOT_ACCESS_TOKEN")

async def sync_lead_to_hubspot(phone: str, intent_type: str, budget: str = None, location: str = None):
    """
    Pushes lead information to HubSpot CRM.
    """
    if not HUBSPOT_ACCESS_TOKEN:
        logger.warning("HUBSPOT_ACCESS_TOKEN not set. Skipping real CRM sync.")
        return {"status": "skipped", "reason": "No API Key"}

    url = "https://api.hubapi.com/crm/v3/objects/contacts"
    headers = {
        "Authorization": f"Bearer {HUBSPOT_ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }
    
    # Map our lead fields to HubSpot standard properties
    data = {
        "properties": {
            "phone": phone,
            "lifecyclestage": "lead",
            "lead_intent": intent_type, # Custom property
            "lead_budget": budget,       # Custom property
            "lead_location": location    # Custom property
        }
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, headers=headers, json=data)
            if response.status_code in [201, 200]:
                return {"status": "success", "id": response.json()["id"]}
            elif response.status_code == 409: # Conflict / Already exists
                return {"status": "existing", "msg": "Lead already in HubSpot"}
            else:
                logger.error(f"HubSpot Error: {response.text}")
                return {"status": "error", "code": response.status_code}
        except Exception as e:
            logger.error(f"Failed to sync to HubSpot: {str(e)}")
            return {"status": "failed", "error": str(e)}
