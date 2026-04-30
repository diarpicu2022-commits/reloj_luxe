"""
Pestaña del Cronómetro — Aurora Luxe con display gigante y tabla de vueltas colorida.
"""

import customtkinter as ctk
from config import AppConfig
from models import StopwatchModel


class StopwatchTab(ctk.CTkFrame):
    """Cronómetro con pantalla Consolas y tabla de vueltas con colores vibrantes."""

    def __init__(self, parent, **kwargs) -> None:
        C = AppConfig.COLORS
        super().__init__(parent, fg_color=C["bg"], corner_radius=0, **kwargs)
        self._model = StopwatchModel()
        self._job = None
        self._lap_colors = [C["primary"], C["secondary"], C["primary"], C["secondary"]]
        self._build_ui()

    def _build_ui(self) -> None:
        C = AppConfig.COLORS

        # ── Panel superior: pantalla ─────────────────────────────
        top = ctk.CTkFrame(self, fg_color=C["bg_card"], corner_radius=22,
                           border_color=C["border"], border_width=1)
        top.pack(fill="x", padx=18, pady=(14, 10))

        ctk.CTkLabel(
            top, text="◎  Cronómetro",
            font=AppConfig.FONTS["heading"],
            text_color=C["text_s"],
        ).pack(pady=(18, 0))

        # Display de tiempo — Consolas, violeta
        self._display = ctk.CTkLabel(
            top, text="00:00.00",
            font=AppConfig.FONTS["stopwatch"],
            text_color=C["primary"],
        )
        self._display.pack(pady=(0, 2))

        self._status_bar = ctk.CTkLabel(
            top, text="Listo para iniciar",
            font=AppConfig.FONTS["small"],
            text_color=C["text_m"],
        )
        self._status_bar.pack(pady=(0, 18))

        # Botones de control
        btn_row = ctk.CTkFrame(top, fg_color="transparent")
        btn_row.pack(pady=(0, 22))

        btn_cfg = dict(corner_radius=14, font=AppConfig.FONTS["subheading"],
                       width=148, height=48)

        self._btn_start = ctk.CTkButton(
            btn_row, text="▷  Iniciar",
            command=self._toggle,
            fg_color=C["primary"],
            hover_color=C["primary_hover"],
            text_color="#ffffff",
            **btn_cfg,
        )
        self._btn_start.pack(side="left", padx=6)

        self._btn_lap = ctk.CTkButton(
            btn_row, text="◎  Vuelta",
            command=self._lap,
            fg_color=C["primary_pale"],
            hover_color=C["border"],
            text_color=C["primary_light"],
            border_color=C["primary"],
            border_width=1,
            **btn_cfg,
        )
        self._btn_lap.pack(side="left", padx=6)

        self._btn_reset = ctk.CTkButton(
            btn_row, text="↺  Reiniciar",
            command=self._reset,
            fg_color=C["secondary_pale"],
            hover_color=C["border"],
            text_color=C["secondary"],
            border_color=C["secondary"],
            border_width=1,
            **btn_cfg,
        )
        self._btn_reset.pack(side="left", padx=6)

        # ── Tabla de vueltas ─────────────────────────────────────
        table_card = ctk.CTkFrame(self, fg_color=C["bg_card"], corner_radius=22,
                                  border_color=C["border"], border_width=1)
        table_card.pack(fill="both", expand=True, padx=18, pady=(0, 14))

        # Encabezado
        header = ctk.CTkFrame(table_card, fg_color=C["primary_pale"],
                              corner_radius=10)
        header.pack(fill="x", padx=12, pady=(12, 0))

        for col, w, color in [
            ("Vuelta",         90, C["primary_light"]),
            ("Tiempo parcial", 200, C["secondary"]),
            ("Tiempo total",   200, C["primary"]),
        ]:
            ctk.CTkLabel(
                header, text=col,
                font=AppConfig.FONTS["subheading"],
                text_color=color,
                width=w, anchor="center",
            ).pack(side="left", padx=8, pady=8)

        self._lap_scroll = ctk.CTkScrollableFrame(
            table_card, fg_color="transparent",
            scrollbar_button_color=C["border"])
        self._lap_scroll.pack(fill="both", expand=True, padx=12, pady=(4, 12))

        self._empty_lbl = ctk.CTkLabel(
            self._lap_scroll,
            text="Registra una vuelta para verla aquí",
            font=AppConfig.FONTS["body"],
            text_color=C["text_m"],
        )
        self._empty_lbl.pack(pady=24)

        self._lap_count = 0

    def _toggle(self) -> None:
        C = AppConfig.COLORS
        if self._model.is_running:
            self._model.pause()
            self._btn_start.configure(
                text="▷  Continuar",
                fg_color=C["running"],
                hover_color="#0d9970",
            )
            self._status_bar.configure(text="En pausa", text_color=C["warning"])
            self._stop_tick()
        else:
            self._model.start()
            self._btn_start.configure(
                text="⏸  Pausar",
                fg_color=C["warning"],
                hover_color="#d97706",
            )
            self._status_bar.configure(text="Corriendo…",
                                       text_color=C["running"])
            self._start_tick()

    def _lap(self) -> None:
        record = self._model.lap()
        if record is None:
            return
        self._empty_lbl.pack_forget()
        C = AppConfig.COLORS
        self._lap_count += 1

        # Color cíclico por vuelta
        accent = self._lap_colors[(self._lap_count - 1) % len(self._lap_colors)]
        bg = C["bg_row_alt"] if record.number % 2 == 0 else C["bg_card"]

        row = ctk.CTkFrame(self._lap_scroll, fg_color=bg, corner_radius=8,
                           border_color=accent, border_width=1)
        row.pack(fill="x", pady=2)

        for text, w, color in [
            (f"#{record.number}", 90, accent),
            (StopwatchModel.format_ms(record.split_ms), 200, C["secondary"]),
            (StopwatchModel.format_ms(record.total_ms), 200, C["primary"]),
        ]:
            ctk.CTkLabel(
                row, text=text,
                font=AppConfig.FONTS["mono"],
                text_color=color,
                width=w, anchor="center",
            ).pack(side="left", padx=8, pady=8)

    def _reset(self) -> None:
        self._stop_tick()
        self._model.reset()
        self._lap_count = 0
        C = AppConfig.COLORS
        self._display.configure(text="00:00.00", text_color=C["primary"])
        self._status_bar.configure(text="Listo para iniciar",
                                   text_color=C["text_m"])
        self._btn_start.configure(
            text="▷  Iniciar",
            fg_color=C["primary"],
            hover_color=C["primary_hover"],
        )
        for w in self._lap_scroll.winfo_children():
            w.destroy()
        self._empty_lbl = ctk.CTkLabel(
            self._lap_scroll,
            text="Registra una vuelta para verla aquí",
            font=AppConfig.FONTS["body"],
            text_color=AppConfig.COLORS["text_m"],
        )
        self._empty_lbl.pack(pady=24)

    def _start_tick(self) -> None:
        self._tick()

    def _tick(self) -> None:
        if self._model.is_running:
            elapsed = self._model.elapsed_ms
            self._display.configure(text=StopwatchModel.format_ms(elapsed))
            # Color del display cambia según tiempo
            if elapsed > 60000:
                color = AppConfig.COLORS["primary"]
            elif elapsed > 30000:
                color = AppConfig.COLORS["ai"]
            else:
                color = AppConfig.COLORS["violet"]
            self._display.configure(text_color=color)
            self._job = self.after(30, self._tick)

    def _stop_tick(self) -> None:
        if self._job:
            self.after_cancel(self._job)
            self._job = None
