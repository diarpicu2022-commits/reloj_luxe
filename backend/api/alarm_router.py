"""
Router de la API de alarmas.
CRUD completo para gestión de alarmas del reloj.
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional

from services.alarm_service import AlarmService

# Instancia única del servicio de alarmas
_alarm_service = AlarmService()

router = APIRouter(prefix="/api/alarms", tags=["alarms"])


class AlarmCreateRequest(BaseModel):
    """Esquema para crear una nueva alarma"""
    hour: int = Field(..., ge=0, le=23, description="Hora (0-23)")
    minute: int = Field(..., ge=0, le=59, description="Minuto (0-59)")
    label: str = Field(default="Mi Alarma", max_length=100, description="Nombre de la alarma")
    timezone: str = Field(default="America/Bogota", description="Zona horaria IANA")
    repeat_days: Optional[list[str]] = Field(
        default=None,
        description="Días de repetición: ['Mon','Tue','Wed','Thu','Fri','Sat','Sun']"
    )
    youtube_url: Optional[str] = Field(
        default=None,
        description="URL de YouTube para reproducir al disparar la alarma"
    )


@router.get("")
def list_alarms() -> list:
    """Obtener todas las alarmas guardadas"""
    return _alarm_service.list_alarms()


@router.post("", status_code=201)
def create_alarm(request: AlarmCreateRequest) -> dict:
    """
    Crear una nueva alarma.
    Valida la hora y minuto antes de guardar.
    """
    try:
        alarm = _alarm_service.create_alarm(
            hour=request.hour,
            minute=request.minute,
            label=request.label,
            timezone=request.timezone,
            repeat_days=request.repeat_days,
        )
        # Actualizar youtube_url si se proporcionó
        if request.youtube_url:
            alarm["youtube_url"] = request.youtube_url
        return alarm
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.patch("/{alarm_id}/toggle")
def toggle_alarm(alarm_id: int) -> dict:
    """Activar o desactivar una alarma específica"""
    alarm = _alarm_service.toggle_alarm(alarm_id)
    if not alarm:
        raise HTTPException(status_code=404, detail=f"Alarma {alarm_id} no encontrada")
    return alarm


@router.delete("/{alarm_id}")
def delete_alarm(alarm_id: int) -> dict:
    """Eliminar una alarma por su ID"""
    deleted = _alarm_service.delete_alarm(alarm_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Alarma {alarm_id} no encontrada")
    return {"message": f"Alarma {alarm_id} eliminada correctamente"}


@router.get("/check")
def check_triggered_alarms(
    timezone: str = Query(default="America/Bogota", description="Zona horaria IANA")
) -> list:
    """
    Verificar si hay alarmas que deben sonar ahora.
    El frontend hace polling a este endpoint cada segundo.
    """
    return _alarm_service.check_triggered(timezone=timezone)


@router.delete("")
def delete_all_alarms() -> dict:
    """Eliminar todas las alarmas (con precaución)"""
    count = _alarm_service.delete_all()
    return {"message": f"{count} alarmas eliminadas"}
