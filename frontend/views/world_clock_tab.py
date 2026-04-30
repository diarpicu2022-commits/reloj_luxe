"""
Pestaña de Relojes del Mundo — Hylian Antique con tarjetas en tonos bronce.
"""

import threading
import customtkinter as ctk
from config import AppConfig
from api_client import ApiClient
from widgets import MiniClockCanvas


class WorldClockTab(ctk.CTkFrame):
    """Cuadrícula 4×2 de mini-relojes analógicos con tarjetas de bronce envejecido."""

    COLS = 4
    CITIES = [
        {"city": "Bogotá",     "country": "Colombia",    "timezone": "America/Bogota",   "emoji": "🇨🇴", "accent": "#c8922a"},
        {"city": "Nueva York", "country": "EE.UU.",      "timezone": "America/New_York", "emoji": "🇺🇸", "accent": "#e8c060"},
        {"city": "Londres",    "country": "R. Unido",    "timezone": "Europe/London",    "emoji": "🇬🇧", "accent": "#b87333"},
        {"city": "Tokio",      "country": "Japón",       "timezone": "Asia/Tokyo",       "emoji": "🇯🇵", "accent": "#d4956a"},
        {"city": "París",      "country": "Francia",     "timezone": "Europe/Paris",     "emoji": "🇫🇷", "accent": "#5a8c5a"},
        {"city": "Dubai",      "country": "UAE",         "timezone": "Asia/Dubai",       "emoji": "🇦🇪", "accent": "#e8c060"},
        {"city": "Sídney",     "country": "Australia",   "timezone": "Australia/Sydney", "emoji": "🇦🇺", "accent": "#c8922a"},
        {"city": "Moscú",      "country": "Rusia",       "timezone": "Europe/Moscow",    "emoji": "🇷🇺", "accent": "#b87333"},
    ]

    def __init__(self, parent, api_client: ApiClient, **kwargs) -> None:
        C = AppConfig.COLORS
        super().__init__(parent, fg_color=C["bg"], corner_radius=0, **kwargs)
        self._api = api_client
        self._canvases: dict = {}
        self._labels: dict = {}
        self._build_ui()

    def _build_ui(self) -> None:
        C = AppConfig.COLORS
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(14, 8))
        ctk.CTkLabel(header, text="⊕  Relojes del Mundo",
                     font=AppConfig.FONTS["heading"],
                     text_color=C["text_h"]).pack(side="left")
        ctk.CTkLabel(header, text="Se actualiza cada 30 s",
                     font=AppConfig.FONTS["small"],
                     text_color=C["text_m"]).pack(side="right")

        self._scroll = ctk.CTkScrollableFrame(
            self, fg_color=C["bg"],
            scrollbar_button_color=C["border"])
        self._scroll.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        for col in range(self.COLS):
            self._scroll.columnconfigure(col, weight=1)

        for idx, city in enumerate(self.CITIES):
            self._build_card(idx // self.COLS, idx % self.COLS, city)

    def _build_card(self, row: int, col: int, city: dict) -> None:
        C = AppConfig.COLORS
        tz = city["timezone"]
        accent = city["accent"]

        card = ctk.CTkFrame(self._scroll, fg_color=C["bg_card"],
                            corner_radius=16, border_color=accent, border_width=1)
        card.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")

        card_header = ctk.CTkFrame(card, fg_color="transparent")
        card_header.pack(fill="x", padx=12, pady=(12, 4))
        ctk.CTkLabel(card_header, text=f"{city['emoji']}  {city['city']}",
                     font=AppConfig.FONTS["subheading"],
                     text_color=C["text_h"]).pack(side="left")
        ctk.CTkLabel(card_header, text=city["country"],
                     font=AppConfig.FONTS["small"],
                     text_color=accent).pack(side="right")

        canvas = MiniClockCanvas(card, size=AppConfig.MINI_CLOCK_SIZE)
        canvas.pack(pady=(4, 4))
        self._canvases[tz] = canvas

        ctk.CTkFrame(card, fg_color=accent, height=2,
                     corner_radius=1).pack(fill="x", padx=12, pady=(2, 4))

        time_lbl = ctk.CTkLabel(card, text="--:--",
                                font=("Consolas", 20, "bold"),
                                text_color=accent)
        time_lbl.pack(pady=(0, 6))

        date_lbl = ctk.CTkLabel(card, text="—",
                                font=AppConfig.FONTS["small"],
                                text_color=C["text_s"])
        date_lbl.pack(pady=(0, 12))
        self._labels[tz] = (time_lbl, date_lbl)

    def update_world_clocks(self) -> None:
        def _fetch():
            try:
                all_data = self._api.get_world_clocks()
                for d in all_data:
                    tz = d.get("timezone")
                    canvas = self._canvases.get(tz)
                    labels = self._labels.get(tz)
                    if canvas and labels:
                        time_lbl, date_lbl = labels
                        self.after(0, lambda c=canvas, data=d: c.update_angles(
                            data.get("hour_angle", 0),
                            data.get("minute_angle", 0),
                            data.get("second_angle", 0)))
                        self.after(0, lambda l=time_lbl, data=d: l.configure(
                            text=data.get("display_time", "--:--")))
                        self.after(0, lambda l=date_lbl, data=d: l.configure(
                            text=data.get("date", "—")))
            except Exception as e:
                print(f"[WORLD-CLOCK] Error: {e}")
        threading.Thread(target=_fetch, daemon=True).start()
