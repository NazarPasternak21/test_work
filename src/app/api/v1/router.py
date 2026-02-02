from fastapi import APIRouter

from app.api.v1.addresses import router as addresses_router
from app.api.v1.shipengine_addresses import router as shipengine_router

api_router = APIRouter()
api_router.include_router(addresses_router, prefix="/addresses", tags=["addresses"])
api_router.include_router(shipengine_router, prefix="/shipengine", tags=["shipengine"])
