"""
Pestaña de Alarmas — BUG FIXED: yt_btn y add_btn en columnas distintas.
NUEVAS FUNCIONES: Sugerencia de nombre IA, análisis del día, AM/PM, YouTube por alarma, voz IA.
"""

import threading
import platform
import webbrowser
import urllib.parse
import pyttsx3
import requests
from datetime import datetime
import customtkinter as ctk
from config import AppConfig
from api_client import ApiClient
from groq_service import GroqService
from .youtube_search_window import YouTubeSearchWindow


class AlarmTab(ctk.CTkFrame):
    """Gestión de alarmas con IA integrada."""

    def __init__(self, parent, api_client: ApiClient, show_alarm=None, **kwargs) -> None:
        C = AppConfig.COLORS
        super().__init__(parent, fg_color=C["bg"], corner_radius=0, **kwargs)
        self._api = api_client
        self._groq = GroqService()
        self._current_tz = AppConfig.DEFAULT_TIMEZONE
        self._creating = False
        self._alarms_cache: list = []
        self._fired_cache: dict = {}   # alarm_id → (hour, minute) ya disparado
        self._show_alarm = show_alarm  # callback de MainWindow para overlay
        self._build_ui()

    def _build_ui(self) -> None:
        C = AppConfig.COLORS

        # ── Formulario nueva alarma ───────────────────────────────
        form = ctk.CTkFrame(self, fg_color=C["bg_card"], corner_radius=16,
                            border_color=C["border"], border_width=1)
        form.pack(fill="x", padx=18, pady=(14, 8))

        ctk.CTkLabel(form, text="🔔  Nueva Alarma",
                     font=AppConfig.FONTS["heading"],
                     text_color=C["primary"]).pack(anchor="w", padx=18, pady=(12, 8))

        fields_row = ctk.CTkFrame(form, fg_color="transparent")
        fields_row.pack(fill="x", padx=18, pady=(0, 12))

        entry_style = dict(fg_color=C["bg_input"], border_color=C["border"],
                           text_color=C["text_b"],
                           font=("Consolas", 22, "bold"), justify="center")

        # Hora (columna 0)
        ctk.CTkLabel(fields_row, text="Hora", font=AppConfig.FONTS["small"],
                     text_color=C["text_s"]).grid(row=0, column=0, sticky="w", padx=4)
        self._hour_var = ctk.StringVar(value="08")
        ctk.CTkEntry(fields_row, textvariable=self._hour_var,
                     width=72, height=42, **entry_style).grid(row=1, column=0, padx=4)

        # ":" (columna 1)
        ctk.CTkLabel(fields_row, text=":", font=("Segoe UI", 20, "bold"),
                     text_color=C["primary"]).grid(row=1, column=1, padx=2)

        # Minuto (columna 2)
        ctk.CTkLabel(fields_row, text="Minuto", font=AppConfig.FONTS["small"],
                     text_color=C["text_s"]).grid(row=0, column=2, sticky="w", padx=4)
        self._min_var = ctk.StringVar(value="00")
        ctk.CTkEntry(fields_row, textvariable=self._min_var,
                     width=72, height=42, **entry_style).grid(row=1, column=2, padx=4)

        # AM/PM (columna 3)
        ctk.CTkLabel(fields_row, text="AM/PM", font=AppConfig.FONTS["small"],
                     text_color=C["text_s"]).grid(row=0, column=3, sticky="w", padx=4)
        self._ampm_var = ctk.StringVar(value="AM")
        ctk.CTkComboBox(fields_row, values=["AM", "PM"],
                         variable=self._ampm_var,
                         fg_color=C["bg_input"], border_color=C["border"],
                         button_color=C["primary"], button_hover_color=C["primary_hover"],
                         text_color=C["text_b"], font=("Consolas", 16),
                         width=70, height=42).grid(row=1, column=3, padx=4)

        # Nombre (columna 4)
        ctk.CTkLabel(fields_row, text="Nombre", font=AppConfig.FONTS["small"],
                     text_color=C["text_s"]).grid(row=0, column=4, sticky="w", padx=4)
        self._label_var = ctk.StringVar()
        ctk.CTkEntry(fields_row, textvariable=self._label_var,
                     placeholder_text="Ej: Clase de Estructuras",
                     fg_color=C["bg_input"], border_color=C["border"],
                     text_color=C["text_b"], font=AppConfig.FONTS["body"],
                     width=175, height=42).grid(row=1, column=4, padx=4)

        # 🤖 Sugerir nombre con IA  (columna 5) ← FIX: columna separada
        ctk.CTkLabel(fields_row, text="IA", font=AppConfig.FONTS["small"],
                     text_color=C["ai"]).grid(row=0, column=5, sticky="w", padx=4)
        self._suggest_btn = ctk.CTkButton(
            fields_row, text="🤖",
            command=self._suggest_name,
            fg_color=C["ai_pale"], hover_color=C["border"],
            text_color=C["ai"], corner_radius=8,
            font=("Segoe UI", 16), width=46, height=42,
        )
        self._suggest_btn.grid(row=1, column=5, padx=4)

        # 🎵 YouTube (columna 6) - Botón para buscar
        ctk.CTkLabel(fields_row, text="🎵 YT", font=AppConfig.FONTS["small"],
                     text_color=C["secondary"]).grid(row=0, column=6, sticky="w", padx=4)
        self._yt_var = ctk.StringVar()
        self._yt_btn = ctk.CTkButton(
            fields_row, text="🎵  Buscar",
            command=self._open_yt_search,
            fg_color=C["secondary_pale"], hover_color=C["border"],
            text_color=C["secondary"], corner_radius=8,
            font=("Segoe UI", 13), width=90, height=42,
        )
        self._yt_btn.grid(row=1, column=6, padx=4)

        # ＋ Agregar  (columna 7)
        ctk.CTkLabel(fields_row, text="", font=AppConfig.FONTS["small"]).grid(row=0, column=7, padx=4)
        self._add_btn = ctk.CTkButton(
            fields_row, text="＋ Agregar",
            command=self._create,
            fg_color=C["primary"], hover_color=C["primary_hover"],
            text_color="#ffffff", corner_radius=10,
            font=AppConfig.FONTS["subheading"], height=42, width=115,
        )
        self._add_btn.grid(row=1, column=7, padx=(8, 0))

        # ── Botón "Análisis del día" ─────────────────────────────
        analysis_row = ctk.CTkFrame(form, fg_color="transparent")
        analysis_row.pack(fill="x", padx=18, pady=(0, 12))

        self._analysis_btn = ctk.CTkButton(
            analysis_row, text="📊  Análisis de mi día con IA",
            command=self._analyze_day,
            fg_color=C["ai_pale"], hover_color=C["border"],
            text_color=C["ai"], corner_radius=10,
            font=AppConfig.FONTS["body"], height=32,
        )
        self._analysis_btn.pack(side="left")

        # Estado / notificaciones
        self._status = ctk.CTkLabel(self, text="",
                                    font=AppConfig.FONTS["body"],
                                    text_color=C["text_s"])
        self._status.pack(anchor="w", padx=22)

        # ── Lista de alarmas ─────────────────────────────────────
        list_card = ctk.CTkFrame(self, fg_color=C["bg_card"], corner_radius=16,
                                 border_color=C["border"], border_width=1)
        list_card.pack(fill="both", expand=True, padx=18, pady=(4, 14))

        ctk.CTkLabel(list_card, text="Alarmas guardadas",
                     font=AppConfig.FONTS["subheading"],
                     text_color=C["text_s"]).pack(anchor="w", padx=18, pady=(12, 6))

        self._alarm_scroll = ctk.CTkScrollableFrame(
            list_card, fg_color="transparent",
            scrollbar_button_color=AppConfig.COLORS["border"])
        self._alarm_scroll.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        ctk.CTkLabel(self._alarm_scroll, text="No hay alarmas configuradas",
                     font=AppConfig.FONTS["body"],
                     text_color=AppConfig.COLORS["text_m"]).pack(pady=24)

    # ── Acciones ─────────────────────────────────────────────────

    def load_alarms(self) -> None:
        def _f():
            try:
                alarms = self._api.get_alarms()
                self._alarms_cache = alarms
                self.after(0, lambda: self._render(alarms))
            except Exception as e:
                self.after(0, lambda: self._show(f"Error: {e}", True))
        threading.Thread(target=_f, daemon=True).start()

    def _create(self) -> None:
        if self._creating:
            return
        
        # Validar hora (1-12)
        try:
            h_str = self._hour_var.get().strip()
            h = int(h_str)
            if h < 1 or h > 12:
                self._show("Hora debe ser 1-12", True)
                return
        except ValueError:
            self._show("Hora inválida (1-12)", True)
            return
        
        # Validar minuto
        try:
            m = int(self._min_var.get())
            if m < 0 or m > 59:
                self._show("Minuto debe ser 0-59", True)
                return
        except ValueError:
            self._show("Minuto inválido (0-59)", True)
            return
        
        # Convertir a formato 24h
        ampm = self._ampm_var.get()
        if ampm == "AM":
            if h == 12:
                h = 0
        else:  # PM
            if h != 12:
                h += 12
        
        label = self._label_var.get().strip() or "Alarma"
        yt_query = self._yt_var.get().strip()
        self._creating = True
        self._add_btn.configure(state="disabled", text="Agregando…")

        def _f():
            try:
                # Si hay consulta de YouTube, buscar video
                yt_url = None
                if yt_query:
                    api_key = AppConfig.YOUTUBE_API_KEY
                    if api_key:
                        try:
                            query = urllib.parse.quote(yt_query)
                            r = requests.get(
                                f"https://www.googleapis.com/youtube/v3/search?part=snippet&q={query}&type=video&maxResults=1&key={api_key}",
                                timeout=5
                            )
                            data = r.json()
                            if data.get('items'):
                                video_id = data['items'][0]['id']['videoId']
                                yt_url = f"https://www.youtube.com/watch?v={video_id}"
                        except Exception:
                            yt_url = yt_query  # Usar tal cual si falla
                
                self._api.create_alarm(h, m, label, self._current_tz, yt_url)
                alarms = self._api.get_alarms()
                self._alarms_cache = alarms
                self.after(0, lambda: self._render(alarms))
                self.after(0, lambda: self._show(f"✓ Alarma '{label}' creada"))
                self.after(0, lambda: self._label_var.set(""))
                self.after(0, lambda: self._yt_var.set(""))
            except Exception as e:
                self.after(0, lambda: self._show(f"Error: {e}", True))
            finally:
                self.after(0, lambda: self._add_btn.configure(state="normal", text="＋ Agregar"))
                self._creating = False
        threading.Thread(target=_f, daemon=True).start()

    def _suggest_name(self) -> None:
        """Sugiere un nombre de alarma con IA."""
        try:
            h, m = int(self._hour_var.get()), int(self._min_var.get())
        except ValueError:
            h, m = 8, 0
        self._suggest_btn.configure(state="disabled", text="…")

        def _f():
            try:
                name = self._groq.suggest_alarm_label(h, m)
                self.after(0, lambda: self._label_var.set(name))
                self.after(0, lambda: self._show(f"🤖 IA sugirió: {name}"))
            except Exception:
                self.after(0, lambda: self._show("Error al sugerir nombre", True))
            finally:
                self.after(0, lambda: self._suggest_btn.configure(state="normal", text="🤖"))
        threading.Thread(target=_f, daemon=True).start()

    def _open_youtube(self) -> None:
        """Abre YouTube con música de despertar según la hora configurada."""
        try:
            h = int(self._hour_var.get())
        except ValueError:
            h = 8
        mood = "energetic morning" if h < 10 else "relaxing lofi"
        query = urllib.parse.quote(f"{mood} alarm music wake up")
        url = f"https://www.youtube.com/results?search_query={query}"
        webbrowser.open(url)
        self._show("🎵 YouTube abierto en el navegador")

    def _analyze_day(self) -> None:
        """Analiza el día del usuario con IA."""
        self._analysis_btn.configure(state="disabled", text="📊  Analizando…")

        def _f():
            try:
                result = self._groq.analyze_day(self._alarms_cache)
                self.after(0, lambda: self._show_analysis(result))
            except Exception as e:
                self.after(0, lambda: self._show(f"Error: {e}", True))
            finally:
                self.after(0, lambda: self._analysis_btn.configure(
                    state="normal", text="📊  Análisis de mi día con IA"))
        threading.Thread(target=_f, daemon=True).start()

    def _show_analysis(self, text: str) -> None:
        C = AppConfig.COLORS
        popup = ctk.CTkToplevel(self)
        popup.title("Análisis del día")
        popup.geometry("460x200")
        popup.configure(fg_color=C["bg_card"])
        popup.resizable(False, False)
        popup.grab_set()
        popup.lift()

        ctk.CTkLabel(popup, text="📊  Análisis de tu día — IA",
                     font=AppConfig.FONTS["subheading"],
                     text_color=C["ai"]).pack(pady=(18, 6))
        ctk.CTkLabel(popup, text=text, font=AppConfig.FONTS["body"],
                     text_color=C["text_h"], wraplength=410,
                     justify="center").pack(padx=20, pady=6)
        ctk.CTkButton(popup, text="Cerrar", command=popup.destroy,
                      fg_color=C["ai"], hover_color="#18b2d4",
                      text_color="#000000", width=90, height=32,
                      corner_radius=8).pack(pady=(8, 18))

    def _toggle(self, alarm_id: int) -> None:
        def _f():
            try:
                self._api.toggle_alarm(alarm_id)
                self.after(0, self.load_alarms)
            except Exception:
                pass
        threading.Thread(target=_f, daemon=True).start()

    def _delete(self, alarm_id: int) -> None:
        def _f():
            try:
                self._api.delete_alarm(alarm_id)
                self._alarms_cache = [a for a in self._alarms_cache
                                       if a["id"] != alarm_id]
                self.after(0, lambda: self._render(self._alarms_cache))
                self.after(0, lambda: self._show("Alarma eliminada"))
            except Exception:
                pass
        threading.Thread(target=_f, daemon=True).start()

    def _render(self, alarms: list) -> None:
        for w in self._alarm_scroll.winfo_children():
            w.destroy()
        C = AppConfig.COLORS

        if not alarms:
            ctk.CTkLabel(self._alarm_scroll, text="No hay alarmas configuradas",
                         font=AppConfig.FONTS["body"],
                         text_color=C["text_m"]).pack(pady=24)
            return

        for alarm in alarms:
            active = alarm["active"]
            bg = C["primary_pale"] if active else C["bg"]
            card = ctk.CTkFrame(self._alarm_scroll, fg_color=bg, corner_radius=10)
            card.pack(fill="x", pady=4, padx=2)

            # Hora con AM/PM en Consolas grande
            hour_12 = alarm["hour"] % 12 or 12
            period = "AM" if alarm["hour"] < 12 else "PM"
            ctk.CTkLabel(
                card, text=f"{hour_12:02d}:{alarm['minute']:02d} {period}",
                font=AppConfig.FONTS["alarm_time"],
                text_color=C["primary"] if active else C["text_m"],
            ).pack(side="left", padx=(16, 12), pady=10)

            info = ctk.CTkFrame(card, fg_color="transparent")
            info.pack(side="left", fill="y", pady=10)
            ctk.CTkLabel(info, text=alarm["label"], font=AppConfig.FONTS["subheading"],
                         text_color=C["text_h"]).pack(anchor="w")
            ctk.CTkLabel(info, text="● Activa" if active else "○ Inactiva",
                         font=AppConfig.FONTS["small"],
                         text_color=C["running"] if active else C["text_m"]).pack(anchor="w")

            aid = alarm["id"]
            btns = ctk.CTkFrame(card, fg_color="transparent")
            btns.pack(side="right", padx=12, pady=10)

            ctk.CTkButton(btns, text="● ON" if active else "○ OFF",
                          command=lambda i=aid: self._toggle(i),
                          fg_color=C["running"] if active else C["border"],
                          hover_color="#16a34a" if active else C["primary_pale"],
                          text_color="#ffffff" if active else C["text_s"],
                          corner_radius=8, font=AppConfig.FONTS["small"],
                          width=80, height=32).pack(side="left", padx=4)

            ctk.CTkButton(btns, text="✕",
                          command=lambda i=aid: self._delete(i),
                          fg_color=C["secondary_pale"], hover_color="#4a2035",
                          text_color=C["secondary"],
                          corner_radius=8, font=AppConfig.FONTS["subheading"],
                          width=40, height=32).pack(side="left")

    def check_triggered_alarms(self) -> None:
        def _f():
            try:
                triggered = self._api.check_alarms(self._current_tz)
                for alarm in triggered:
                    aid = alarm["id"]
                    key = (alarm["hour"], alarm["minute"])
                    if self._fired_cache.get(aid) != key:
                        self._fired_cache[aid] = key
                        self.after(0, lambda a=alarm: self._fire(a))
            except Exception:
                pass
        threading.Thread(target=_f, daemon=True).start()

    def _open_yt_search(self) -> None:
        """Abre ventana con búsqueda de YouTube y carátulas."""
        def _callback(url, title):
            self._yt_var.set(url)
            self._show(f"🎵 Seleccionado: {title[:30]}...")
        
        YouTubeSearchWindow(self, callback=_callback)
    
    def _select_yt_video(self, video_id: str, title: str, popup: ctk.CTkToplevel) -> None:
        """Selecciona un video y cierra la ventana."""
        url = f"https://www.youtube.com/watch?v={video_id}"
        self._yt_var.set(url)
        self._show(f"🎵 Seleccionado: {title[:30]}...")
        popup.destroy()
    
    def _fire(self, alarm: dict) -> None:
        label = alarm.get('label', 'Alarma')
        self._show(f"🔔 ¡Alarma! {label}")
        yt_url = alarm.get('youtube_url') or ''
        if self._show_alarm:
            self._show_alarm(
                alarm=alarm,
                groq=self._groq,
                yt_url=yt_url,
                on_snooze=lambda: self._snooze_alarm(alarm),
            )
        else:
            try:
                if platform.system() == "Windows":
                    import winsound
                    winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
            except Exception:
                self.bell()

    def _snooze_alarm(self, alarm: dict) -> None:
        """Reprograma la alarma para sonar en 5 minutos."""
        self._fired_cache.pop(alarm["id"], None)
        self.after(300_000, lambda a=alarm: self._fire(a))
        self._show("⏰ Snooze: sonará en 5 min")

    def _show(self, msg: str, error: bool = False) -> None:
        C = AppConfig.COLORS
        self._status.configure(text=msg,
                               text_color=C["error"] if error else C["ai"])
        self.after(5000, lambda: self._status.configure(text=""))

    def set_timezone(self, tz: str) -> None:
        self._current_tz = tz
