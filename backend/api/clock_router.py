"""
Router de la API del reloj.
Endpoints para obtener hora actual, estructura LCDN y relojes del mundo.
"""

from fastapi import APIRouter, Query
from services.time_service import TimeService
from services.timezone_service import TimezoneService

# Instancias únicas de los servicios (patrón Singleton implícito)
_time_service = TimeService()
_timezone_service = TimezoneService()

router = APIRouter(prefix="/api/clock", tags=["clock"])


@router.get("/time")
def get_current_time(
    timezone: str = Query(default="America/Bogota", description="Zona horaria IANA")
) -> dict:
    """
    Obtener la hora actual con ángulos para renderizar el reloj analógico.
    Sincroniza las tres LCDN con el tiempo real del sistema.
    """
    return _time_service.get_time_data(timezone=timezone)


@router.get("/structure")
def get_cdll_structure(
    timezone: str = Query(default="America/Bogota", description="Zona horaria IANA")
) -> dict:
    """
    Obtener la estructura completa de las tres LCDN para visualización educativa.
    Muestra cada nodo con sus punteros prev/next y el nodo activo marcado.
    """
    return _time_service.get_structure_data(timezone=timezone)


@router.get("/world")
def get_world_clocks() -> list:
    """
    Obtener hora actual en las ciudades del mundo configuradas.
    Cada ciudad incluye ángulos para renderizar mini-relojes analógicos.
    """
    return _timezone_service.get_world_clocks()


@router.get("/timezones")
def list_timezones() -> list:
    """Listar todas las zonas horarias disponibles para el selector del frontend"""
    return _timezone_service.list_timezones()


@router.get("/timezones/popular")
def list_popular_timezones() -> list:
    """Obtener zonas horarias populares con nombres de ciudad y banderas"""
    return _timezone_service.get_popular_timezones()
