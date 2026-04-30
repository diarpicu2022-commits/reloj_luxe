"""
Reloj analógico construido sobre tres Listas Circulares Doblemente Enlazadas.

Arquitectura:
    Clock
    ├── ClockHand(hour)   → LCDN con 12 nodos (1..12)
    ├── ClockHand(minute) → LCDN con 60 nodos (0..59)
    └── ClockHand(second) → LCDN con 60 nodos (0..59)

La propagación de ciclos funciona igual que en un reloj mecánico:
    59 segundos → avanza los minutos → si minutos completan ciclo → avanza horas
"""

from models.clock_hand import ClockHand


class Clock:
    """
    Reloj analógico modelado con tres LCDN.

    Las tres manecillas son independientes pero coordinadas:
    cuando los segundos completan 60, los minutos avanzan;
    cuando los minutos completan 60, las horas avanzan.
    """

    def __init__(self):
        # Manecilla de horas: 12 nodos (1 a 12), 30° por nodo
        self.hour_hand = ClockHand(hand_type="hour", max_value=12, start_value=1)
        # Manecilla de minutos: 60 nodos (0 a 59), 6° por nodo
        self.minute_hand = ClockHand(hand_type="minute", max_value=59, start_value=0)
        # Manecilla de segundos: 60 nodos (0 a 59), 6° por nodo
        self.second_hand = ClockHand(hand_type="second", max_value=59, start_value=0)

    def set_time(self, hours: int, minutes: int, seconds: int):
        """
        Sincronizar las tres LCDN con una hora específica.
        Convierte formato 24h a 12h para las horas.
        """
        # Convertir a formato 12h (0h → 12, 13h → 1, etc.)
        hour_12 = hours % 12
        if hour_12 == 0:
            hour_12 = 12

        self.hour_hand.set_value(hour_12)
        self.minute_hand.set_value(minutes)
        self.second_hand.set_value(seconds)

    def tick(self):
        """
        Avanzar el reloj un segundo.
        Propaga ciclos completos hacia las manecillas superiores.
        Demuestra la circularidad de la LCDN en acción.
        """
        # Avanzar segundos; si completó ciclo, avanzar minutos
        second_completed_cycle = self.second_hand.advance()

        if second_completed_cycle:
            # Los segundos completaron 60; avanzar minutos
            minute_completed_cycle = self.minute_hand.advance()

            if minute_completed_cycle:
                # Los minutos completaron 60; avanzar horas
                self.hour_hand.advance()

    def get_angles(self, minute_fraction: float = 0.0, second_fraction: float = 0.0) -> dict:
        """
        Calcular los ángulos de las tres manecillas para renderizar el reloj.
        Las fracciones permiten movimiento continuo y suave.

        Args:
            minute_fraction: Segundos actuales / 60 (para suavizar minutos)
            second_fraction: Milisegundos actuales / 1000 (para suavizar segundos)
        """
        hours = self.hour_hand.get_current_value()
        minutes = self.minute_hand.get_current_value()
        seconds = self.second_hand.get_current_value()

        # Ángulo suave de la hora: incluye fracción de minutos
        hour_angle = (hours % 12) * 30.0 + minutes * 0.5

        # Ángulo suave de los minutos: incluye fracción de segundos
        minute_angle = minutes * 6.0 + seconds * 0.1

        # Ángulo suave de los segundos: incluye fracción de milisegundos
        second_angle = seconds * 6.0 + second_fraction * 6.0

        return {
            "hour_angle": hour_angle,
            "minute_angle": minute_angle,
            "second_angle": second_angle,
        }

    def get_current_time(self) -> dict:
        """Obtener tiempo actual de las tres LCDN"""
        return {
            "hours": self.hour_hand.get_current_value(),
            "minutes": self.minute_hand.get_current_value(),
            "seconds": self.second_hand.get_current_value(),
        }

    def get_current_time_with_links(self) -> dict:
        """Obtener información del nodo actual con prev/next para la UI"""
        def _get_hand_info(hand):
            if hand.current_node:
                return {
                    "value": hand.current_node.data.value,
                    "prev": hand.current_node.prev.data.value if hand.current_node.prev else None,
                    "next": hand.current_node.next.data.value if hand.current_node.next else None,
                }
            return {"value": None, "prev": None, "next": None}
        
        return {
            "hour": _get_hand_info(self.hour_hand),
            "minute": _get_hand_info(self.minute_hand),
            "second": _get_hand_info(self.second_hand),
        }

    def get_educational_structure(self) -> dict:
        """
        Exportar la estructura completa de las tres LCDN.
        Para la visualización educativa en el frontend.
        """
        return {
            "hour_hand": self.hour_hand.get_structure_data(),
            "minute_hand": self.minute_hand.get_structure_data(),
            "second_hand": self.second_hand.get_structure_data(),
            "description": (
                "El reloj usa tres Listas Circulares Doblemente Enlazadas. "
                "La circularidad modela perfectamente cómo el tiempo vuelve al inicio."
            ),
        }

    def __repr__(self) -> str:
        t = self.get_current_time()
        return f"Clock({t['hours']:02d}:{t['minutes']:02d}:{t['seconds']:02d})"
