"""
Unidad de tiempo almacenada en cada nodo de la Lista Circular Doble.
Representa un valor específico de hora, minuto o segundo.
"""


class ClockUnit:
    """
    Unidad temporal del reloj.
    Cada nodo de la LCDN contiene un ClockUnit que representa
    un valor posible en la esfera del reloj.
    """

    def __init__(self, value: int, label: str = ""):
        # Valor numérico de la unidad de tiempo (0-59 o 1-12)
        self.value = value
        # Etiqueta para mostrar en la interfaz
        self.label = label if label else str(value)
        # Indica si este nodo es el tiempo actual activo
        self.is_active: bool = False

    def __eq__(self, other) -> bool:
        """Comparación por valor para facilitar la búsqueda en la LCDN"""
        if isinstance(other, ClockUnit):
            return self.value == other.value
        if isinstance(other, int):
            return self.value == other
        return False

    def __repr__(self) -> str:
        active_marker = " ◀" if self.is_active else ""
        return f"ClockUnit({self.value}{active_marker})"

    def to_dict(self) -> dict:
        """Serializar para la API"""
        return {
            "value": self.value,
            "label": self.label,
            "is_active": self.is_active,
        }
