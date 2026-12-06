from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
import httpx

app = FastAPI(title="TrueMoney Slip ID Checker")

# Set these environment variables after choosing a provider that supports
# lookup by reference/slip ID (not just receipt-image/QR verification).
PROVIDER_URL = os.getenv("PROVIDER_URL")
API_KEY = os.getenv("PROVIDER_API_KEY")


class SlipRequest(BaseModel):
    slip_id: str


@app.post("/verify")
async def verify_slip(data: SlipRequest):
    slip_id = data.slip_id.strip()
    if not slip_id:
        raise HTTPException(status_code=400, detail="Slip ID is required")

    if not PROVIDER_URL or not API_KEY:
        return {
            "success": False,
            "status": "provider_not_configured",
            "slip_id": slip_id,
            "message": (
                "No verification provider is configured. This endpoint cannot "
                "verify a TrueMoney transaction by itself."
            ),
        }

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {"slip_id": slip_id}

    async with httpx.AsyncClient(timeout=20) as client:
        try:
            response = await client.post(
                PROVIDER_URL, json=payload, headers=headers
            )
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise HTTPException(
                status_code=502,
                detail=f"Verification provider returned HTTP {exc.response.status_code}",
            ) from exc
        except httpx.RequestError as exc:
            raise HTTPException(
                status_code=502,
                detail="Could not reach verification provider",
            ) from exc

    try:
        return response.json()
    except ValueError as exc:
        raise HTTPException(
            status_code=502,
            detail="Verification provider returned a non-JSON response",
        ) from exc


@app.get("/health")
async def health():
    return {"status": "running"}
