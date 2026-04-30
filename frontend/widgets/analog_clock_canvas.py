"""
Hylian Antique — Reloj analógico estilo bronce vintage.
Esfera negra profunda, bisel de bronce triple, Trifuerza dorada
dibujada con polígonos y partículas de polvo dorado animadas.
"""

import math
import random
import tkinter as tk
from config import AppConfig


class AnalogClockCanvas(tk.Canvas):
    """
    Canvas Hylian Antique:
    - Esfera negro profundo con degradado radial (20 capas)
    - Bisel triple de bronce envejecido con grabado
    - Marcadores rectangulares: bronce claro (cardinal) / bronce oscuro (resto)
    - Trifuerza (3 triángulos) dibujada en el centro con halo de brillo
    - Manecillas cónicas bronce + línea de bisel dorada
    - Partículas de polvo dorado que flotan alrededor de la esfera
    - Ring exterior que pulsa en bronce cálido
    """

    NUM_DUST = 55       # partículas de polvo dorado
    NUM_SPARKLES = 6    # destellos de 4 puntas

    def __init__(self, parent, size: int = AppConfig.CLOCK_SIZE, **kwargs) -> None:
        C = AppConfig.COLORS
        super().__init__(parent, width=size, height=size,
                         bg=C["clock_bg"], highlightthickness=0, **kwargs)
        self.size = size
        self.center = size / 2
        self.radius = size / 2 * 0.81

        self._hour_angle: float = 0.0
        self._minute_angle: float = 0.0
        self._second_angle: float = 0.0
        self._dust_phase: float = 0.0
        self._glow_phase: float = 0.0

        self._dust = self._gen_dust()
        self._sparkles = self._gen_sparkles()

        self._draw_static()
        self._animate_dust()
        self._animate_glow()

    # ── Partículas de polvo dorado ────────────────────────────────

    def _gen_dust(self) -> list:
        """Partículas doradas que orbitan alrededor del bisel."""
        particles = []
        cx, cy = self.center, self.center
        r_inner = self.radius * 1.10
        r_outer = self.size / 2 * 0.985

        # Tonos: bronce oscuro · bronce · dorado · cobre
        TONES = [
            (60, 90, 30, 50, 0, 10),     # bronce oscuro
            (150, 200, 100, 140, 20, 50), # bronce medio
            (200, 232, 150, 192, 50, 96), # dorado cálido
            (180, 210, 100, 130, 30, 60), # cobre
        ]
        attempts = 0
        while len(particles) < self.NUM_DUST and attempts < 500:
            attempts += 1
            angle = random.uniform(0, 2 * math.pi)
            r = random.uniform(r_inner, r_outer)
            x = cx + math.cos(angle) * r
            y = cy + math.sin(angle) * r
            if 0 < x < self.size and 0 < y < self.size:
                t = random.choice(TONES)
                particles.append({
                    "x": x, "y": y,
                    "size": random.uniform(0.5, 2.2),
                    "phase": random.uniform(0, 2 * math.pi),
                    "speed": random.uniform(0.012, 0.055),
                    "tone": t,
                })
        return particles

    def _gen_sparkles(self) -> list:
        """Destellos dorados de 4 puntas."""
        sparkles = []
        cx, cy = self.center, self.center
        r_inner = self.radius * 1.13
        r_outer = self.size / 2 * 0.975
        COLORS = ["#e8c060", "#c8922a", "#d4956a", "#f0d080"]

        attempts = 0
        while len(sparkles) < self.NUM_SPARKLES and attempts < 200:
            attempts += 1
            angle = random.uniform(0, 2 * math.pi)
            r = random.uniform(r_inner, r_outer)
            x = cx + math.cos(angle) * r
            y = cy + math.sin(angle) * r
            if 0 < x < self.size and 0 < y < self.size:
                sparkles.append({
                    "x": x, "y": y,
                    "size": random.uniform(1.8, 4.0),
                    "phase": random.uniform(0, 2 * math.pi),
                    "speed": random.uniform(0.010, 0.028),
                    "color": random.choice(COLORS),
                })
        return sparkles

    def _animate_dust(self) -> None:
        self._dust_phase += 0.045
        self.delete("star")

        for p in self._dust:
            bri = 0.2 + 0.8 * (0.5 + 0.5 * math.sin(
                self._dust_phase * p["speed"] + p["phase"]))
            t = p["tone"]
            rv = int(t[0] + bri * (t[1] - t[0]))
            gv = int(t[2] + bri * (t[3] - t[2]))
            bv = int(t[4] + bri * (t[5] - t[4]))
            col = f"#{rv:02x}{gv:02x}{bv:02x}"
            sz = p["size"] * (0.5 + 0.5 * bri)
            x, y = p["x"], p["y"]
            self.create_oval(x - sz, y - sz, x + sz, y + sz,
                             fill=col, outline="", tags="star")

        for sp in self._sparkles:
            bri = 0.1 + 0.9 * (0.5 + 0.5 * math.sin(
                self._dust_phase * sp["speed"] + sp["phase"]))
            if bri < 0.35:
                continue
            sz = sp["size"] * bri
            x, y = sp["x"], sp["y"]
            col = sp["color"]
            arm = sz * 1.8
            w = max(1, sz * 0.4)
            self.create_line(x - arm, y, x + arm, y,
                             fill=col, width=w, capstyle=tk.ROUND, tags="star")
            self.create_line(x, y - arm, x, y + arm,
                             fill=col, width=w, capstyle=tk.ROUND, tags="star")
            self.create_oval(x - sz * 0.4, y - sz * 0.4,
                             x + sz * 0.4, y + sz * 0.4,
                             fill=col, outline="", tags="star")

        self.after(70, self._animate_dust)

    def _animate_glow(self) -> None:
        """Ring de bronce que pulsa suavemente alrededor del bisel."""
        self._glow_phase += 0.025
        self.delete("glow_ring")
        cx, cy, r = self.center, self.center, self.radius
        pulse = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(self._glow_phase))
        glow_r = r * 1.08

        # Capas del halo bronce (de afuera hacia adentro)
        for offset, width, alpha in [(4, 12, 0.15), (2, 8, 0.28), (0, 4, 0.55)]:
            gr = glow_r + offset
            # Interpolar entre bronce oscuro y dorado brillante
            rv = int(0x6a + pulse * (0xe8 - 0x6a))
            gv = int(0x4a + pulse * (0xc0 - 0x4a))
            bv = int(0x10 + pulse * (0x60 - 0x10))
            col = f"#{rv:02x}{gv:02x}{bv:02x}"
            self.create_oval(cx - gr, cy - gr, cx + gr, cy + gr,
                             fill="", outline=col,
                             width=max(1, int(width * pulse * alpha * 4)),
                             tags="glow_ring")

        self.after(50, self._animate_glow)

    # ── Geometría ────────────────────────────────────────────────

    def _to_rad(self, deg: float) -> float:
        return math.radians(deg - 90)

    def _polar(self, angle_deg: float, r: float):
        rad = self._to_rad(angle_deg)
        return (self.center + math.cos(rad) * r,
                self.center + math.sin(rad) * r)

    def _rect_marker(self, angle_deg: float, dist: float,
                     w: float, h: float, fill: str) -> None:
        cx, cy = self.center, self.center
        rad = self._to_rad(angle_deg)
        perp = rad + math.pi / 2
        mx = cx + math.cos(rad) * dist
        my = cy + math.sin(rad) * dist
        hw, hh = w / 2, h / 2
        pts = [
            mx + math.cos(rad)*hh + math.cos(perp)*hw,
            my + math.sin(rad)*hh + math.sin(perp)*hw,
            mx + math.cos(rad)*hh - math.cos(perp)*hw,
            my + math.sin(rad)*hh - math.sin(perp)*hw,
            mx - math.cos(rad)*hh - math.cos(perp)*hw,
            my - math.sin(rad)*hh - math.sin(perp)*hw,
            mx - math.cos(rad)*hh + math.cos(perp)*hw,
            my - math.sin(rad)*hh + math.sin(perp)*hw,
        ]
        self.create_polygon(pts, fill=fill, outline="", tags="static")

    # ── Trifuerza ────────────────────────────────────────────────

    def _draw_triforce(self, cx: float, cy: float) -> None:
        """
        Dibuja la Trifuerza de Zelda centrada en (cx, cy):
        3 triángulos equiláteros apuntando hacia arriba.
        """
        C = AppConfig.COLORS
        side = 30.0           # lado de cada triángulo pequeño
        hs = side / 2.0       # media base
        h = side * 0.866      # altura del triángulo
        gap = 1.5             # separación entre triángulos

        # El bounding box total tiene altura ≈ 2h + gap, ancho ≈ 2*side
        # Centramos: top del triángulo superior en (cx, cy - h - gap/2)
        top_y = cy - h - gap / 2

        def tri(ax, ay, bx, by, ccx, ccy, fill, outline):
            self.create_polygon(ax, ay, bx, by, ccx, ccy,
                                fill=fill, outline=outline, width=1, tags="static")

        # Halo oscuro (triángulos ligeramente más grandes)
        for dx, dy in [(0, 0), (-hs, h + gap), (hs, h + gap)]:
            apex_x = cx + dx
            apex_y = top_y + dy
            pad = 2
            tri(apex_x, apex_y - pad,
                apex_x - hs - pad, apex_y + h + pad,
                apex_x + hs + pad, apex_y + h + pad,
                C["triforce_glow"], "")

        # Triángulo superior (parte alta de la Trifuerza)
        tri(cx, top_y,
            cx - hs, top_y + h,
            cx + hs, top_y + h,
            C["triforce_fill"], C["triforce_hi"])

        # Triángulo inferior izquierdo
        tri(cx - hs, top_y + h + gap,
            cx - side, top_y + 2*h + gap,
            cx, top_y + 2*h + gap,
            C["triforce_fill"], C["triforce_hi"])

        # Triángulo inferior derecho
        tri(cx + hs, top_y + h + gap,
            cx, top_y + 2*h + gap,
            cx + side, top_y + 2*h + gap,
            C["triforce_fill"], C["triforce_hi"])

        # Highlight (línea más clara en la parte superior de cada triángulo)
        hi_col = C["triforce_hi"]
        line_w = 1.0
        for (ax, ay, bx, by) in [
            (cx - hs, top_y + h, cx, top_y),               # lado izq-sup del triángulo superior
            (cx, top_y, cx + hs, top_y + h),               # lado der-sup
            (cx - side, top_y + 2*h + gap, cx - hs, top_y + h + gap),
            (cx - hs, top_y + h + gap, cx, top_y + 2*h + gap),
            (cx + hs, top_y + h + gap, cx + side, top_y + 2*h + gap),
            (cx, top_y + 2*h + gap, cx + hs, top_y + h + gap),
        ]:
            self.create_line(ax, ay, bx, by,
                             fill=hi_col, width=line_w, tags="static")

    # ── Manecilla cónica bronce ───────────────────────────────────

    def _sword_hand(self, angle_deg: float, length: float,
                    base_w: float, color: str, glow_color: str,
                    tail_ratio: float = 0.14) -> None:
        """Manecilla cónica con halo y bisel dorado."""
        cx, cy = self.center, self.center
        rad = self._to_rad(angle_deg)
        perp = rad + math.pi / 2
        hw = base_w / 2

        tip_x = cx + math.cos(rad) * length
        tip_y = cy + math.sin(rad) * length
        wide_dist = length * 0.22
        wx = cx + math.cos(rad) * wide_dist
        wy = cy + math.sin(rad) * wide_dist
        tail_len = length * tail_ratio
        bx = cx - math.cos(rad) * tail_len
        by = cy - math.sin(rad) * tail_len

        # Halo oscuro (ancho)
        hw2 = hw * 1.8
        gpts = [tip_x, tip_y,
                wx + math.cos(perp)*hw2, wy + math.sin(perp)*hw2,
                bx + math.cos(perp)*hw2*0.5, by + math.sin(perp)*hw2*0.5,
                bx - math.cos(perp)*hw2*0.5, by - math.sin(perp)*hw2*0.5,
                wx - math.cos(perp)*hw2, wy - math.sin(perp)*hw2]
        self.create_polygon(gpts, fill=glow_color, outline="", tags="hand")

        # Manecilla principal
        pts = [tip_x, tip_y,
               wx + math.cos(perp)*hw, wy + math.sin(perp)*hw,
               bx + math.cos(perp)*hw*0.45, by + math.sin(perp)*hw*0.45,
               bx - math.cos(perp)*hw*0.45, by - math.sin(perp)*hw*0.45,
               wx - math.cos(perp)*hw, wy - math.sin(perp)*hw]
        self.create_polygon(pts, fill=color, outline="", tags="hand")

        # Bisel central más claro
        try:
            rr = min(255, int(color[1:3], 16) + 60)
            rg = min(255, int(color[3:5], 16) + 50)
            rb = min(255, int(color[5:7], 16) + 20)
            hl = f"#{rr:02x}{rg:02x}{rb:02x}"
        except Exception:
            hl = "#e8c060"
        self.create_line(cx + math.cos(rad)*wide_dist*0.6,
                         cy + math.sin(rad)*wide_dist*0.6,
                         tip_x - math.cos(rad)*3,
                         tip_y - math.sin(rad)*3,
                         fill=hl, width=1, tags="hand")

    # ── Dibujo estático ──────────────────────────────────────────

    def _draw_static(self) -> None:
        C = AppConfig.COLORS
        cx, cy, r = self.center, self.center, self.radius

        # 1. Sombra profunda
        self.create_oval(cx-r+7, cy-r+11, cx+r+7, cy+r+11,
                         fill=C["clock_shadow"], outline="", tags="static")

        # 2. Anillo exterior del bisel (negro con borde bronce oscuro)
        self.create_oval(cx-r*1.155, cy-r*1.155, cx+r*1.155, cy+r*1.155,
                         fill="#090704", outline="#3a2808", width=2.5, tags="static")

        # 3. Grabado de bisel exterior (patrón anular oscuro)
        self.create_oval(cx-r*1.13, cy-r*1.13, cx+r*1.13, cy+r*1.13,
                         fill="#0c0a06", outline="#2a1e08", width=2, tags="static")

        # 4. Línea dorada del bisel (el lujo bronce)
        self.create_oval(cx-r*1.09, cy-r*1.09, cx+r*1.09, cy+r*1.09,
                         fill="", outline=C["bezel_gold"], width=2.5, tags="static")

        # 5. Segunda línea de bisel más fina (bronce oscuro)
        self.create_oval(cx-r*1.065, cy-r*1.065, cx+r*1.065, cy+r*1.065,
                         fill="", outline=C["bezel_gold_dark"], width=1, tags="static")

        # 6. Anillo interior del bisel
        self.create_oval(cx-r*1.045, cy-r*1.045, cx+r*1.045, cy+r*1.045,
                         fill="#0b0904", outline="#1e1608", width=1.5, tags="static")

        # 7. Esfera con profundidad (negro cálido — 20 círculos)
        er, eg, eb = 0x14, 0x12, 0x08   # borde: marrón muy oscuro
        cr2, cg2, cb2 = 0x06, 0x06, 0x04  # centro: casi negro
        steps = 20
        for i in range(steps, 0, -1):
            frac = i / steps
            rv = int(cr2 + frac*(er-cr2))
            gv = int(cg2 + frac*(eg-cg2))
            bv = int(cb2 + frac*(eb-cb2))
            ri = r * (i / steps)
            self.create_oval(cx-ri, cy-ri, cx+ri, cy+ri,
                             fill=f"#{rv:02x}{gv:02x}{bv:02x}",
                             outline="", tags="static")

        # 8. Anillo decorativo interior (grabado antiguo)
        self.create_oval(cx-r*0.94, cy-r*0.94, cx+r*0.94, cy+r*0.94,
                         fill="", outline="#2a2010", width=1.5, tags="static")
        self.create_oval(cx-r*0.92, cy-r*0.92, cx+r*0.92, cy+r*0.92,
                         fill="", outline="#181208", width=1, tags="static")

        # 9. Graduaciones de minutos (60 marcas pequeñas)
        for i in range(60):
            if i % 5 == 0:
                continue
            angle_rad = math.radians(i * 6 - 90)
            sz = 1.0 if i % 2 == 0 else 0.7
            col = "#3a2810" if i % 2 == 0 else "#281e08"
            px = cx + math.cos(angle_rad) * r * 0.935
            py = cy + math.sin(angle_rad) * r * 0.935
            self.create_oval(px-sz, py-sz, px+sz, py+sz,
                             fill=col, outline="", tags="static")

        # 10. Marcadores de hora (rectángulos bronce)
        for i in range(12):
            angle = i * 30
            is_cardinal = (i % 3 == 0)
            if is_cardinal:
                # Halo bronce (capa detrás)
                self._rect_marker(angle, r*0.858, 9, r*0.12+2, "#2a1800")
                # Marcador bronce principal
                self._rect_marker(angle, r*0.858, 5.5, r*0.12, C["mark_hour"])
                # Highlight dorado
                self._rect_marker(angle, r*0.858, 2, r*0.11, C["primary_light"])
            else:
                # Marcador bronce oscuro menor
                self._rect_marker(angle, r*0.868, 3, r*0.075, C["mark_hour_alt"])

        # 11. Números 1–12 (Georgia, dorado cálido)
        for i in range(1, 13):
            tx, ty = self._polar(i*30, r*0.72)
            self.create_text(tx, ty, text=str(i),
                             font=AppConfig.FONTS["clock_num"],
                             fill=C["num_color"], tags="static")

        # 12. Trifuerza — emblema central debajo de las manecillas
        #     Se dibuja ANTES de las manecillas para quedar detrás de ellas.
        #     Centrada ligeramente debajo del centro de la esfera.
        self._draw_triforce(cx, cy + r * 0.22)

        # 13. Texto pequeño "CRONOLINK" debajo de la Trifuerza (estilo reloj lujoso)
        self.create_text(cx, cy + r*0.62, text="CronoLink",
                         font=("Georgia", 8, "italic"),
                         fill=C["mark_hour_alt"], tags="static")

    # ── Actualización dinámica ───────────────────────────────────

    def update_angles(self, hour_angle: float, minute_angle: float,
                      second_angle: float) -> None:
        self._hour_angle = hour_angle
        self._minute_angle = minute_angle
        self._second_angle = second_angle
        self._redraw_hands()

    def _redraw_hands(self) -> None:
        self.delete("hand")
        C = AppConfig.COLORS
        cx, cy, r = self.center, self.center, self.radius

        # Hora — bronce dorado, cónica gruesa
        self._sword_hand(self._hour_angle, r*0.50, 15,
                         C["hand_h"], C["hand_h_glow"], tail_ratio=0.15)

        # Minutos — dorado claro, más larga
        self._sword_hand(self._minute_angle, r*0.74, 10,
                         C["hand_m"], C["hand_m_glow"], tail_ratio=0.14)

        # Segundos — cobre fino + contrapeso circular
        rad_s = self._to_rad(self._second_angle)
        tip_x = cx + math.cos(rad_s) * r * 0.87
        tip_y = cy + math.sin(rad_s) * r * 0.87
        back_x = cx - math.cos(rad_s) * r * 0.24
        back_y = cy - math.sin(rad_s) * r * 0.24

        # Halo oscuro del segundo
        self.create_line(cx, cy, tip_x, tip_y,
                         fill="#1a0e00", width=5, capstyle=tk.ROUND, tags="hand")
        # Línea cobre principal
        self.create_line(cx, cy, tip_x, tip_y,
                         fill=C["hand_s"], width=1.5, capstyle=tk.ROUND, tags="hand")
        # Cola de contrapeso
        self.create_line(cx, cy, back_x, back_y,
                         fill=C["hand_s"], width=4.5, capstyle=tk.ROUND, tags="hand")
        # Círculo del contrapeso
        cw_x = cx - math.cos(rad_s) * r * 0.18
        cw_y = cy - math.sin(rad_s) * r * 0.18
        self.create_oval(cw_x-7, cw_y-7, cw_x+7, cw_y+7,
                         fill=C["hand_s"], outline="", tags="hand")
        self.create_oval(cw_x-3, cw_y-3, cw_x+3, cw_y+3,
                         fill="#e8a060", outline="", tags="hand")

        # ── Joya central bronce (6 capas) ────────────────────────
        JEWEL = [
            (14,  "#1e1200"),          # halo exterior oscuro
            (12,  C["primary"]),       # bronce exterior
            (9,   "#080604"),          # anillo negro
            (6.5, C["copper"]),        # cobre
            (4,   C["primary_light"]), # dorado interior
            (2,   "#f0e0a0"),          # centro marfil brillante
        ]
        for rj, clr in JEWEL:
            self.create_oval(cx-rj, cy-rj, cx+rj, cy+rj,
                             fill=clr, outline="", tags="hand")
