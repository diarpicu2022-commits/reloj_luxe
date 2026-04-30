"""
Arco de progreso circular Hylian Antique — bronce · cobre · verde.
"""

import math
import tkinter as tk
from config import AppConfig


class CircularProgress(tk.Canvas):
    """Arco de progreso premium: cicla de bronce → cobre → verde bosque."""

    def __init__(self, parent, size: int = AppConfig.TIMER_ARC_SIZE, **kwargs) -> None:
        C = AppConfig.COLORS
        super().__init__(parent, width=size, height=size,
                         bg=C["bg_card"], highlightthickness=0, **kwargs)
        self.size = size
        self._progress: float = 0.0
        self._redraw()

    def set_progress(self, value: float) -> None:
        self._progress = max(0.0, min(1.0, value))
        self.delete("all")
        self._redraw()

    def _get_arc_color(self, progress: float) -> str:
        """Interpola: bronce (0%) → cobre (50%) → verde (85%) → dorado (100%)."""
        if progress < 0.5:
            t = progress / 0.5
            rc = int(0xc8 + t * (0xb8 - 0xc8))
            gc = int(0x92 + t * (0x73 - 0x92))
            bc = int(0x2a + t * (0x33 - 0x2a))
        elif progress < 0.85:
            t = (progress - 0.5) / 0.35
            rc = int(0xb8 + t * (0x5a - 0xb8))
            gc = int(0x73 + t * (0x8c - 0x73))
            bc = int(0x33 + t * (0x5a - 0x33))
        else:
            t = (progress - 0.85) / 0.15
            rc = int(0x5a + t * (0xe8 - 0x5a))
            gc = int(0x8c + t * (0xc0 - 0x8c))
            bc = int(0x5a + t * (0x60 - 0x5a))
        return f"#{rc:02x}{gc:02x}{bc:02x}"

    def _redraw(self) -> None:
        C = AppConfig.COLORS
        s = self.size
        pad = 12
        x0, y0, x1, y1 = pad, pad, s - pad, s - pad
        cx, cy = s / 2, s / 2

        # Anillo de fondo oscuro
        self.create_arc(x0, y0, x1, y1, start=90, extent=-359.9,
                        style=tk.ARC, outline="#1e1200", width=18)

        arc_color = self._get_arc_color(self._progress)

        if self._progress > 0.003:
            extent = -(self._progress * 359.9)
            # Sombra
            self.create_arc(x0+2, y0+2, x1+2, y1+2, start=90, extent=extent,
                            style=tk.ARC, outline="#0a0800", width=20)
            # Arco principal
            self.create_arc(x0, y0, x1, y1, start=90, extent=extent,
                            style=tk.ARC, outline=arc_color, width=16)
            # Destello
            self.create_arc(x0+3, y0+3, x1-3, y1-3, start=90, extent=extent,
                            style=tk.ARC, outline="#f0d08040", width=3)

            # Punto luminoso en la punta
            arc_end_rad = math.radians(90 - self._progress * 360)
            r_arc = (s - 2 * pad) / 2
            px = cx + math.cos(arc_end_rad) * r_arc
            py = cy - math.sin(arc_end_rad) * r_arc
            self.create_oval(px-7, py-7, px+7, py+7,
                             fill=arc_color, outline="")
            self.create_oval(px-3, py-3, px+3, py+3,
                             fill="#f0e0a0", outline="")

        pct = int(self._progress * 100)
        pct_color = arc_color if self._progress > 0 else C["text_m"]

        self.create_text(cx, cy - 14, text=f"{pct}%",
                         font=("Georgia", 22, "bold"), fill=pct_color)
        self.create_text(cx, cy + 12, text="completado",
                         font=("Segoe UI", 9), fill=C["text_s"])
        if self._progress >= 1.0:
            self.create_text(cx, cy + 30, text="✓ Listo",
                             font=("Georgia", 10, "bold"), fill=C["secondary"])
