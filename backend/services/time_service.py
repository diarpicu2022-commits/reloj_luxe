"""
Servicio de tiempo.
Sincroniza el reloj LCDN con la hora real del sistema y calcula los ángulos
necesarios para renderizar el reloj analógico en el canvas del frontend.
"""

from datetime import datetime
import pytz

from models.clock import Clock


class TimeService:
    """
    Servicio que coordina la hora del sistema con el reloj LCDN.
    Proporciona todos los datos necesarios para el renderizado del frontend.
    """

    def __init__(self):
        # Instancia del reloj basado en LCDN
        self._clock = Clock()

    def get_time_data(self, timezone: str = "America/Bogota") -> dict:
        """
        Obtener todos los datos de tiempo para una zona horaria específica.
        Sincroniza la LCDN y calcula ángulos suaves para el canvas.

        Args:
            timezone: Zona horaria IANA (ej: 'America/Bogota', 'America/New_York')

        Returns:
            Diccionario con tiempo, ángulos y datos de la LCDN
        """
        try:
            tz = pytz.timezone(timezone)
        except pytz.exceptions.UnknownTimeZoneError:
            tz = pytz.timezone("America/Bogota")

        now = datetime.now(tz)

        hours = now.hour
        minutes = now.minute
        seconds = now.second
        milliseconds = now.microsecond // 1000

        # Sincronizar las tres LCDN con la hora actual
        self._clock.set_time(hours, minutes, seconds)

        # Fracción de segundo para animación suave
        second_fraction = milliseconds / 1000.0
        # Fracción de minuto para animación suave
        minute_fraction = seconds / 60.0

        # Calcular ángulos suaves (incluyen fracciones para movimiento continuo)
        angles = self._clock.get_angles(
            minute_fraction=minute_fraction,
            second_fraction=second_fraction,
        )

        # Formatear hora para mostrar en el frontend
        hour_12 = hours % 12 or 12
        period = "AM" if hours < 12 else "PM"

        return {
            "timezone": timezone,
            "timezone_abbr": now.strftime("%Z"),
            "timestamp": now.isoformat(),
            "display_time": f"{hour_12:02d}:{minutes:02d}:{seconds:02d} {period}",
            "display_time_24": now.strftime("%H:%M:%S"),
            "date": now.strftime("%A, %d de %B de %Y"),
            "date_short": now.strftime("%d/%m/%Y"),
            "hours_24": hours,
            "hours_12": hour_12,
            "minutes": minutes,
            "seconds": seconds,
            "milliseconds": milliseconds,
            "period": period,
            # Ángulos para el canvas (en grados, 0° = 12 en punto)
            "hour_angle": angles["hour_angle"],
            "minute_angle": angles["minute_angle"],
            "second_angle": angles["second_angle"],
            # Datos educativos de la LCDN (CronoLink)
            "cdll_current": self._clock.get_current_time_with_links(),
        }

    def get_structure_data(self, timezone: str = "America/Bogota") -> dict:
        """
        Obtener la estructura completa de las tres LCDN para visualización educativa.
        Sincroniza primero con el tiempo actual.
        """
        self.get_time_data(timezone)  # Sincronizar primero
        return self._clock.get_educational_structure()
