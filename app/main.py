from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from .api.webhooks import router as webhook_router

app = FastAPI(title="Real Estate Lead Gen AI")

app.include_router(webhook_router, prefix="/api/v1")

@app.get("/health")
async def health_check():
    return {"status": "active", "version": "0.1.0"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
