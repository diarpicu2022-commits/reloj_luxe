"""
Punto de entrada principal del backend del Reloj Analógico con LCDN.

Tecnología: FastAPI (Python)
Estructura de datos: Lista Circular Doblemente Enlazada (LCDN)
Despliegue: Railway

Ejecutar en desarrollo:
    uvicorn main:app --reload --port 8000
"""

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.clock_router import router as clock_router
from api.alarm_router import router as alarm_router

# ─────────────────────────────────────────────
# Configuración de la aplicación
# ─────────────────────────────────────────────

app = FastAPI(
    title="Reloj Analógico LCDN",
    description=(
        "API REST para el Reloj Analógico con Lista Circular Doblemente Enlazada. "
        "Taller de Estructuras de Datos — Universidad Cooperativa de Colombia."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ─────────────────────────────────────────────
# Middleware CORS
# Permite que el frontend en Vercel consulte este backend
# Los orígenes permitidos se configuran via variable de entorno
# ─────────────────────────────────────────────

# Leer orígenes permitidos desde variable de entorno (no hardcodear URLs)
allowed_origins_env = os.getenv("ALLOWED_ORIGINS", "*")
allowed_origins = [o.strip() for o in allowed_origins_env.split(",")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────────
# Registrar routers
# ─────────────────────────────────────────────

app.include_router(clock_router)
app.include_router(alarm_router)


# ─────────────────────────────────────────────
# Endpoints raíz
# ─────────────────────────────────────────────

@app.get("/", tags=["root"])
def root() -> dict:
    """Endpoint de bienvenida e información de la API"""
    return {
        "name": "Reloj Analógico LCDN",
        "version": "1.0.0",
        "description": "API para el reloj analógico con Lista Circular Doblemente Enlazada",
        "docs": "/docs",
        "endpoints": {
            "tiempo_actual": "/api/clock/time",
            "estructura_lcdn": "/api/clock/structure",
            "relojes_mundo": "/api/clock/world",
            "zonas_horarias": "/api/clock/timezones",
            "alarmas": "/api/alarms",
            "verificar_alarmas": "/api/alarms/check",
        },
    }


@app.get("/health", tags=["root"])
def health_check() -> dict:
    """Health check para Railway"""
    return {"status": "ok", "message": "El servicio está funcionando correctamente"}
