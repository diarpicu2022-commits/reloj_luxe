"""
Clase base Node para la Lista Circular Doblemente Enlazada.
Cada nodo contiene datos y punteros al nodo anterior y siguiente.
"""


class Node:
    """
    Nodo base de la estructura de datos.
    Contiene dos punteros que permiten recorrido bidireccional
    y la naturaleza circular del reloj.
    """

    def __init__(self, data):
        # Datos almacenados en el nodo
        self.data = data
        # Puntero al nodo anterior (permite recorrido hacia atrás)
        self.prev: "Node | None" = None
        # Puntero al nodo siguiente (permite recorrido hacia adelante)
        self.next: "Node | None" = None

    def __repr__(self) -> str:
        return f"Node(data={self.data})"
