"""
Servicio de alarmas.
Gestiona la creación, listado, eliminación y verificación de alarmas.
Las alarmas se almacenan en memoria (sin base de datos para simplicidad).
"""

from datetime import datetime
from typing import Optional
import pytz


class AlarmService:
    """
    Servicio de gestión de alarmas del reloj.
    Almacena las alarmas en una lista en memoria.
    """

    def __init__(self):
        # Lista de alarmas activas
        self._alarms: list[dict] = []
        # Contador para IDs únicos
        self._next_id: int = 1

    def create_alarm(
        self,
        hour: int,
        minute: int,
        label: str,
        timezone: str = "America/Bogota",
        repeat_days: Optional[list[str]] = None,
    ) -> dict:
        """
        Crear una nueva alarma.

        Args:
            hour: Hora (0-23)
            minute: Minuto (0-59)
            label: Nombre descriptivo de la alarma
            timezone: Zona horaria de la alarma
            repeat_days: Días de repetición ['Mon','Tue',...] o None para una sola vez
        """
        # Validar hora y minuto
        if not (0 <= hour <= 23):
            raise ValueError(f"Hora inválida: {hour}. Debe estar entre 0 y 23.")
        if not (0 <= minute <= 59):
            raise ValueError(f"Minuto inválido: {minute}. Debe estar entre 0 y 59.")

        alarm = {
            "id": self._next_id,
            "hour": hour,
            "minute": minute,
            "label": label or f"Alarma {self._next_id}",
            "timezone": timezone,
            "repeat_days": repeat_days or [],
            "active": True,
            "youtube_url": None,
            "created_at": datetime.now().isoformat(),
        }

        self._alarms.append(alarm)
        self._next_id += 1
        return alarm

    def list_alarms(self) -> list[dict]:
        """Obtener todas las alarmas"""
        return self._alarms.copy()

    def get_alarm(self, alarm_id: int) -> Optional[dict]:
        """Obtener una alarma por su ID"""
        for alarm in self._alarms:
            if alarm["id"] == alarm_id:
                return alarm
        return None

    def toggle_alarm(self, alarm_id: int) -> Optional[dict]:
        """Activar o desactivar una alarma"""
        for alarm in self._alarms:
            if alarm["id"] == alarm_id:
                alarm["active"] = not alarm["active"]
                return alarm
        return None

    def delete_alarm(self, alarm_id: int) -> bool:
        """
        Eliminar una alarma por ID.
        Retorna True si se eliminó correctamente.
        """
        original_count = len(self._alarms)
        self._alarms = [a for a in self._alarms if a["id"] != alarm_id]
        return len(self._alarms) < original_count

    def check_triggered(self, timezone: str = "America/Bogota") -> list[dict]:
        """
        Verificar si alguna alarma activa debe sonar ahora.
        Se activa durante todo el minuto para asegurar que no se pierda.
 
        Returns:
            Lista de alarmas que están sonando en este momento
        """
        try:
            tz = pytz.timezone(timezone)
        except Exception:
            tz = pytz.timezone("America/Bogota")
 
        now = datetime.now(tz)
        triggered = []
 
        # Nombres de días en inglés para comparar con repeat_days
        day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        current_day = day_names[now.weekday()]
 
        for alarm in self._alarms:
            if not alarm["active"]:
                continue
 
            # Verificar si la hora y minuto coinciden
            if alarm["hour"] != now.hour or alarm["minute"] != now.minute:
                continue
 
            # Verificar día de repetición (si aplica)
            if alarm["repeat_days"]:
                if current_day not in alarm["repeat_days"]:
                    continue
 
            triggered.append(alarm)
 
        return triggered

    def delete_all(self) -> int:
        """Eliminar todas las alarmas. Retorna cuántas se eliminaron."""
        count = len(self._alarms)
        self._alarms = []
        return count
