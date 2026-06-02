import os
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from dotenv import load_dotenv

load_dotenv()

# Mock property data (RESO standard)
MOCK_PROPERTIES = [
    {
        "ListingId": "1001",
        "UnparsedAddress": "123 Maple St, Los Angeles, CA",
        "ListPrice": 550000,
        "BedroomsTotal": 3,
        "PublicRemarks": "Beautiful family home with maple trees and a large backyard.",
        "ListBrokerageName": "Green Valley Realty"
    },
    {
        "ListingId": "1002",
        "UnparsedAddress": "456 Oak Ln, Los Angeles, CA",
        "ListPrice": 750000,
        "BedroomsTotal": 4,
        "PublicRemarks": "Luxurious modern condo in the heart of the city.",
        "ListBrokerageName": "Skyline Properties"
    }
]

def ingest_properties():
    qdrant = QdrantClient(host="localhost", port=6333)
    
    # Initialize embeddings
    embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
    
    # Drop and recreate collection so re-runs are idempotent
    if qdrant.collection_exists("properties"):
        qdrant.delete_collection("properties")
    qdrant.create_collection(
        collection_name="properties",
        vectors_config=VectorParams(size=768, distance=Distance.COSINE),
    )
    
    points = []
    for idx, p in enumerate(MOCK_PROPERTIES):
        # Create a rich text representation for embedding
        text = f"{p['UnparsedAddress']}. {p['PublicRemarks']} Bedrooms: {p['BedroomsTotal']}. Price: ${p['ListPrice']}"
        vector = embeddings.embed_query(text)
        
        points.append(PointStruct(
            id=idx,
            vector=vector,
            payload=p
        ))
    
    qdrant.upsert(
        collection_name="properties",
        points=points
    )
    print(f"Successfully ingested {len(points)} properties into Qdrant.")

if __name__ == "__main__":
    # Note: Requires GOOGLE_API_KEY and running Qdrant
    # ingest_properties()
    pass
