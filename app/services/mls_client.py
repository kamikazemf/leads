import httpx
import os
import logging

logger = logging.getLogger(__name__)

RESO_API_URL = os.getenv("RESO_API_URL")
RESO_ACCESS_TOKEN = os.getenv("RESO_ACCESS_TOKEN")

async def search_active_listings(max_price: int = None, min_beds: int = None, location: str = None):
    """
    Real RESO Web API Search implementation.
    Standard: OData queries.
    """
    if not RESO_API_URL or not RESO_ACCESS_TOKEN:
        logger.warning("MLS API credentials missing. Falling back to local Vector DB only.")
        return []

    # Example RESO OData query: $filter=ListPrice le 500000 and BedroomsTotal ge 3 and StandardStatus eq 'Active'
    filters = ["StandardStatus eq 'Active'"]
    if max_price:
        filters.append(f"ListPrice le {max_price}")
    if min_beds:
        filters.append(f"BedroomsTotal ge {min_beds}")
    if location:
        filters.append(f"contains(City, '{location}')")

    query = " and ".join(filters)
    url = f"{RESO_API_URL}/Property?$filter={query}&$top=10"
    
    headers = {"Authorization": f"Bearer {RESO_ACCESS_TOKEN}"}
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, headers=headers)
            if response.status_code == 200:
                return response.json().get("value", [])
            else:
                logger.error(f"MLS API Error: {response.text}")
                return []
        except Exception as e:
            logger.error(f"MLS Request Failed: {str(e)}")
            return []
