"""
Manecilla del reloj implementada con una Lista Circular Doblemente Enlazada.

La LCDN es la estructura perfecta para modelar una manecilla porque:
1. CIRCULAR: después del 59 viene el 0, después del 12 viene el 1
2. DOBLE: se puede retroceder en el tiempo (función de retroceso)
3. Cada posición es un nodo con valor explícito (educativo y trazable)
"""

from models.circular_doubly_linked_list import CircularDoublyLinkedList
from models.clock_unit import ClockUnit
from models.node import Node


class ClockHand:
    """
    Manecilla del reloj analógico.

    Cada manecilla (horas, minutos, segundos) mantiene su propia LCDN
    con todos los valores posibles. El 'current_node' apunta al valor activo.
    """

    # Ángulos por unidad para cada tipo de manecilla
    DEGREES_PER_UNIT = {
        "hour": 30.0,    # 360° / 12 horas = 30° por hora
        "minute": 6.0,   # 360° / 60 minutos = 6° por minuto
        "second": 6.0,   # 360° / 60 segundos = 6° por segundo
    }

    def __init__(self, hand_type: str, max_value: int, start_value: int = 0):
        """
        Args:
            hand_type: 'hour', 'minute' o 'second'
            max_value: Valor máximo incluido (12 para horas, 59 para min/seg)
            start_value: Valor mínimo incluido (1 para horas, 0 para min/seg)
        """
        self.hand_type = hand_type
        self.max_value = max_value
        self.start_value = start_value

        # La LCDN que modela el movimiento circular de la manecilla
        self.list = CircularDoublyLinkedList()

        # Nodo actualmente activo (posición actual de la manecilla)
        self.current_node: Node | None = None

        # Construir la lista con todos los valores posibles
        self._build_circular_sequence()

    def _build_circular_sequence(self):
        """
        Construir la secuencia circular con todos los valores posibles.
        Ejemplo para minutos: 0 → 1 → 2 → ... → 59 → (vuelve a 0)
        """
        for value in range(self.start_value, self.max_value + 1):
            unit = ClockUnit(value)
            self.list.insert_at_end(unit)

        # El nodo activo inicial es el head (primer valor)
        self.current_node = self.list.head
        if self.current_node:
            self.current_node.data.is_active = True

    def set_value(self, value: int):
        """
        Posicionar la manecilla en un valor específico.
        Sincroniza la LCDN con la hora real del sistema.
        """
        # Buscar el nodo con el valor objetivo
        target_unit = ClockUnit(value)
        found_node = self.list.find_node(target_unit)

        if found_node:
            # Desactivar el nodo actual
            if self.current_node:
                self.current_node.data.is_active = False
            # Activar el nuevo nodo
            self.current_node = found_node
            self.current_node.data.is_active = True

    def advance(self) -> bool:
        """
        Avanzar la manecilla una posición hacia adelante.
        Gracias a la LCDN, al llegar al último nodo automáticamente
        vuelve al primero sin condiciones especiales.

        Returns:
            True si completó un ciclo completo (útil para propagar a la siguiente manecilla)
        """
        if not self.current_node:
            return False

        # Desactivar nodo actual
        self.current_node.data.is_active = False
        # Moverse al siguiente (la circularidad garantiza que existe)
        self.current_node = self.current_node.next
        # Activar nuevo nodo
        self.current_node.data.is_active = True

        # Detectar si completamos un ciclo (volvimos al inicio)
        return self.current_node == self.list.head

    def retreat(self) -> bool:
        """
        Retroceder la manecilla una posición.
        Esta operación es posible gracias al puntero 'prev' de la LCDN.
        En una lista simplemente enlazada, retroceder sería O(n).

        Returns:
            True si completó un ciclo completo hacia atrás
        """
        if not self.current_node:
            return False

        self.current_node.data.is_active = False
        # Moverse al anterior (solo posible con LCDN)
        self.current_node = self.current_node.prev
        self.current_node.data.is_active = True

        # Detectar ciclo completo hacia atrás
        return self.current_node == self.list.head.prev

    def get_current_value(self) -> int:
        """Obtener el valor numérico actual de la manecilla"""
        if self.current_node:
            return self.current_node.data.value
        return self.start_value

    def get_angle_degrees(self, smooth_fraction: float = 0.0) -> float:
        """
        Calcular el ángulo en grados para renderizar la manecilla en el canvas.
        El parámetro smooth_fraction permite animación fluida (0.0 a 1.0).

        Args:
            smooth_fraction: Fracción del siguiente paso para suavizar el movimiento
        """
        value = self.get_current_value()
        degrees_per_unit = self.DEGREES_PER_UNIT.get(self.hand_type, 6.0)
        base_angle = (value - self.start_value) * degrees_per_unit
        return base_angle + (smooth_fraction * degrees_per_unit)

    def get_all_values(self) -> list[int]:
        """Obtener todos los valores de la lista (para visualización educativa)"""
        nodes = self.list.traverse_forward()
        return [node.value for node in nodes]

    def get_structure_data(self) -> dict:
        """
        Exportar la estructura de la LCDN para visualización educativa en el frontend.
        Muestra cómo funciona la lista circular con el nodo activo resaltado.
        """
        nodes_data = []
        if self.list.head:
            current = self.list.head
            while True:
                nodes_data.append({
                    "value": current.data.value,
                    "is_active": current.data.is_active,
                    "has_prev": current.prev is not None,
                    "has_next": current.next is not None,
                    "prev_value": current.prev.data.value if current.prev else None,
                    "next_value": current.next.data.value if current.next else None,
                })
                current = current.next
                if current == self.list.head:
                    break

        return {
            "hand_type": self.hand_type,
            "size": self.list.size,
            "current_value": self.get_current_value(),
            "is_circular": True,
            "is_doubly_linked": True,
            "nodes": nodes_data,
        }

    def __repr__(self) -> str:
        return (
            f"ClockHand(type={self.hand_type}, "
            f"current={self.get_current_value()}, "
            f"size={self.list.size})"
        )
