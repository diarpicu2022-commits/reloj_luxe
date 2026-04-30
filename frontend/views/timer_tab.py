"""
Pestaña del Temporizador — Aurora Luxe con arco de colores dinámicos.
"""

import threading
import platform
import customtkinter as ctk
from config import AppConfig
from models import TimerModel
from widgets import CircularProgress


class TimerTab(ctk.CTkFrame):
    """Temporizador de cuenta regresiva con presets y arco de progreso Aurora Luxe."""

    PRESETS = [5, 10, 15, 20, 30, 45, 60, 90]
    PRESET_COLORS = ["#8b5cf6", "#06b6d4", "#f5a623", "#f43f8f",
                     "#10b981", "#ffd580", "#c4b5fd", "#f43f8f"]

    def __init__(self, parent, **kwargs) -> None:
        C = AppConfig.COLORS
        super().__init__(parent, fg_color=C["bg"], corner_radius=0, **kwargs)
        self._model = TimerModel()
        self._job = None
        self._build_ui()

    def _build_ui(self) -> None:
        C = AppConfig.COLORS

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="both", expand=True, padx=18, pady=14)

        # ── Izquierda: arco + display ────────────────────────────
        left = ctk.CTkFrame(row, fg_color=C["bg_card"], corner_radius=22,
                            border_color=C["border"], border_width=1, width=310)
        left.pack(side="left", fill="y", padx=(0, 10))
        left.pack_propagate(False)

        ctk.CTkLabel(
            left, text="◷  Tiempo Restante",
            font=AppConfig.FONTS["heading"],
            text_color=C["text_s"],
        ).pack(pady=(22, 4))

        self._arc = CircularProgress(left, size=AppConfig.TIMER_ARC_SIZE)
        self._arc.pack(pady=(0, 6))

        self._timer_display = ctk.CTkLabel(
            left, text="00:00:00",
            font=AppConfig.FONTS["timer"],
            text_color=C["secondary"],
        )
        self._timer_display.pack()

        self._status_lbl = ctk.CTkLabel(
            left, text="Configura un tiempo →",
            font=AppConfig.FONTS["small"],
            text_color=C["text_m"],
        )
        self._status_lbl.pack(pady=(4, 0))

        # Botones
        btns = ctk.CTkFrame(left, fg_color="transparent")
        btns.pack(pady=(18, 24))

        self._btn_start = ctk.CTkButton(
            btns, text="▷  Iniciar",
            command=self._toggle_start,
            fg_color=C["primary"],
            hover_color=C["primary_hover"],
            text_color="#ffffff",
            corner_radius=14,
            font=AppConfig.FONTS["subheading"],
            width=138, height=46,
        )
        self._btn_start.pack(side="left", padx=4)

        ctk.CTkButton(
            btns, text="↺",
            command=self._reset,
            fg_color=C["secondary_pale"],
            hover_color=C["border"],
            text_color=C["secondary"],
            border_color=C["secondary"],
            border_width=1,
            corner_radius=14,
            font=AppConfig.FONTS["subheading"],
            width=54, height=46,
        ).pack(side="left", padx=4)

        # ── Derecha: configuración ───────────────────────────────
        right = ctk.CTkFrame(row, fg_color="transparent")
        right.pack(side="left", fill="both", expand=True)

        # Entrada manual HH:MM:SS
        input_card = ctk.CTkFrame(right, fg_color=C["bg_card"], corner_radius=18,
                                  border_color=C["border"], border_width=1)
        input_card.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(
            input_card, text="Configurar tiempo manual",
            font=AppConfig.FONTS["subheading"],
            text_color=C["text_s"],
        ).pack(anchor="w", padx=16, pady=(16, 8))

        fields_row = ctk.CTkFrame(input_card, fg_color="transparent")
        fields_row.pack(padx=16, pady=(0, 8))

        entry_style = dict(
            fg_color=C["bg_input"],
            text_color=C["text_b"],
            font=AppConfig.FONTS["time_med"],
            width=76, justify="center", height=46,
        )

        self._hvar = ctk.StringVar(value="00")
        self._mvar = ctk.StringVar(value="00")
        self._svar = ctk.StringVar(value="00")

        for label, var, color in [
            ("Horas", self._hvar, C["primary"]),
            ("Min",   self._mvar, C["secondary"]),
            ("Seg",   self._svar, C["secondary"]),
        ]:
            col = ctk.CTkFrame(fields_row, fg_color="transparent")
            col.pack(side="left", padx=5)
            ctk.CTkLabel(col, text=label, font=AppConfig.FONTS["small"],
                         text_color=color).pack()
            e = ctk.CTkEntry(col, textvariable=var,
                              border_color=color, **entry_style)
            e.pack()

        ctk.CTkButton(
            input_card, text="Configurar",
            command=self._set_timer,
            fg_color=C["primary"],
            hover_color=C["primary_hover"],
            text_color="#ffffff",
            corner_radius=12,
            font=AppConfig.FONTS["body"],
            height=38,
        ).pack(fill="x", padx=16, pady=(4, 16))

        # Presets rápidos
        preset_card = ctk.CTkFrame(right, fg_color=C["bg_card"], corner_radius=18,
                                   border_color=C["border"], border_width=1)
        preset_card.pack(fill="x")

        ctk.CTkLabel(
            preset_card, text="Presets rápidos",
            font=AppConfig.FONTS["subheading"],
            text_color=C["text_s"],
        ).pack(anchor="w", padx=16, pady=(16, 8))

        grid = ctk.CTkFrame(preset_card, fg_color="transparent")
        grid.pack(padx=16, pady=(0, 16))

        for i, (minutes, pcolor) in enumerate(zip(self.PRESETS, self.PRESET_COLORS)):
            ctk.CTkButton(
                grid, text=f"{minutes}m",
                command=lambda m=minutes: self._preset(m),
                fg_color=C["bg_input"],
                hover_color=C["primary_pale"],
                text_color=pcolor,
                border_color=pcolor,
                border_width=1,
                corner_radius=10,
                font=AppConfig.FONTS["subheading"],
                width=76, height=38,
            ).grid(row=i // 4, column=i % 4, padx=4, pady=4)

    def _set_timer(self) -> None:
        try:
            h = int(self._hvar.get() or 0)
            m = int(self._mvar.get() or 0)
            s = int(self._svar.get() or 0)
        except ValueError:
            return
        if h + m + s == 0:
            return
        self._model.set(h, m, s)
        self._timer_display.configure(
            text=TimerModel.format_ms(self._model.remaining_ms),
            text_color=AppConfig.COLORS["ai"])
        self._arc.set_progress(0.0)
        self._status_lbl.configure(text="Listo — presiona Iniciar")

    def _preset(self, minutes: int) -> None:
        self._model.set(0, minutes, 0)
        self._mvar.set(f"{minutes:02d}")
        self._hvar.set("00")
        self._svar.set("00")
        self._timer_display.configure(
            text=TimerModel.format_ms(self._model.remaining_ms),
            text_color=AppConfig.COLORS["ai"])
        self._arc.set_progress(0.0)
        self._status_lbl.configure(text=f"Preset de {minutes} minutos")

    def _toggle_start(self) -> None:
        C = AppConfig.COLORS
        if self._model.is_running:
            self._model.pause()
            self._btn_start.configure(
                text="▷  Continuar",
                fg_color=C["running"],
                hover_color="#0d9970",
            )
            self._stop_tick()
        elif self._model.total_ms > 0:
            self._model.start()
            self._btn_start.configure(
                text="⏸  Pausar",
                fg_color=C["warning"],
                hover_color="#d97706",
            )
            self._start_tick()

    def _reset(self) -> None:
        self._stop_tick()
        self._model.reset()
        C = AppConfig.COLORS
        self._btn_start.configure(
            text="▷  Iniciar",
            fg_color=C["primary"],
            hover_color=C["primary_hover"],
        )
        self._timer_display.configure(
            text=TimerModel.format_ms(self._model.remaining_ms),
            text_color=C["secondary"])
        self._arc.set_progress(0.0)
        self._status_lbl.configure(text="Reiniciado")

    def _start_tick(self) -> None:
        self._tick()

    def _tick(self) -> None:
        if self._model.tick():
            C = AppConfig.COLORS
            self._timer_display.configure(text="¡Tiempo!", text_color=C["primary"])
            self._arc.set_progress(1.0)
            self._btn_start.configure(
                text="▷  Iniciar",
                fg_color=C["primary"],
                hover_color=C["primary_hover"],
            )
            self._status_lbl.configure(text="⏰ ¡El tiempo ha terminado!")
            self._play_sound()
            return
        if self._model.is_running:
            remaining = self._model.remaining_ms
            self._timer_display.configure(text=TimerModel.format_ms(remaining))
            # Color cambia según tiempo restante
            if self._model.progress > 0.85:
                self._timer_display.configure(
                    text_color=AppConfig.COLORS["secondary"])
            elif self._model.progress > 0.6:
                self._timer_display.configure(
                    text_color=AppConfig.COLORS["primary"])
            self._arc.set_progress(self._model.progress)
            self._job = self.after(100, self._tick)

    def _stop_tick(self) -> None:
        if self._job:
            self.after_cancel(self._job)
            self._job = None

    def _play_sound(self) -> None:
        def _s():
            try:
                if platform.system() == "Windows":
                    import winsound
                    for freq in [523, 659, 784, 1047]:
                        winsound.Beep(freq, 280)
                else:
                    self.bell()
            except Exception:
                self.bell()
        threading.Thread(target=_s, daemon=True).start()
