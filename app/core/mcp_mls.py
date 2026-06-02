from mcp.server.fastmcp import FastMCP
import os

mcp = FastMCP("RealEstate-MLS")

# Mock data following RESO standards
MOCK_PROPERTIES = [
    {
        "ListingId": "1001",
        "UnparsedAddress": "123 Maple St, Los Angeles, CA",
        "ListPrice": 550000,
        "BedroomsTotal": 3,
        "BathroomsTotalInteger": 2,
        "LivingArea": 1500,
        "PublicRemarks": "Beautiful family home with maple trees and a large backyard.",
        "ListBrokerageName": "Green Valley Realty"
    },
    {
        "ListingId": "1002",
        "UnparsedAddress": "456 Oak Ln, Los Angeles, CA",
        "ListPrice": 750000,
        "BedroomsTotal": 4,
        "BathroomsTotalInteger": 3,
        "LivingArea": 2200,
        "PublicRemarks": "Luxurious modern condo in the heart of the city.",
        "ListBrokerageName": "Skyline Properties"
    }
]

@mcp.tool()
async def search_mls(max_price: int = None, min_beds: int = None, location: str = None) -> str:
    """
    Searches the MLS for active listings.
    
    Args:
        max_price: Maximum listing price.
        min_beds: Minimum number of bedrooms.
        location: City or neighborhood keyword.
    """
    results = MOCK_PROPERTIES
    if max_price:
        results = [p for p in results if p["ListPrice"] <= max_price]
    if min_beds:
        results = [p for p in results if p["BedroomsTotal"] >= min_beds]
    
    if not results:
        return "No properties found matching your criteria."
    
    formatted_results = []
    for p in results:
        # Enforce MLS Attribution Rule
        attr = f"\n(Listing courtesy of {p['ListBrokerageName']})"
        desc = f"ID: {p['ListingId']} | {p['UnparsedAddress']} | ${p['ListPrice']:,} | {p['BedroomsTotal']} BR | {p['LivingArea']} sqft\nDescription: {p['PublicRemarks']}{attr}"
        formatted_results.append(desc)
    
    return "\n---\n".join(formatted_results)

if __name__ == "__main__":
    mcp.run()
