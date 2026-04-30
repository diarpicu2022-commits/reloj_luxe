"""
Cliente HTTP para comunicarse con el backend FastAPI del Reloj LCDN.
Centraliza todas las llamadas a la API. Nunca hardcodear URLs fuera de este archivo.
"""

import requests
from config import AppConfig


class ApiClient:
    """
    Realiza peticiones HTTP al backend FastAPI.
    Usa la URL base definida en AppConfig (nunca hardcodeada aquí).
    """

    def __init__(self) -> None:
        self._base_url: str = AppConfig.API_BASE_URL
        self._timeout: int = 5  # segundos máximos de espera

    def _get(self, path: str, params: dict = None) -> dict:
        """Petición GET genérica con manejo de errores."""
        url = f"{self._base_url}{path}"
        response = requests.get(url, params=params, timeout=self._timeout)
        response.raise_for_status()
        return response.json()

    def _post(self, path: str, json: dict = None) -> dict:
        """Petición POST genérica."""
        url = f"{self._base_url}{path}"
        response = requests.post(url, json=json, timeout=self._timeout)
        response.raise_for_status()
        return response.json()

    def _patch(self, path: str) -> dict:
        """Petición PATCH genérica."""
        url = f"{self._base_url}{path}"
        response = requests.patch(url, timeout=self._timeout)
        response.raise_for_status()
        return response.json()

    def _delete(self, path: str) -> dict:
        """Petición DELETE genérica."""
        url = f"{self._base_url}{path}"
        response = requests.delete(url, timeout=self._timeout)
        response.raise_for_status()
        return response.json()

    # ── Endpoints del reloj ──────────────────────────────────────

    def get_time(self, timezone: str = AppConfig.DEFAULT_TIMEZONE) -> dict:
        """Obtiene la hora actual con ángulos calculados desde la LCDN."""
        return self._get("/api/clock/time", params={"timezone": timezone})

    def get_structure(self, timezone: str = AppConfig.DEFAULT_TIMEZONE) -> dict:
        """Obtiene la estructura de las tres LCDN para el panel educativo."""
        return self._get("/api/clock/structure", params={"timezone": timezone})

    def get_world_clocks(self) -> list:
        """Obtiene la hora actual en 8 ciudades del mundo."""
        return self._get("/api/clock/world")

    def get_popular_timezones(self) -> list:
        """Obtiene la lista de zonas horarias populares."""
        return self._get("/api/clock/timezones/popular")

    # ── Endpoints de alarmas ─────────────────────────────────────

    def get_alarms(self) -> list:
        """Lista todas las alarmas guardadas."""
        return self._get("/api/alarms")

    def create_alarm(self, hour: int, minute: int, label: str, timezone: str, youtube_url: str = None) -> dict:
        """Crea una nueva alarma."""
        data = {
            "hour": hour,
            "minute": minute,
            "label": label,
            "timezone": timezone,
        }
        if youtube_url:
            data["youtube_url"] = youtube_url
        return self._post("/api/alarms", json=data)

    def toggle_alarm(self, alarm_id: int) -> dict:
        """Activa o desactiva una alarma por su ID."""
        return self._patch(f"/api/alarms/{alarm_id}/toggle")

    def delete_alarm(self, alarm_id: int) -> dict:
        """Elimina una alarma por su ID."""
        return self._delete(f"/api/alarms/{alarm_id}")

    def check_alarms(self, timezone: str = AppConfig.DEFAULT_TIMEZONE) -> list:
        """Verifica cuáles alarmas deben dispararse en este momento."""
        return self._get("/api/alarms/check", params={"timezone": timezone})
