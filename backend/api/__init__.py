"""Routers de la API REST del reloj analógico con LCDN"""

from api.clock_router import router as clock_router
from api.alarm_router import router as alarm_router

__all__ = ["clock_router", "alarm_router"]
