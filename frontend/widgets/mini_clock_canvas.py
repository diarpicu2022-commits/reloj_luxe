"""
Mini reloj analógico Hylian Antique — compacto para relojes del mundo.
"""

import math
import tkinter as tk
from config import AppConfig


class MiniClockCanvas(tk.Canvas):
    """Canvas de reloj compacto con esfera oscura, bisel bronce y mini-Trifuerza."""

    def __init__(self, parent, size: int = AppConfig.MINI_CLOCK_SIZE, **kwargs) -> None:
        C = AppConfig.COLORS
        super().__init__(parent, width=size, height=size,
                         bg=C["clock_bg"], highlightthickness=0, **kwargs)
        self.size = size
        self.center = size / 2
        self.radius = size / 2 * 0.81
        self._hour_angle: float = 0.0
        self._minute_angle: float = 0.0
        self._second_angle: float = 0.0
        self._draw_static()

    def _to_rad(self, deg: float) -> float:
        return math.radians(deg - 90)

    def update_angles(self, hour_angle: float, minute_angle: float,
                      second_angle: float) -> None:
        self._hour_angle = hour_angle
        self._minute_angle = minute_angle
        self._second_angle = second_angle
        self._redraw_hands()

    def _draw_static(self) -> None:
        C = AppConfig.COLORS
        cx, cy, r = self.center, self.center, self.radius

        # Sombra
        self.create_oval(cx-r+3, cy-r+4, cx+r+3, cy+r+4,
                         fill=C["clock_shadow"], outline="", tags="static")
        # Bisel exterior oscuro
        self.create_oval(cx-r*1.14, cy-r*1.14, cx+r*1.14, cy+r*1.14,
                         fill="#090704", outline="#2a1e08", width=1.5, tags="static")
        # Línea dorada del bisel
        self.create_oval(cx-r*1.09, cy-r*1.09, cx+r*1.09, cy+r*1.09,
                         fill="", outline=C["bezel_gold"], width=1.5, tags="static")
        # Bisel interior
        self.create_oval(cx-r*1.05, cy-r*1.05, cx+r*1.05, cy+r*1.05,
                         fill="#0b0904", outline="#1a1208", width=1, tags="static")

        # Esfera con profundidad (8 capas)
        er, eg, eb = 0x14, 0x12, 0x08
        cr2, cg2, cb2 = 0x06, 0x06, 0x04
        for i in range(8, 0, -1):
            frac = i / 8
            rv = int(cr2 + frac*(er-cr2))
            gv = int(cg2 + frac*(eg-cg2))
            bv = int(cb2 + frac*(eb-cb2))
            ri = r * (i / 8)
            self.create_oval(cx-ri, cy-ri, cx+ri, cy+ri,
                             fill=f"#{rv:02x}{gv:02x}{bv:02x}",
                             outline="", tags="static")

        # Anillo decorativo
        self.create_oval(cx-r*0.93, cy-r*0.93, cx+r*0.93, cy+r*0.93,
                         fill="", outline="#2a2010", width=1, tags="static")

        # Marcadores de hora
        for i in range(12):
            angle_rad = math.radians(i * 30 - 90)
            is_cardinal = (i % 3 == 0)
            dist = r * 0.83
            px = cx + math.cos(angle_rad) * dist
            py = cy + math.sin(angle_rad) * dist
            if is_cardinal:
                perp = angle_rad + math.pi / 2
                hw, hh = 2.5, r * 0.09
                pts = [px + math.cos(angle_rad)*hh + math.cos(perp)*hw,
                       py + math.sin(angle_rad)*hh + math.sin(perp)*hw,
                       px + math.cos(angle_rad)*hh - math.cos(perp)*hw,
                       py + math.sin(angle_rad)*hh - math.sin(perp)*hw,
                       px - math.cos(angle_rad)*hh - math.cos(perp)*hw,
                       py - math.sin(angle_rad)*hh - math.sin(perp)*hw,
                       px - math.cos(angle_rad)*hh + math.cos(perp)*hw,
                       py - math.sin(angle_rad)*hh + math.sin(perp)*hw]
                self.create_polygon(pts, fill=C["mark_hour"], outline="", tags="static")
            else:
                self.create_oval(px-1.8, py-1.8, px+1.8, py+1.8,
                                 fill=C["mark_hour_alt"], outline="", tags="static")

        # Mini Trifuerza (muy pequeña)
        side = 8.0
        hs, h_tri, gap = side/2, side*0.866, 0.8
        oy = cy + r * 0.20
        top_y = oy - h_tri - gap/2
        for pts in [
            [(cx, top_y), (cx-hs, top_y+h_tri), (cx+hs, top_y+h_tri)],
            [(cx-hs, top_y+h_tri+gap), (cx-side, top_y+2*h_tri+gap), (cx, top_y+2*h_tri+gap)],
            [(cx+hs, top_y+h_tri+gap), (cx, top_y+2*h_tri+gap), (cx+side, top_y+2*h_tri+gap)],
        ]:
            flat = [coord for pt in pts for coord in pt]
            self.create_polygon(flat, fill=C["triforce_fill"],
                                outline=C["triforce_hi"], width=0.5, tags="static")

    def _redraw_hands(self) -> None:
        self.delete("hand")
        C = AppConfig.COLORS
        cx, cy, r = self.center, self.center, self.radius

        # Hora — bronce
        rad_h = self._to_rad(self._hour_angle)
        ex = cx + math.cos(rad_h) * r * 0.45
        ey = cy + math.sin(rad_h) * r * 0.45
        self.create_line(cx, cy, ex, ey, fill="#1a0e00", width=7,
                         capstyle=tk.ROUND, tags="hand")
        self.create_line(cx, cy, ex, ey, fill=C["hand_h"], width=4.5,
                         capstyle=tk.ROUND, tags="hand")

        # Minutos — dorado
        rad_m = self._to_rad(self._minute_angle)
        ex = cx + math.cos(rad_m) * r * 0.70
        ey = cy + math.sin(rad_m) * r * 0.70
        self.create_line(cx, cy, ex, ey, fill="#100c00", width=5,
                         capstyle=tk.ROUND, tags="hand")
        self.create_line(cx, cy, ex, ey, fill=C["hand_m"], width=3,
                         capstyle=tk.ROUND, tags="hand")

        # Segundos — cobre fino
        rad_s = self._to_rad(self._second_angle)
        ex = cx + math.cos(rad_s) * r * 0.82
        ey = cy + math.sin(rad_s) * r * 0.82
        self.create_line(cx, cy, ex, ey, fill=C["hand_s"], width=1.5,
                         capstyle=tk.ROUND, tags="hand")

        # Joya (4 capas bronce)
        JEWEL = [(6, C["primary"]), (4.5, "#080604"),
                 (3, C["copper"]), (1.5, "#f0e0a0")]
        for rj, clr in JEWEL:
            self.create_oval(cx-rj, cy-rj, cx+rj, cy+rj,
                             fill=clr, outline="", tags="hand")
