"""
Panel educativo que visualiza las tres CronoLink del reloj en tiempo real.
Solo visible si el usuario hace clic en "Ver estructura".
"""

import customtkinter as ctk
from config import AppConfig


class CdllPanel(ctk.CTkFrame):
    """Muestra ventana de 7 nodos centrada en el nodo activo de cada manecilla."""

    WINDOW = 7
    HAND_LABELS = {"hour": "⏛ Horas", "minute": "⏛ Minutos", "second": "⏛ Segundos"}
    HAND_DESC = "CronoLink"
    HAND_COLORS = {
        "hour":   AppConfig.COLORS["hand_h"],
        "minute": AppConfig.COLORS["hand_m"],
        "second": AppConfig.COLORS["hand_s"],
    }

    def __init__(self, parent, **kwargs) -> None:
        C = AppConfig.COLORS
        super().__init__(parent, fg_color=C["primary_pale"],
                         corner_radius=14, **kwargs)
        self._frames: dict = {}
        self._build()

    def _build(self) -> None:
        C = AppConfig.COLORS
        ctk.CTkLabel(
            self, text="Estructura Interna — CronoLink",
            font=AppConfig.FONTS["subheading"], text_color=C["primary"],
        ).pack(anchor="w", padx=14, pady=(10, 2))
        # Título colapsable - educación solo bajo demanda
        self._edu_visible = False
        self._edu_frame = ctk.CTkFrame(self, fg_color="transparent")
        
        ctk.CTkLabel(
            self,
            text="Estructura Interna — CronoLink",
            font=AppConfig.FONTS["subheading"], text_color=C["primary"],
        ).pack(anchor="w", padx=14, pady=(10, 2))
        
        # Botón para mostrar info educativa (oculta por defecto)
        self._edu_btn = ctk.CTkButton(
            self,
            text="📖 Mostrar info educativa",
            command=self._toggle_edu,
            fg_color="transparent",
            hover_color=C["primary_pale"],
            text_color=C["primary"],
            anchor="w",
            font=AppConfig.FONTS["small"],
            height=28,
        )
        self._edu_btn.pack(anchor="w", padx=14, pady=(0, 6))

        for hand_type in ("hour", "minute", "second"):
            outer = ctk.CTkFrame(self, fg_color=C["bg_card"], corner_radius=10)
            outer.pack(fill="x", padx=10, pady=(0, 6))
            color = self.HAND_COLORS[hand_type]
            ctk.CTkLabel(outer, text=self.HAND_LABELS[hand_type],
                         font=AppConfig.FONTS["subheading"],
                         text_color=color).pack(anchor="w", padx=12, pady=(8, 2))
            active_lbl = ctk.CTkLabel(outer, text="Nodo activo: —",
                                      font=AppConfig.FONTS["small"],
                                      text_color=C["text_s"])
            active_lbl.pack(anchor="w", padx=12)
            outer._active_lbl = active_lbl
            nodes_f = ctk.CTkFrame(outer, fg_color="transparent")
            nodes_f.pack(fill="x", padx=12, pady=(4, 10))
            outer._nodes_f = nodes_f
            self._frames[hand_type] = outer

    def _toggle_edu(self) -> None:
        """Mostrar/ocultar información educativa."""
        self._edu_visible = not self._edu_visible
        if self._edu_visible:
            self._edu_frame.pack(anchor="w", padx=14, pady=(0, 6))
            ctk.CTkLabel(
                self._edu_frame,
                text="Cada manecilla usa un CronoLink. El último nodo apunta al primero (circularidad).",
                font=AppConfig.FONTS["small"], text_color=C["text_s"],
            ).pack(anchor="w")
            self._edu_btn.configure(text="📖 Ocultar info educativa")
        else:
            self._edu_frame.pack_forget()
            self._edu_btn.configure(text="📖 Mostrar info educativa")

    def update_structure(self, data: dict) -> None:
        for hand_type in ("hour", "minute", "second"):
            key = f"{hand_type}_hand"
            if key in data:
                self._update_hand(hand_type, data[key])

    def _update_hand(self, hand_type: str, hand_data: dict) -> None:
        C = AppConfig.COLORS
        color = self.HAND_COLORS[hand_type]
        outer = self._frames[hand_type]
        nodes = hand_data.get("nodes", [])
        if not nodes:
            return

        active_idx = next((i for i, n in enumerate(nodes) if n.get("is_active")), 0)
        active_val = nodes[active_idx]["value"]
        outer._active_lbl.configure(
            text=f"Nodo activo: {active_val}  ·  {len(nodes)} nodos en total")

        # Ventana de WINDOW nodos
        half = self.WINDOW // 2
        n = len(nodes)
        window = [(offset, nodes[(active_idx + offset) % n])
                  for offset in range(-half, half + 1)]

        for w in outer._nodes_f.winfo_children():
            w.destroy()

        ctk.CTkLabel(outer._nodes_f, text="↩", font=AppConfig.FONTS["small"],
                     text_color=C["text_m"]).pack(side="left", padx=1)

        for i, (_, node) in enumerate(window):
            is_active = node.get("is_active", False)
            box = ctk.CTkFrame(outer._nodes_f,
                               fg_color=color if is_active else C["primary_pale"],
                               corner_radius=7, width=62)
            box.pack(side="left", padx=2)
            box.pack_propagate(False)

            ctk.CTkLabel(box, text=str(node["value"]),
                         font=AppConfig.FONTS["cdll_val"],
                         text_color="#ffffff" if is_active else C["primary"]).pack(pady=(4, 0))
            ctk.CTkLabel(box,
                         text=f"←{node.get('prev_value','?')} {node.get('next_value','?')}→",
                         font=AppConfig.FONTS["cdll_node"],
                         text_color="#d8d8d8" if is_active else C["text_s"]).pack(pady=(0, 4))

            if i < len(window) - 1:
                ctk.CTkLabel(outer._nodes_f, text="⇄",
                             font=AppConfig.FONTS["small"],
                             text_color=C["text_m"]).pack(side="left", padx=1)

        ctk.CTkLabel(outer._nodes_f, text="↩", font=AppConfig.FONTS["small"],
                     text_color=C["text_m"]).pack(side="left", padx=1)
