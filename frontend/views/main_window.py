"""
Ventana principal — Hylian Antique.
Header con estética bronce oscuro y barra de acento tricolor.
BUG FIX: C variable accesible en _build_accent_bar.
"""

import tkinter as tk
import customtkinter as ctk
from config import AppConfig
from api_client import ApiClient
from views.clock_tab import ClockTab
from views.world_clock_tab import WorldClockTab
from views.stopwatch_tab import StopwatchTab
from views.timer_tab import TimerTab
from views.alarm_tab import AlarmTab


class MainWindow(ctk.CTk):
    """Ventana raíz. Coordina pestañas y loops de actualización."""

    TABS = [
        ("⧗  Reloj",        "clock"),
        ("⊕  Mundo",        "world"),
        ("◎  Cronómetro",   "stopwatch"),
        ("◷  Temporizador", "timer"),
        ("◉  Alarmas",      "alarms"),
    ]

    def __init__(self) -> None:
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        C = AppConfig.COLORS
        self.title("CronoLink — Hylian Antique · UCC")
        self.geometry(f"{AppConfig.WINDOW_WIDTH}x{AppConfig.WINDOW_HEIGHT}")
        self.minsize(AppConfig.WINDOW_MIN_WIDTH, AppConfig.WINDOW_MIN_HEIGHT)
        self.configure(fg_color=C["bg"])

        self._api = ApiClient()
        self._world_loaded = False

        self._build_header()
        self._build_accent_bar()   # FIX: C ahora es un parámetro local a cada método
        self._build_tabs()
        self._start_loops()
        self.after(0, lambda: self.state('zoomed'))

    def _build_header(self) -> None:
        C = AppConfig.COLORS  # FIX: C definido localmente

        header = ctk.CTkFrame(self, fg_color=C["bg_card"], corner_radius=0, height=68)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        # ── Logo izquierdo ───────────────────────────────────────
        logo_frame = ctk.CTkFrame(header, fg_color="transparent")
        logo_frame.pack(side="left", padx=22, pady=10)

        icon_box = ctk.CTkFrame(
            logo_frame, fg_color=C["primary_pale"],
            corner_radius=10, border_color=C["primary"], border_width=1,
            width=42, height=42,
        )
        icon_box.pack(side="left", padx=(0, 12))
        icon_box.pack_propagate(False)
        ctk.CTkLabel(icon_box, text="⧗",
                     font=("Georgia", 20),
                     text_color=C["primary"]).place(relx=0.5, rely=0.5, anchor="center")

        title_col = ctk.CTkFrame(logo_frame, fg_color="transparent")
        title_col.pack(side="left")
        ctk.CTkLabel(title_col, text="CronoLink",
                     font=("Georgia", 20, "bold"),
                     text_color=C["text_h"]).pack(anchor="w")
        ctk.CTkLabel(title_col, text="Hylian Antique · UCC",
                     font=("Segoe UI", 9),
                     text_color=C["text_s"]).pack(anchor="w")

        # ── Indicadores derechos ─────────────────────────────────
        right_group = ctk.CTkFrame(header, fg_color="transparent")
        right_group.pack(side="right", padx=22)

        self._conn_frame = ctk.CTkFrame(
            right_group, fg_color=C["running_pale"],
            corner_radius=20, border_color=C["running"], border_width=1, height=34,
        )
        self._conn_frame.pack(side="right")
        self._conn_frame.pack_propagate(False)

        self._conn_label = ctk.CTkLabel(
            self._conn_frame, text="●  Conectado",
            font=("Segoe UI", 10, "bold"), text_color=C["running"],
        )
        self._conn_label.pack(padx=14, pady=6)

        ctk.CTkFrame(right_group, fg_color=C["border"],
                     width=1, height=36).pack(side="right", padx=18)

        ctk.CTkLabel(right_group, text="Diseño Patrones · Estructuras",
                     font=("Segoe UI", 9),
                     text_color=C["text_m"]).pack(side="right")

    def _build_accent_bar(self) -> None:
        """Barra de acento debajo del header — bronce · cobre · verde."""
        C = AppConfig.COLORS  # FIX: C definido localmente (era el bug)

        bar_frame = ctk.CTkFrame(self, fg_color=C["border_light"],
                                 corner_radius=0, height=3)
        bar_frame.pack(fill="x", side="top")

        bar = tk.Canvas(bar_frame, height=3, bg=C["border_light"],
                        highlightthickness=0)
        bar.pack(fill="x")
        bar.update_idletasks()

        def draw_gradient(event=None):
            bar.delete("all")
            w = bar.winfo_width()
            if w < 10:
                return
            third = w // 3
            bar.create_rectangle(0, 0, third, 3, fill=C["primary"], outline="")
            bar.create_rectangle(third, 0, third*2, 3, fill=C["copper"], outline="")
            bar.create_rectangle(third*2, 0, w, 3, fill=C["secondary"], outline="")

        bar.bind("<Configure>", draw_gradient)
        bar.after(100, draw_gradient)

    def _build_tabs(self) -> None:
        C = AppConfig.COLORS

        self._tabview = ctk.CTkTabview(
            self,
            fg_color=C["bg"],
            segmented_button_fg_color=C["bg_card"],
            segmented_button_selected_color=C["primary"],
            segmented_button_selected_hover_color=C["primary_hover"],
            segmented_button_unselected_color=C["bg_card"],
            segmented_button_unselected_hover_color=C["primary_pale"],
            text_color=C["text_h"],
            text_color_disabled=C["text_m"],
            corner_radius=14,
            border_width=1,
            border_color=C["border"],
        )
        self._tabview.pack(fill="both", expand=True, padx=10, pady=(8, 0))

        tab_map = {}
        for label, key in self.TABS:
            self._tabview.add(label)
            tab_map[key] = label

        self._clock_view = ClockTab(
            self._tabview.tab(tab_map["clock"]), self._api)
        self._clock_view.pack(fill="both", expand=True)

        self._world_view = WorldClockTab(
            self._tabview.tab(tab_map["world"]), self._api)
        self._world_view.pack(fill="both", expand=True)

        self._stopwatch_view = StopwatchTab(
            self._tabview.tab(tab_map["stopwatch"]))
        self._stopwatch_view.pack(fill="both", expand=True)

        self._timer_view = TimerTab(
            self._tabview.tab(tab_map["timer"]))
        self._timer_view.pack(fill="both", expand=True)

        self._alarm_view = AlarmTab(
            self._tabview.tab(tab_map["alarms"]), self._api,
            show_alarm=self.show_alarm_overlay)
        self._alarm_view.pack(fill="both", expand=True)

        self._tabview.configure(command=self._on_tab_change)

    def show_alarm_overlay(self, alarm: dict, groq, yt_url: str = "",
                           on_snooze=None) -> None:
        from widgets.alarm_panel import AlarmPanel
        panel = AlarmPanel(
            self,
            alarm=alarm,
            groq=groq,
            yt_url=yt_url,
            timezone=self._alarm_view._current_tz,
            on_snooze=on_snooze,
        )
        panel.place(x=0, y=0, relwidth=1, relheight=1)
        panel.lift()

    def _on_tab_change(self) -> None:
        tab_name = self._tabview.get()
        if "Mundo" in tab_name and not self._world_loaded:
            self._world_view.update_world_clocks()
            self._world_loaded = True
        if "Alarmas" in tab_name:
            self._alarm_view.load_alarms()

    def _start_loops(self) -> None:
        self._tick_clock()
        self._tick_world()
        self._tick_alarms()
        self._tick_conn()

    def _tick_clock(self) -> None:
        self._clock_view.update_clock()
        self.after(AppConfig.CLOCK_UPDATE_MS, self._tick_clock)

    def _tick_world(self) -> None:
        if self._world_loaded:
            self._world_view.update_world_clocks()
        self.after(AppConfig.WORLD_CLOCK_UPDATE_MS, self._tick_world)

    def _tick_alarms(self) -> None:
        self._alarm_view.set_timezone(self._clock_view.get_timezone())
        self._alarm_view.check_triggered_alarms()
        self.after(AppConfig.ALARM_CHECK_MS, self._tick_alarms)

    def _tick_conn(self) -> None:
        import threading
        def _check():
            try:
                self._api.get_time()
                self.after(0, lambda: self._update_conn(True))
            except Exception:
                self.after(0, lambda: self._update_conn(False))
        threading.Thread(target=_check, daemon=True).start()
        self.after(10_000, self._tick_conn)

    def _update_conn(self, connected: bool) -> None:
        C = AppConfig.COLORS
        if connected:
            self._conn_label.configure(text="●  Conectado",
                                       text_color=C["running"])
            self._conn_frame.configure(fg_color=C["running_pale"],
                                       border_color=C["running"])
        else:
            self._conn_label.configure(text="○  Sin conexión",
                                       text_color=C["error"])
            self._conn_frame.configure(fg_color=C["error_pale"],
                                       border_color=C["error"])
