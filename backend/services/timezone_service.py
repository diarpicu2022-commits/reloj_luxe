"""
Servicio de zonas horarias.
Proporciona la lista de zonas horarias disponibles y datos de ciudades del mundo.
"""

from datetime import datetime
import pytz


class TimezoneService:
    """Servicio para gestionar zonas horarias y ciudades del mundo"""

    # Ciudades del mundo para el reloj mundial
    WORLD_CITIES = [
        {"city": "Bogotá", "country": "Colombia", "timezone": "America/Bogota", "emoji": "🇨🇴"},
        {"city": "Nueva York", "country": "Estados Unidos", "timezone": "America/New_York", "emoji": "🇺🇸"},
        {"city": "Londres", "country": "Reino Unido", "timezone": "Europe/London", "emoji": "🇬🇧"},
        {"city": "París", "country": "Francia", "timezone": "Europe/Paris", "emoji": "🇫🇷"},
        {"city": "Tokio", "country": "Japón", "timezone": "Asia/Tokyo", "emoji": "🇯🇵"},
        {"city": "Sídney", "country": "Australia", "timezone": "Australia/Sydney", "emoji": "🇦🇺"},
        {"city": "Dubai", "country": "EAU", "timezone": "Asia/Dubai", "emoji": "🇦🇪"},
        {"city": "Moscú",            "country": "Rusia",   "timezone": "Europe/Moscow",       "emoji": "🇷🇺"},
    ]

    def get_world_clocks(self) -> list[dict]:
        """Obtener hora actual en las ciudades del mundo configuradas"""
        result = []
        for city_info in self.WORLD_CITIES:
            try:
                tz = pytz.timezone(city_info["timezone"])
                now = datetime.now(tz)
                hours = now.hour
                minutes = now.minute
                seconds = now.second

                hour_12 = hours % 12 or 12
                period = "AM" if hours < 12 else "PM"

                # Calcular ángulo para mini-reloj
                hour_angle = (hours % 12) * 30.0 + minutes * 0.5
                minute_angle = minutes * 6.0 + seconds * 0.1
                second_angle = seconds * 6.0

                result.append({
                    **city_info,
                    "display_time": f"{hour_12:02d}:{minutes:02d} {period}",
                    "hours_12": hour_12,
                    "minutes": minutes,
                    "seconds": seconds,
                    "period": period,
                    "hour_angle": hour_angle,
                    "minute_angle": minute_angle,
                    "second_angle": second_angle,
                    "date": now.strftime("%d/%m"),
                    "timezone_abbr": now.strftime("%Z"),
                })
            except Exception as e:
                print(f"[WORLD-CLOCK] Error con {city_info['city']}: {e}")
                continue

        return result

    def list_timezones(self) -> list[str]:
        """Listar todas las zonas horarias disponibles"""
        return sorted(pytz.all_timezones)

    def get_popular_timezones(self) -> list[dict]:
        """Obtener zonas horarias populares con información adicional"""
        return [
            {"value": c["timezone"], "label": f"{c['city']} ({c['country']})", "emoji": c["emoji"]}
            for c in self.WORLD_CITIES
        ]
