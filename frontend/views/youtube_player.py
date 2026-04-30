"""
Ventana de alarma: audio YouTube sin VLC (yt-dlp + Windows MCI),
animaciones canvas, voz IA en español y snooze.

Opciones de audio (prioridad automática):
  1. python-vlc + VLC instalado → video embebido
  2. yt-dlp instalado           → audio en background (Windows MCI, sin ventana extra)
  3. Sin ninguno                → abre en navegador como último recurso
"""
import math
import os
import random
import tempfile
import threading
import customtkinter as ctk
import tkinter as tk
from datetime import datetime
from config import AppConfig

try:
    import vlc as _vlc
    _VLC_OK = True
except Exception:
    _VLC_OK = False

try:
    import yt_dlp as _yt_dlp
    _YTDLP_OK = True
except ImportError:
    _YTDLP_OK = False

try:
    import pygame as _pygame
    _pygame.mixer.init()
    _PYGAME_OK = True
except Exception:
    _PYGAME_OK = False


class YouTubePlayer(ctk.CTkToplevel):
    """Ventana de alarma: video/audio YouTube, animaciones, voz IA y snooze."""

    def __init__(self, parent, video_url: str = "", alarm_label: str = "",
                 alarm: dict = None, groq=None, timezone: str = "America/Bogota",
                 on_snooze=None):
        super().__init__(parent)
        C = AppConfig.COLORS

        self._label      = alarm_label or "Alarma"
        self._alarm      = alarm or {}
        self._groq       = groq
        self._tz         = timezone
        self._on_snooze  = on_snooze
        self._video_url  = video_url
        self._animating  = True
        self._beat       = 0
        self._vlc_player = None
        self._temp_audio = None
        self._playing    = False
        self._has_video  = bool(
            video_url and ("youtube.com/watch" in video_url or "youtu.be/" in video_url)
        )

        # Modo de reproducción
        if self._has_video and _VLC_OK:
            self._mode = "vlc"
            win_h, self._canvas_h = 700, 130
        elif self._has_video and _YTDLP_OK:
            self._mode = "audio"
            win_h, self._canvas_h = 580, 155
        elif self._has_video:
            self._mode = "browser"
            win_h, self._canvas_h = 540, 185
        else:
            self._mode = "none"
            win_h, self._canvas_h = 540, 185

        self.title(f"🔔  {self._label}")
        self.geometry(f"560x{win_h}")
        self.minsize(560, win_h)
        self.configure(fg_color=C["bg"])
        self.resizable(False, False)
        self.attributes("-topmost", True)
        self.lift()
        self.focus_force()
        self.protocol("WM_DELETE_WINDOW", self._stop_all)

        self._build_ui()
        self._load_ai_and_speak()
        self._animate()
        self._tick_time()

        if self._mode == "vlc":
            self.after(800, self._start_vlc)
        elif self._mode == "audio":
            self.after(300, self._start_ytdlp_audio)
        elif self._mode == "browser":
            import webbrowser
            threading.Thread(target=lambda: webbrowser.open(video_url), daemon=True).start()
            self._set_media_status("▶  Reproduciendo en navegador")

        self.after(600_000, self._safe_destroy)

    # ── UI ───────────────────────────────────────────────────────

    def _build_ui(self) -> None:
        C = AppConfig.COLORS

        self._canvas = tk.Canvas(
            self, bg=C["bg"], highlightthickness=0, height=self._canvas_h
        )
        self._canvas.pack(fill="x")

        self._time_lbl = ctk.CTkLabel(
            self, text=datetime.now().strftime("%H:%M:%S"),
            font=("Consolas", 28, "bold"), text_color=C["primary"],
        )
        self._time_lbl.pack(pady=(0, 0))

        ctk.CTkLabel(
            self, text=f"🔔  {self._label}",
            font=AppConfig.FONTS["heading"], text_color=C["text_h"],
        ).pack(pady=(2, 4))

        # Sección de media
        if self._mode == "vlc":
            vcard = ctk.CTkFrame(
                self, fg_color="#000000", corner_radius=8,
                border_color=C["primary"], border_width=1,
            )
            vcard.pack(fill="x", padx=18, pady=(2, 4))
            vcard.pack_propagate(False)
            vcard.configure(height=232)

            self._video_frame = tk.Frame(vcard, bg="#000000")
            self._video_frame.place(x=0, y=0, relwidth=1, height=210)

            self._media_lbl = ctk.CTkLabel(
                vcard, text="⏳  Iniciando reproductor...",
                font=AppConfig.FONTS["small"], text_color=C["text_s"],
                fg_color="transparent",
            )
            self._media_lbl.place(relx=0.5, rely=0.93, anchor="center")

        elif self._mode in ("audio", "browser"):
            mcard = ctk.CTkFrame(
                self, fg_color=C["primary_pale"], corner_radius=8,
                border_color=C["primary"], border_width=1,
            )
            mcard.pack(fill="x", padx=18, pady=(2, 4))

            ctk.CTkLabel(
                mcard, text="🎵", font=("Segoe UI Emoji", 28),
                fg_color="transparent",
            ).pack(side="left", padx=14, pady=12)

            self._media_lbl = ctk.CTkLabel(
                mcard,
                text="⏳  Conectando con YouTube..." if self._mode == "audio"
                     else "⏳  Abriendo en navegador...",
                font=AppConfig.FONTS["body"], text_color=C["text_b"],
                fg_color="transparent",
            )
            self._media_lbl.pack(side="left", padx=4, pady=12, fill="x", expand=True)

        # Card IA
        ai_card = ctk.CTkFrame(
            self, fg_color=C["ai_pale"], corner_radius=10,
            border_color=C["ai"], border_width=1,
        )
        ai_card.pack(fill="x", padx=18, pady=(2, 4))

        ctk.CTkLabel(
            ai_card, text="🤖  CronoLink IA",
            font=AppConfig.FONTS["small"], text_color=C["ai"],
        ).pack(anchor="w", padx=10, pady=(6, 1))

        self._fact_lbl = ctk.CTkLabel(
            ai_card, text="✨  Cargando dato curioso...",
            font=AppConfig.FONTS["body"], text_color=C["text_b"],
            wraplength=490, justify="left",
        )
        self._fact_lbl.pack(fill="x", padx=10, pady=(0, 2))

        self._advice_lbl = ctk.CTkLabel(
            ai_card, text="💡  Cargando recomendación...",
            font=AppConfig.FONTS["body"], text_color=C["ai"],
            wraplength=490, justify="left",
        )
        self._advice_lbl.pack(fill="x", padx=10, pady=(0, 8))

        # Botones
        btn_row = ctk.CTkFrame(self, fg_color="transparent")
        btn_row.pack(pady=(6, 10))

        ctk.CTkButton(
            btn_row, text="⏰  +5 min", command=self._snooze,
            fg_color=C["primary_pale"], hover_color=C["border"],
            text_color=C["primary"], corner_radius=10,
            border_color=C["primary"], border_width=1,
            font=AppConfig.FONTS["subheading"], width=148, height=44,
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            btn_row, text="⏹  Detener", command=self._stop_all,
            fg_color=C["error"], hover_color="#a03020",
            text_color="#ffffff", corner_radius=10,
            font=AppConfig.FONTS["subheading"], width=148, height=44,
        ).pack(side="left", padx=6)

        if self._has_video:
            ctk.CTkButton(
                btn_row, text="🌐",
                command=lambda: __import__('webbrowser').open(self._video_url),
                fg_color=C["secondary_pale"], hover_color=C["border"],
                text_color=C["secondary"], corner_radius=10,
                border_color=C["secondary"], border_width=1,
                font=AppConfig.FONTS["body"], width=50, height=44,
            ).pack(side="left", padx=6)

    # ── Estado ───────────────────────────────────────────────────

    def _set_media_status(self, text: str):
        try:
            self._media_lbl.configure(text=text)
        except Exception:
            pass

    def _set_vlc_status(self, text: str):
        self._set_media_status(text)

    # ── VLC (video embebido) ─────────────────────────────────────

    def _start_vlc(self):
        try:
            video_id = self._extract_video_id(self._video_url)
            if not video_id:
                raise ValueError("ID de video no encontrado")
            instance = _vlc.Instance("--no-video-title-show", "--quiet", "--no-xlib")
            self._vlc_player = instance.media_player_new()
            self._vlc_player.set_hwnd(self._video_frame.winfo_id())
            media = instance.media_new(f"https://www.youtube.com/watch?v={video_id}")
            self._vlc_player.set_media(media)
            self._vlc_player.play()
            self._set_media_status("▶  Reproduciendo")
        except Exception as e:
            print(f"[VLC] {e}")
            import webbrowser
            webbrowser.open(self._video_url)
            self._set_media_status("▶  Abierto en navegador (error VLC)")

    # ── yt-dlp + MCI (audio sin ventana extra) ───────────────────

    def _start_ytdlp_audio(self):
        """Extrae URL de audio con yt-dlp y la reproduce via Windows MCI (sin descarga)."""
        self._set_media_status("⏳  Conectando con YouTube...")

        def _do():
            try:
                video_id = self._extract_video_id(self._video_url)
                if not video_id:
                    raise ValueError("ID de video no encontrado")

                # Obtener URL directa sin descargar
                ydl_opts = {
                    'format':      'bestaudio[ext=m4a]/bestaudio[ext=webm]/bestaudio',
                    'quiet':       True,
                    'no_warnings': True,
                }
                with _yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(
                        f"https://www.youtube.com/watch?v={video_id}",
                        download=False
                    )

                direct_url = info.get('url', '')
                if not direct_url:
                    for fmt in info.get('formats', []):
                        if fmt.get('acodec') not in (None, 'none') and fmt.get('url'):
                            direct_url = fmt['url']
                            break

                if not direct_url:
                    raise ValueError("URL de audio no obtenida")

                self._playing = True

                # Intento 1: pygame (si disponible)
                if _PYGAME_OK:
                    try:
                        # pygame puede abrir URLs de red si SDL_mixer soporta streaming
                        _pygame.mixer.music.load(direct_url)
                        _pygame.mixer.music.play(-1)
                        self.after(0, lambda: self._set_media_status("▶  Reproduciendo"))
                        return
                    except Exception:
                        pass

                # Intento 2: Windows MCI streaming (sin descarga, sin ventana)
                if os.name == 'nt' and self._mci_play(direct_url):
                    self.after(0, lambda: self._set_media_status("▶  Reproduciendo"))
                    return

                # Intento 3: Descargar y reproducir
                self.after(0, lambda: self._set_media_status("⏳  Descargando canción..."))
                self._download_and_play(video_id)

            except Exception as e:
                print(f"[yt-dlp] {e}")
                try:
                    video_id = self._extract_video_id(self._video_url)
                    self._download_and_play(video_id)
                except Exception:
                    import webbrowser
                    webbrowser.open(self._video_url)
                    self.after(0, lambda: self._set_media_status("▶  Abierto en navegador"))

        threading.Thread(target=_do, daemon=True).start()

    def _mci_play(self, resource: str) -> bool:
        """Abre y reproduce un recurso con Windows MCI. Retorna True si exitoso."""
        try:
            import ctypes
            winmm  = ctypes.windll.winmm
            alias  = "cronolink_alarm"
            winmm.mciSendStringW(f"close {alias}", None, 0, None)
            result = winmm.mciSendStringW(f'open "{resource}" alias {alias}', None, 0, None)
            if result == 0:
                winmm.mciSendStringW(f"play {alias} repeat", None, 0, None)
                return True
        except Exception as e:
            print(f"[MCI] {e}")
        return False

    def _download_and_play(self, video_id: str):
        """Fallback: descarga el audio y lo reproduce."""
        tmp_dir  = tempfile.mkdtemp(prefix="alarm_")
        tmp_base = os.path.join(tmp_dir, "audio")
        ydl_opts = {
            'format':      'bestaudio[ext=m4a]/bestaudio[ext=webm]/bestaudio',
            'outtmpl':     tmp_base + '.%(ext)s',
            'quiet':       True,
            'no_warnings': True,
        }
        with _yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info     = ydl.extract_info(
                f"https://www.youtube.com/watch?v={video_id}", download=True
            )
            ext      = info.get('ext', 'webm')
            filename = f"{tmp_base}.{ext}"

        if not os.path.exists(filename):
            for f in os.listdir(tmp_dir):
                filename = os.path.join(tmp_dir, f)
                break

        if not os.path.exists(filename):
            raise FileNotFoundError("Audio no descargado")

        self._temp_audio = filename

        if _PYGAME_OK:
            try:
                _pygame.mixer.music.load(filename)
                _pygame.mixer.music.play(-1)
                self.after(0, lambda: self._set_media_status("▶  Reproduciendo"))
                return
            except Exception:
                pass

        if os.name == 'nt' and self._mci_play(filename):
            self.after(0, lambda: self._set_media_status("▶  Reproduciendo"))
            return

        if os.name == 'nt':
            os.startfile(filename)
            self.after(0, lambda: self._set_media_status("▶  Reproduciendo (app externa)"))
        else:
            import webbrowser
            webbrowser.open(self._video_url)
            self.after(0, lambda: self._set_media_status("▶  Abierto en navegador"))

    # ── Extractor de ID ──────────────────────────────────────────

    @staticmethod
    def _extract_video_id(url: str) -> str:
        if "youtube.com/watch?v=" in url:
            return url.split("v=")[1].split("&")[0]
        if "youtu.be/" in url:
            return url.split("youtu.be/")[1].split("?")[0]
        if len(url) == 11:
            return url
        return ""

    # ── Animaciones ──────────────────────────────────────────────

    def _animate(self):
        if not self._animating:
            return
        try:
            self._canvas.delete("all")
            C   = AppConfig.COLORS
            cw  = self._canvas.winfo_width()  or 560
            ch  = self._canvas.winfo_height() or self._canvas_h
            cx, cy = cw // 2, ch // 2
            t      = self._beat
            max_r  = min(cx, cy) - 6

            ring_cols = [C["primary"], C["secondary"], C["ai"], C["copper"], C["primary_light"]]
            for i in range(5):
                phase = (t * 2 + i * 12) % 60
                r = min(14 + phase * (max_r / 32), max_r)
                w = max(1, int(3 * (1 - phase / 60)))
                self._canvas.create_oval(cx-r, cy-r, cx+r, cy+r, outline=ring_cols[i], width=w)

            bx = cx + int(11 * math.sin(t * 0.14))
            by = cy + int(3  * math.sin(t * 0.28))
            self._canvas.create_text(bx, by, text="🔔", font=("Segoe UI Emoji", 26))

            random.seed(t // 3)
            for _ in range(9):
                sx = cx + random.randint(-cx + 10, cx - 10)
                sy = cy + random.randint(-cy + 6,  cy - 6)
                sr = random.randint(2, 5)
                col = random.choice([C["primary"], C["primary_light"], C["copper"], C["ai"]])
                self._canvas.create_oval(sx-sr, sy-sr, sx+sr, sy+sr, fill=col, outline="")

            for d in range(5):
                dx = cx - 40 + d * 20 + int(6 * math.sin(t * 0.1 + d * 0.8))
                dy = ch - 12
                active = (t // 4 + d) % 5 == 0
                self._canvas.create_oval(
                    dx-5, dy-5, dx+5, dy+5,
                    fill=C["primary"] if active else C["border"], outline=""
                )

            self._beat += 1
            self.after(50, self._animate)
        except Exception:
            pass

    def _tick_time(self):
        try:
            self._time_lbl.configure(text=datetime.now().strftime("%H:%M:%S"))
            self.after(1000, self._tick_time)
        except Exception:
            pass

    # ── IA + Voz ─────────────────────────────────────────────────

    def _load_ai_and_speak(self):
        alarm   = self._alarm
        hour    = alarm.get("hour",   datetime.now().hour)
        minute  = alarm.get("minute", datetime.now().minute)
        label   = self._label
        groq    = self._groq
        hour_12 = hour % 12 or 12

        # Período en español
        if   hour <  6: periodo = "de la madrugada"
        elif hour < 12: periodo = "de la mañana"
        elif hour < 14: periodo = "del mediodía"
        elif hour < 20: periodo = "de la tarde"
        else:           periodo = "de la noche"

        def _do():
            self._speak(self._build_voice(label, hour_12, periodo))

            if not groq:
                self.after(0, lambda: self._update_ai(
                    "Configura GROQ_API_KEY para habilitar IA",
                    "¡Buen momento para ser productivo!"
                ))
                return
            try:
                ampm   = "AM" if hour < 12 else "PM"
                prompt = (
                    f"La alarma '{label}' suena a las {hour_12}:{minute:02d} {ampm}. "
                    f"Responde EXACTAMENTE: "
                    f"HECHO: [dato curioso de esta hora, max 18 palabras] | "
                    f"CONSEJO: [recomendacion motivadora, max 18 palabras]"
                )
                resp = groq.ask(prompt, max_tokens=110)
                fact, advice = self._parse_ai(resp)
                self.after(0, lambda f=fact, a=advice: self._update_ai(f, a))
                if advice:
                    import time; time.sleep(3)
                    self._speak(advice)
            except Exception:
                pass

        threading.Thread(target=_do, daemon=True).start()

    @staticmethod
    def _build_voice(label: str, hour_12: int, periodo: str) -> str:
        low = label.lower()
        if any(w in low for w in ["medicina", "pastilla", "medicamento"]):
            return f"Es hora de tomar tu medicina. Son las {hour_12} {periodo}."
        if any(w in low for w in ["tarea", "estudio", "estudiar", "clase"]):
            return f"Es hora de estudiar. Son las {hour_12} {periodo}. ¡Tú puedes!"
        if any(w in low for w in ["despertar", "levantarse", "levantate", "levanta"]):
            return f"¡Levántate! Son las {hour_12} {periodo}. ¡Buenos días!"
        if any(w in low for w in ["ejercicio", "gym", "entrena"]):
            return f"Es hora de ejercitarte. Son las {hour_12} {periodo}. ¡Vamos!"
        return f"Tu alarma {label} está sonando. Son las {hour_12} {periodo}."

    @staticmethod
    def _parse_ai(resp: str):
        fact, advice = "", ""
        if "|" in resp:
            for part in resp.split("|"):
                p = part.strip()
                if p.startswith("HECHO:"):
                    fact = p[6:].strip()
                elif p.startswith("CONSEJO:"):
                    advice = p[8:].strip()
        if not fact:
            fact = resp[:120]
        return fact, advice

    def _speak(self, text: str):
        """Voz en español usando pyttsx3."""
        try:
            import pyttsx3
            engine = pyttsx3.init()
            engine.setProperty("rate", 145)
            voices = engine.getProperty("voices")
            for v in voices:
                s = (v.id + " " + v.name).lower()
                if any(k in s for k in ["spanish", "español", "sabina", "helena",
                                         "paulina", "raul", "es_", "es-", "spa", "latin"]):
                    engine.setProperty("voice", v.id)
                    break
            engine.say(text)
            engine.runAndWait()
        except Exception:
            pass

    def _update_ai(self, fact: str, advice: str):
        try:
            if fact:
                self._fact_lbl.configure(text=f"✨  {fact}")
            if advice:
                self._advice_lbl.configure(text=f"💡  {advice}")
        except Exception:
            pass

    # ── Acciones ─────────────────────────────────────────────────

    def _snooze(self):
        self._animating = False
        self._stop_media()
        if self._on_snooze:
            self._on_snooze()
        self._safe_destroy()

    def _stop_all(self):
        self._animating = False
        self._stop_media()
        self._safe_destroy()

    def _stop_media(self):
        self._playing = False

        if self._vlc_player:
            try:
                self._vlc_player.stop()
            except Exception:
                pass

        try:
            if _PYGAME_OK:
                _pygame.mixer.music.stop()
        except Exception:
            pass

        if os.name == "nt":
            try:
                import ctypes
                winmm = ctypes.windll.winmm
                winmm.mciSendStringW("stop cronolink_alarm", None, 0, None)
                winmm.mciSendStringW("close cronolink_alarm", None, 0, None)
            except Exception:
                pass

        if self._temp_audio:
            try:
                os.unlink(self._temp_audio)
                os.rmdir(os.path.dirname(self._temp_audio))
            except Exception:
                pass
            self._temp_audio = None

    def _stop_vlc(self):
        self._stop_media()

    def _safe_destroy(self):
        try:
            self.destroy()
        except Exception:
            pass
