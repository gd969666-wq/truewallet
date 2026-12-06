
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
import httpx

app = FastAPI(
    title="TrueMoney Slip ID Checker",
    description="TrueMoney transaction verification API",
    docs_url="/docs",
    redoc_url="/redoc"
)

PROVIDER_URL = os.getenv("PROVIDER_URL")
API_KEY = os.getenv("PROVIDER_API_KEY")


class SlipRequest(BaseModel):
    slip_id: str


@app.get("/")
async def home():
    return {
        "name": "TrueMoney Slip ID Checker",
        "status": "online",
        "documentation": "/docs",
        "health": "/health"
    }


@app.get("/health")
async def health():
    return {"status": "running"}


@app.post("/verify")
async def verify_slip(data: SlipRequest):

    slip_id = data.slip_id.strip()

    if not slip_id:
        raise HTTPException(400, "Slip ID is required")

    if not PROVIDER_URL or not API_KEY:
        return {
            "success": False,
            "status": "provider_not_configured",
            "slip_id": slip_id,
            "message": "Verification provider not configured."
        }

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {"slip_id": slip_id}

    async with httpx.AsyncClient(timeout=20) as client:
        try:
            response = await client.post(
                PROVIDER_URL,
                json=payload,
                headers=headers
            )
            response.raise_for_status()

        except httpx.HTTPStatusError as exc:
            raise HTTPException(
                502, "Verification provider error"
            ) from exc

        except httpx.RequestError as exc:
            raise HTTPException(
                502, "Cannot connect to verification provider"
            ) from exc

    return response.json()
