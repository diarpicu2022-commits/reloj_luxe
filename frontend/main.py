"""
Punto de entrada del frontend Python del Reloj Analógico CronoLink.
"""

import sys
import os

# Asegurar que los módulos del frontend se encuentren correctamente
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from views.main_window import MainWindow


def main() -> None:
    """Inicia la aplicación de escritorio."""
    app = MainWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
