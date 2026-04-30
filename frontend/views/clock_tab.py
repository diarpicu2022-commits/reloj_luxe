"""
Pestaña del Reloj Principal — Aurora Luxe.
Layout mejorado: reloj a la izquierda, controles con colores vibrantes a la derecha.
"""

import threading
import datetime
import customtkinter as ctk
from config import AppConfig
from api_client import ApiClient
from groq_service import GroqService
from widgets import AnalogClockCanvas, AiChatPanel
from views.cdll_panel import CdllPanel


class ClockTab(ctk.CTkFrame):
    """Pestaña principal: reloj analógico + hora + zona horaria + IA integrada."""

    def __init__(self, parent, api_client: ApiClient, **kwargs) -> None:
        C = AppConfig.COLORS
        super().__init__(parent, fg_color=C["bg"], corner_radius=0, **kwargs)
        self._api = api_client
        self._timezone = AppConfig.DEFAULT_TIMEZONE
        self._cdll_visible = False
        self._ai_visible = False
        self._timezones: list = []
        self._offline_mode = False
        self._groq = GroqService()
        self._build_ui()

    def _build_ui(self) -> None:
        C = AppConfig.COLORS

        # ── Columna izquierda: reloj ─────────────────────────────
        left = ctk.CTkFrame(
            self, fg_color=C["bg_card"], corner_radius=22,
            border_color=C["border"], border_width=1,
        )
        left.pack(side="left", fill="y", padx=(14, 6), pady=14)

        self._clock_canvas = AnalogClockCanvas(left, size=AppConfig.CLOCK_SIZE)
        self._clock_canvas.pack(pady=(22, 6), padx=22)

        # Hora digital — Georgia, dorado
        self._time_lbl = ctk.CTkLabel(
            left, text="--:--:--",
            font=AppConfig.FONTS["time_big"],
            text_color=C["primary"],
        )
        self._time_lbl.pack()

        # Saludo IA — cyan suave
        self._greeting_lbl = ctk.CTkLabel(
            left, text="",
            font=("Segoe UI", 10, "italic"),
            text_color=C["secondary"],
            wraplength=290,
        )
        self._greeting_lbl.pack(pady=(3, 0), padx=20)

        # Fecha — gris claro itálica
        self._date_lbl = ctk.CTkLabel(
            left, text="—",
            font=AppConfig.FONTS["date_label"],
            text_color=C["text_s"],
        )
        self._date_lbl.pack(pady=(4, 0))

        # Zona horaria abreviada
        self._tz_lbl = ctk.CTkLabel(
            left, text="",
            font=AppConfig.FONTS["tz_label"],
            text_color=C["text_m"],
        )
        self._tz_lbl.pack(pady=(2, 18))

        # ── Columna derecha ──────────────────────────────────────
        right = ctk.CTkFrame(self, fg_color="transparent")
        right.pack(side="left", fill="both", expand=True,
                   padx=(6, 14), pady=14)

        # ── Card: Zona Horaria ───────────────────────────────────
        tz_card = ctk.CTkFrame(
            right, fg_color=C["bg_card"], corner_radius=16,
            border_color=C["border"], border_width=1,
        )
        tz_card.pack(fill="x", pady=(0, 8))

        hrow = ctk.CTkFrame(tz_card, fg_color="transparent")
        hrow.pack(fill="x", padx=16, pady=(12, 4))

        ctk.CTkLabel(
            hrow, text="⊕  Zona Horaria",
            font=AppConfig.FONTS["subheading"],
            text_color=C["text_h"],
        ).pack(side="left")

        self._offline_badge = ctk.CTkLabel(
            hrow, text="",
            font=AppConfig.FONTS["small"],
            text_color=C["warning"],
        )
        self._offline_badge.pack(side="right")

        self._tz_combo = ctk.CTkComboBox(
            tz_card, values=["Cargando…"],
            command=self._on_tz_changed,
            fg_color=C["bg_input"],
            border_color=C["border"],
            button_color=C["primary"],
            button_hover_color=C["primary_hover"],
            dropdown_fg_color=C["bg_card"],
            dropdown_hover_color=C["primary_pale"],
            text_color=C["text_b"],
            font=AppConfig.FONTS["body"],
            width=310, height=38,
        )
        self._tz_combo.pack(padx=16, pady=(0, 14))

        # ── Card: Datos CronoLink ────────────────────────────────
        info_card = ctk.CTkFrame(
            right, fg_color=C["bg_card"], corner_radius=16,
            border_color=C["border"], border_width=1,
        )
        info_card.pack(fill="x", pady=(0, 8))

        ctk.CTkLabel(
            info_card, text="◉  Datos CronoLink",
            font=AppConfig.FONTS["subheading"],
            text_color=C["text_h"],
        ).pack(anchor="w", padx=16, pady=(12, 6))

        # Filas de manecillas con colores distintos por manecilla
        self._cdll_rows = {}
        HAND_COLORS = {
            "hour":   C["primary"],
            "minute": C["primary_light"],
            "second": C["secondary"],
        }
        HAND_LABELS = {
            "hour":   "◈  Horas:",
            "minute": "◈  Minutos:",
            "second": "◈  Segundos:",
        }
        for key in ["hour", "minute", "second"]:
            row = ctk.CTkFrame(info_card, fg_color="transparent")
            row.pack(fill="x", padx=16, pady=2)
            ctk.CTkLabel(
                row, text=HAND_LABELS[key],
                font=AppConfig.FONTS["small"],
                text_color=HAND_COLORS[key],
                width=120, anchor="w",
            ).pack(side="left")
            val = ctk.CTkLabel(
                row, text="—",
                font=AppConfig.FONTS["mono"],
                text_color=C["text_b"],
            )
            val.pack(side="left")
            self._cdll_rows[key] = val

        # Separador con gradiente visual
        ctk.CTkFrame(info_card, fg_color=C["border"], height=1).pack(
            fill="x", padx=16, pady=(8, 0))

        # ── Botones de acción IA ─────────────────────────────────
        action_row = ctk.CTkFrame(info_card, fg_color="transparent")
        action_row.pack(fill="x", padx=8, pady=8)

        self._ai_btn = ctk.CTkButton(
            action_row, text="◎  Asistente IA",
            command=self._toggle_ai,
            fg_color=C["secondary_pale"],
            hover_color=C["border"],
            text_color=C["secondary"],
            corner_radius=10,
            border_color=C["secondary"],
            border_width=1,
            font=AppConfig.FONTS["body"],
            height=36,
        )
        self._ai_btn.pack(side="left", padx=(4, 3), fill="x", expand=True)

        ctk.CTkButton(
            action_row, text="✦  Dato IA",
            command=self._fun_fact,
            fg_color=C["primary_pale"],
            hover_color=C["border"],
            text_color=C["primary"],
            corner_radius=10,
            border_color=C["primary"],
            border_width=1,
            font=AppConfig.FONTS["body"],
            height=36,
        ).pack(side="left", padx=(3, 4), fill="x", expand=True)

        # ── Card CDLL ────────────────────────────────────────────
        cdll_card = ctk.CTkFrame(
            right, fg_color=C["bg_card"], corner_radius=16,
            border_color=C["primary_pale"], border_width=1,
        )
        cdll_card.pack(fill="x", pady=(0, 8))

        self._cdll_btn = ctk.CTkButton(
            cdll_card,
            text="◇  Estructura CDLL",
            command=self._open_cdll_window,
            fg_color="transparent",
            hover_color=C["primary_pale"],
            text_color=C["primary_light"],
            anchor="w",
            font=AppConfig.FONTS["body"],
            height=38, corner_radius=0,
        )
        self._cdll_btn.pack(fill="x")

        # ── Panel IA Chat (oculto hasta toggle) ─────────────────
        self._ai_panel = AiChatPanel(right, self._groq)

        self._load_timezones()
        self._load_greeting()

    # ── Zona horaria ─────────────────────────────────────────────

    def _load_timezones(self) -> None:
        def _fetch():
            try:
                data = self._api.get_popular_timezones()
                labels = [f"{tz['emoji']} {tz['label']}" for tz in data]
                self._timezones = [tz["value"] for tz in data]
                default = next(
                    (f"{tz['emoji']} {tz['label']}" for tz in data
                     if tz["value"] == AppConfig.DEFAULT_TIMEZONE),
                    labels[0] if labels else "",
                )
                self.after(0, lambda: self._tz_combo.configure(values=labels))
                self.after(0, lambda: self._tz_combo.set(default))
                self.after(0, lambda: self._offline_badge.configure(text=""))
                self._offline_mode = False
            except Exception as e:
                self._offline_mode = True
                self.after(0, lambda: self._offline_badge.configure(
                    text=f"● Sin backend"))
        threading.Thread(target=_fetch, daemon=True).start()

    def _on_tz_changed(self, selected: str) -> None:
        try:
            idx = list(self._tz_combo.cget("values")).index(selected)
            if 0 <= idx < len(self._timezones):
                self._timezone = self._timezones[idx]
        except (ValueError, IndexError):
            pass

    # ── Funciones IA ─────────────────────────────────────────────

    def _load_greeting(self) -> None:
        def _do():
            try:
                hour = datetime.datetime.now().hour
                greeting = self._groq.get_time_greeting(hour, self._timezone)
                self.after(0, lambda: self._greeting_lbl.configure(
                    text=f"✦ {greeting}"))
            except Exception:
                pass
        threading.Thread(target=_do, daemon=True).start()

    def _fun_fact(self) -> None:
        now = datetime.datetime.now()
        def _do():
            try:
                fact = self._groq.fun_time_fact(now.hour, now.minute)
                self.after(0, lambda: self._show_tooltip(fact))
            except Exception as e:
                self.after(0, lambda: self._show_tooltip(f"Error: {e}"))
        threading.Thread(target=_do, daemon=True).start()

    def _show_tooltip(self, text: str) -> None:
        C = AppConfig.COLORS
        popup = ctk.CTkToplevel(self)
        popup.title("Dato curioso")
        popup.geometry("440x180")
        popup.configure(fg_color=C["bg_card"])
        popup.resizable(False, False)
        popup.grab_set()
        popup.lift()

        ctk.CTkLabel(
            popup, text="✦  Dato curioso del tiempo",
            font=AppConfig.FONTS["subheading"],
            text_color=C["primary"],
        ).pack(pady=(18, 6))

        ctk.CTkLabel(
            popup, text=text,
            font=AppConfig.FONTS["body"],
            text_color=C["text_h"],
            wraplength=390, justify="center",
        ).pack(padx=22, pady=4)

        ctk.CTkButton(
            popup, text="Cerrar",
            command=popup.destroy,
            fg_color=C["primary"], hover_color=C["primary_hover"],
            width=100, height=34, corner_radius=10,
        ).pack(pady=(10, 18))

    def _toggle_ai(self) -> None:
        C = AppConfig.COLORS
        self._ai_visible = not self._ai_visible
        if self._ai_visible:
            self._ai_panel.pack(fill="x", pady=(0, 8))
            self._ai_btn.configure(
                text="◎  Cerrar IA",
                fg_color=C["secondary"],
                text_color="#000000",
                hover_color="#05a0bc",
                border_color=C["secondary"],
            )
        else:
            self._ai_panel.pack_forget()
            self._ai_btn.configure(
                text="◎  Asistente IA",
                fg_color=C["secondary_pale"],
                text_color=C["secondary"],
                hover_color=C["border"],
                border_color=C["secondary"],
            )

    def _open_cdll_window(self) -> None:
        C = AppConfig.COLORS
        popup = ctk.CTkToplevel(self)
        popup.title("Estructura CDLL — CronoLink")
        popup.geometry("720x520")
        popup.configure(fg_color=C["bg"])
        popup.resizable(True, True)
        popup.grab_set()
        popup.lift()

        cdll_panel = CdllPanel(popup)
        cdll_panel.pack(fill="both", expand=True, padx=10, pady=10)

        if not self._offline_mode:
            def _do():
                try:
                    data = self._api.get_structure(self._timezone)
                    cdll_panel.after(0, lambda: cdll_panel.update_structure(data))
                except Exception:
                    pass
            threading.Thread(target=_do, daemon=True).start()

    def _fetch_structure(self) -> None:
        if self._offline_mode:
            return

    # ── Actualización del reloj ───────────────────────────────────

    def update_clock(self) -> None:
        def _do():
            try:
                data = self._api.get_time(self._timezone)
                self._offline_mode = False
                self.after(0, lambda: self._apply(data))
            except Exception:
                self._offline_mode = True
                self.after(0, lambda: self._offline_badge.configure(
                    text="● Sin conexión"))
        threading.Thread(target=_do, daemon=True).start()

    def _apply(self, data: dict) -> None:
        self._clock_canvas.update_angles(
            data.get("hour_angle", 0),
            data.get("minute_angle", 0),
            data.get("second_angle", 0),
        )
        self._time_lbl.configure(text=data.get("display_time", "--:--:--"))
        self._date_lbl.configure(text=data.get("date", "—"))
        self._tz_lbl.configure(text=data.get("timezone_abbr", ""))

        cdll = data.get("cdll_current", {})
        for key, lbl in self._cdll_rows.items():
            val = cdll.get(key, {})
            if val and isinstance(val, dict):
                lbl.configure(
                    text=f"N{val.get('value','?')}  ←{val.get('prev','?')} · {val.get('next','?')}→")

    def get_timezone(self) -> str:
        return self._timezone
