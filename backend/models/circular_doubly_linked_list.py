"""
Lista Circular Doblemente Enlazada (LCDN).

Esta estructura de datos es el corazón del reloj:
- CIRCULAR: el último nodo apunta al primero (como el tiempo, 59→0, 12→1)
- DOBLE: cada nodo tiene puntero al anterior Y siguiente (recorrido bidireccional)

Aplicación al reloj:
- Los 60 segundos forman un ciclo circular perfecto
- Los 60 minutos forman otro ciclo circular
- Las 12 horas forman el ciclo más externo
"""

from models.node import Node


class CircularDoublyLinkedList:
    """
    Implementación de la Lista Circular Doblemente Enlazada.

    Propiedades garantizadas:
    1. El nodo 'head' apunta al primer elemento
    2. El último nodo.next apunta a head (circular)
    3. head.prev apunta al último nodo (circular doble)
    4. Cada nodo.prev apunta al nodo anterior
    """

    def __init__(self):
        # Puntero al primer nodo de la lista
        self.head: Node | None = None
        # Número total de nodos en la lista
        self.size: int = 0

    # ──────────────────────────────────────────────
    # Métodos de inserción
    # ──────────────────────────────────────────────

    def insert_at_end(self, data) -> Node:
        """
        Insertar un nuevo nodo al final de la lista circular.
        Mantiene la propiedad circular: nuevo_nodo.next = head
        """
        new_node = Node(data)

        if self.head is None:
            # Primer nodo: apunta a sí mismo (circularidad)
            self.head = new_node
            new_node.next = new_node
            new_node.prev = new_node
        else:
            # El último nodo actual es head.prev (por la circularidad)
            last = self.head.prev

            # Conectar nuevo nodo entre 'last' y 'head'
            last.next = new_node
            new_node.prev = last
            new_node.next = self.head
            self.head.prev = new_node

        self.size += 1
        return new_node

    def insert_at_beginning(self, data) -> Node:
        """
        Insertar un nuevo nodo al inicio de la lista circular.
        El nuevo nodo se convierte en el nuevo head.
        """
        new_node = Node(data)

        if self.head is None:
            self.head = new_node
            new_node.next = new_node
            new_node.prev = new_node
        else:
            last = self.head.prev

            new_node.next = self.head
            self.head.prev = new_node
            new_node.prev = last
            last.next = new_node
            self.head = new_node

        self.size += 1
        return new_node

    # ──────────────────────────────────────────────
    # Métodos de búsqueda
    # ──────────────────────────────────────────────

    def find_node(self, data) -> Node | None:
        """
        Buscar el primer nodo cuyo data sea igual al parámetro.
        Retorna None si no se encuentra.
        """
        if self.head is None:
            return None

        current = self.head
        # Verificar el primer nodo
        if current.data == data:
            return current

        current = current.next
        # Recorrer el resto de la lista hasta volver al inicio
        while current != self.head:
            if current.data == data:
                return current
            current = current.next

        return None

    def get_node_at(self, index: int) -> Node | None:
        """
        Obtener el nodo en una posición específica.
        Soporta índices negativos y usa módulo para la circularidad.
        """
        if self.head is None or self.size == 0:
            return None

        # Normalizar índice a rango [0, size-1]
        index = index % self.size
        current = self.head
        for _ in range(index):
            current = current.next

        return current

    # ──────────────────────────────────────────────
    # Métodos de recorrido
    # ──────────────────────────────────────────────

    def traverse_forward(self) -> list:
        """
        Recorrer la lista hacia adelante (siguiente).
        Demuestra la ventaja bidireccional de la LCDN.
        """
        if self.head is None:
            return []

        result = []
        current = self.head
        result.append(current.data)
        current = current.next

        while current != self.head:
            result.append(current.data)
            current = current.next

        return result

    def traverse_backward(self) -> list:
        """
        Recorrer la lista hacia atrás (anterior).
        Solo posible gracias al puntero 'prev' de la LCDN.
        """
        if self.head is None:
            return []

        result = []
        # Empezar desde el último nodo (head.prev)
        current = self.head.prev
        result.append(current.data)
        current = current.prev

        while current != self.head.prev:
            result.append(current.data)
            current = current.prev

        return result

    # ──────────────────────────────────────────────
    # Métodos de eliminación
    # ──────────────────────────────────────────────

    def delete(self, data) -> bool:
        """
        Eliminar el primer nodo con el dato especificado.
        Retorna True si se eliminó, False si no se encontró.
        """
        if self.head is None:
            return False

        # Caso: solo hay un nodo
        if self.size == 1 and self.head.data == data:
            self.head = None
            self.size = 0
            return True

        current = self.head

        # Buscar el nodo a eliminar
        while True:
            if current.data == data:
                # Re-asignar punteros (reasignación de anterior y siguiente)
                current.prev.next = current.next
                current.next.prev = current.prev

                # Si se elimina el head, actualizar referencia
                if current == self.head:
                    self.head = current.next

                self.size -= 1
                return True

            current = current.next
            if current == self.head:
                break  # Dimos la vuelta completa sin encontrar el dato

        return False

    # ──────────────────────────────────────────────
    # Utilidades
    # ──────────────────────────────────────────────

    def to_list(self) -> list:
        """Convertir la LCDN a una lista Python estándar"""
        return self.traverse_forward()

    def is_empty(self) -> bool:
        """Verificar si la lista está vacía"""
        return self.head is None

    def __len__(self) -> int:
        return self.size

    def __repr__(self) -> str:
        items = self.traverse_forward()
        return f"CircularDoublyLinkedList([{' ⇄ '.join(str(i) for i in items)}] ↩)"
