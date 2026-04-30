"""
Panel de alarma como overlay dentro de la ventana principal.
No abre ventana separada — se coloca encima con place(relwidth=1, relheight=1).
- Con VLC: video embebido
- Con yt-dlp: thumbnail + audio MCI (sin ventana extra, sin navegador)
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


def _extract_video_id(url: str) -> str:
    if "youtube.com/watch?v=" in url:
        return url.split("v=")[1].split("&")[0]
    if "youtu.be/" in url:
        return url.split("youtu.be/")[1].split("?")[0]
    if len(url) == 11:
        return url
    return ""


class AlarmPanel(ctk.CTkFrame):
    """Overlay de alarma dentro de la ventana principal del reloj."""

    def __init__(self, parent, alarm: dict, groq=None, yt_url: str = "",
                 timezone: str = "America/Bogota", on_snooze=None, on_dismiss=None):
        C = AppConfig.COLORS
        super().__init__(parent, fg_color=C["bg"], corner_radius=0)

        self._alarm      = alarm
        self._groq       = groq
        self._yt_url     = yt_url
        self._timezone   = timezone
        self._on_snooze  = on_snooze
        self._on_dismiss = on_dismiss
        self._animating  = True
        self._beat       = 0
        self._playing    = False
        self._vlc_player = None
        self._temp_audio = None
        self._ps_proc    = None
        self._thumb_img  = None
        self._label      = alarm.get("label", "Alarma")
        self._has_video  = bool(
            yt_url and ("youtube.com/watch" in yt_url or "youtu.be/" in yt_url)
        )

        self._build_ui()
        self._animate()
        self._tick_time()
        self._load_ai_and_speak()

        if self._has_video:
            if _VLC_OK:
                self.after(800, self._start_vlc)
            elif _YTDLP_OK:
                self.after(300, self._load_thumbnail)
                self.after(500, self._start_ytdlp_audio)
            else:
                self._set_media_status("Instala yt-dlp o VLC para reproducir audio")

        self.after(600_000, self._dismiss)

    # ── UI ───────────────────────────────────────────────────────

    def _build_ui(self):
        C = AppConfig.COLORS

        # Canvas animado (parte superior)
        self._canvas = tk.Canvas(self, bg=C["bg"], highlightthickness=0, height=190)
        self._canvas.pack(fill="x")

        # Hora grande
        self._time_lbl = ctk.CTkLabel(
            self, text=datetime.now().strftime("%H:%M:%S"),
            font=("Consolas", 52, "bold"), text_color=C["primary"],
        )
        self._time_lbl.pack(pady=(0, 2))

        # Nombre alarma
        ctk.CTkLabel(
            self, text=f"🔔  {self._label}",
            font=("Georgia", 22, "bold"), text_color=C["text_h"],
        ).pack(pady=(0, 10))

        # Contenido central en columnas
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=50, pady=(0, 0))

        if self._has_video:
            # Columna izquierda: video / thumbnail
            left = ctk.CTkFrame(content, fg_color=C["bg_card"], corner_radius=12,
                                 border_color=C["primary"], border_width=1)
            left.pack(side="left", fill="both", expand=True, padx=(0, 14))
            left.pack_propagate(False)

            if _VLC_OK:
                self._video_frame = tk.Frame(left, bg="#000000")
                self._video_frame.place(x=0, y=0, relwidth=1, relheight=0.9)
            else:
                self._thumb_lbl = ctk.CTkLabel(
                    left, text="🎵",
                    font=("Segoe UI Emoji", 52), fg_color="transparent",
                )
                self._thumb_lbl.pack(expand=True)

            self._media_lbl = ctk.CTkLabel(
                left,
                text="⏳  Conectando con YouTube..." if _YTDLP_OK else "▶  Sin reproductor",
                font=AppConfig.FONTS["small"], text_color=C["text_s"],
                fg_color="transparent",
            )
            self._media_lbl.pack(pady=(0, 8))

        # Columna derecha (o única): IA
        right = ctk.CTkFrame(content, fg_color=C["ai_pale"], corner_radius=12,
                              border_color=C["ai"], border_width=1)
        right.pack(side="left" if self._has_video else "top",
                   fill="both", expand=True)

        ctk.CTkLabel(
            right, text="🤖  CronoLink IA",
            font=AppConfig.FONTS["heading"], text_color=C["ai"],
        ).pack(anchor="w", padx=18, pady=(16, 6))

        self._fact_lbl = ctk.CTkLabel(
            right, text="✨  Cargando dato curioso...",
            font=AppConfig.FONTS["body"], text_color=C["text_b"],
            wraplength=380, justify="left",
        )
        self._fact_lbl.pack(fill="x", padx=18, pady=(0, 6))

        self._advice_lbl = ctk.CTkLabel(
            right, text="💡  Cargando recomendación...",
            font=AppConfig.FONTS["body"], text_color=C["ai"],
            wraplength=380, justify="left",
        )
        self._advice_lbl.pack(fill="x", padx=18, pady=(0, 18))

        # Botones
        btns = ctk.CTkFrame(self, fg_color="transparent")
        btns.pack(pady=(12, 20))

        ctk.CTkButton(
            btns, text="⏰  +5 minutos", command=self._snooze,
            fg_color=C["primary_pale"], hover_color=C["border"],
            text_color=C["primary"], corner_radius=12,
            border_color=C["primary"], border_width=1,
            font=("Georgia", 15, "bold"), width=200, height=52,
        ).pack(side="left", padx=12)

        ctk.CTkButton(
            btns, text="⏹  Detener", command=self._dismiss,
            fg_color=C["error"], hover_color="#a03020",
            text_color="#ffffff", corner_radius=12,
            font=("Georgia", 15, "bold"), width=200, height=52,
        ).pack(side="left", padx=12)

        if self._has_video:
            ctk.CTkButton(
                btns, text="🌐  Ver en web",
                command=lambda: __import__('webbrowser').open(self._yt_url),
                fg_color=C["secondary_pale"], hover_color=C["border"],
                text_color=C["secondary"], corner_radius=12,
                border_color=C["secondary"], border_width=1,
                font=("Georgia", 13, "bold"), width=140, height=52,
            ).pack(side="left", padx=12)

    # ── Estado media ─────────────────────────────────────────────

    def _set_media_status(self, text: str):
        try:
            self._media_lbl.configure(text=text)
        except Exception:
            pass

    # ── Thumbnail YouTube ────────────────────────────────────────

    def _load_thumbnail(self):
        def _do():
            try:
                from PIL import Image
                import urllib.request
                import io
                vid = _extract_video_id(self._yt_url)
                if not vid:
                    return
                url = f"https://img.youtube.com/vi/{vid}/maxresdefault.jpg"
                with urllib.request.urlopen(url, timeout=6) as r:
                    data = r.read()
                img = Image.open(io.BytesIO(data)).convert("RGB")
                img = img.resize((420, 236), Image.LANCZOS)
                ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(420, 236))
                self._thumb_img = ctk_img  # evitar GC

                def _apply():
                    try:
                        self._thumb_lbl.configure(image=ctk_img, text="")
                    except Exception:
                        pass

                self.after(0, _apply)
            except Exception as e:
                print(f"[thumbnail] {e}")

        threading.Thread(target=_do, daemon=True).start()

    # ── VLC ──────────────────────────────────────────────────────

    def _start_vlc(self):
        try:
            vid = _extract_video_id(self._yt_url)
            if not vid:
                raise ValueError("ID no encontrado")
            inst = _vlc.Instance("--no-video-title-show", "--quiet", "--no-xlib")
            self._vlc_player = inst.media_player_new()
            self._vlc_player.set_hwnd(self._video_frame.winfo_id())
            media = inst.media_new(f"https://www.youtube.com/watch?v={vid}")
            self._vlc_player.set_media(media)
            self._vlc_player.play()
            self._set_media_status("▶  Reproduciendo")
        except Exception as e:
            print(f"[VLC] {e}")
            self._set_media_status("VLC error — intenta yt-dlp")
            if _YTDLP_OK:
                self.after(200, self._start_ytdlp_audio)

    # ── yt-dlp + MCI (audio sin ventana) ────────────────────────

    def _start_ytdlp_audio(self):
        self._set_media_status("⏳  Descargando audio M4A...")

        def _do():
            try:
                vid = _extract_video_id(self._yt_url)
                if not vid:
                    raise ValueError("ID de video no válido")
                self._download_and_play(vid)
            except Exception as e:
                print(f"[audio] {e}")
                self.after(0, lambda: self._set_media_status("⚠  No se pudo reproducir el audio"))

        threading.Thread(target=_do, daemon=True).start()

    def _mci_play(self, resource: str) -> bool:
        try:
            import ctypes
            winmm = ctypes.windll.winmm
            alias = "cronolink_alarm"
            winmm.mciSendStringW(f"close {alias}", None, 0, None)
            if winmm.mciSendStringW(f'open "{resource}" alias {alias}', None, 0, None) == 0:
                winmm.mciSendStringW(f"play {alias} repeat", None, 0, None)
                return True
        except Exception as e:
            print(f"[MCI] {e}")
        return False

    def _ps_play(self, filepath: str) -> bool:
        """Reproduce audio con PowerShell MediaPlayer (.NET WPF) sin abrir ventana."""
        try:
            import subprocess
            fp = filepath.replace('\\', '/')
            script = (
                'Add-Type -AssemblyName presentationCore; '
                '$p = [System.Windows.Media.MediaPlayer]::new(); '
                f'$p.Open([System.Uri]::new("{fp}")); '
                '$p.Play(); '
                'Start-Sleep -Seconds 600'
            )
            si = subprocess.STARTUPINFO()
            si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            si.wShowWindow = 0
            self._ps_proc = subprocess.Popen(
                ['powershell', '-WindowStyle', 'Hidden',
                 '-NonInteractive', '-Command', script],
                startupinfo=si,
                creationflags=subprocess.CREATE_NO_WINDOW,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            return True
        except Exception as e:
            print(f"[PS play] {e}")
            return False

    def _download_and_play(self, video_id: str):
        tmp_dir  = tempfile.mkdtemp(prefix="alarm_")
        tmp_base = os.path.join(tmp_dir, "audio")
        # M4A/AAC primero: MCI lo reproduce nativamente en Windows 10+
        # 140 = itag de YouTube para M4A 128kbps
        ydl_opts = {
            "format":      "bestaudio[ext=m4a]/140/bestaudio[ext=mp3]/bestaudio",
            "outtmpl":     tmp_base + ".%(ext)s",
            "quiet":       True,
            "no_warnings": True,
        }
        with _yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(
                f"https://www.youtube.com/watch?v={video_id}", download=True
            )
            ext      = info.get("ext", "m4a")
            filename = f"{tmp_base}.{ext}"

        if not os.path.exists(filename):
            for f in os.listdir(tmp_dir):
                candidate = os.path.join(tmp_dir, f)
                if os.path.isfile(candidate):
                    filename = candidate
                    break

        if not os.path.exists(filename):
            raise FileNotFoundError("Audio no descargado")

        self._temp_audio = filename
        print(f"[audio] descargado: {filename}")

        # Intento 1: MCI — nativo Windows, sin ventana
        if os.name == "nt" and self._mci_play(filename):
            self.after(0, lambda: self._set_media_status("▶  Reproduciendo"))
            return

        # Intento 2: PowerShell MediaPlayer — soporta M4A/MP3/MP4, sin ventana
        if os.name == "nt" and self._ps_play(filename):
            self.after(0, lambda: self._set_media_status("▶  Reproduciendo"))
            return

        self.after(0, lambda: self._set_media_status("⚠  No se pudo reproducir el audio"))

    # ── Animaciones ──────────────────────────────────────────────

    def _animate(self):
        if not self._animating:
            return
        try:
            self._canvas.delete("all")
            C   = AppConfig.COLORS
            cw  = self._canvas.winfo_width()  or 1080
            ch  = self._canvas.winfo_height() or 190
            cx, cy = cw // 2, ch // 2
            t      = self._beat
            max_r  = min(cx, cy) - 8

            ring_cols = [C["primary"], C["secondary"], C["ai"], C["copper"], C["primary_light"]]
            for i in range(6):
                phase = (t * 2 + i * 10) % 60
                r = min(16 + phase * (max_r / 28), max_r)
                w = max(1, int(3 * (1 - phase / 60)))
                self._canvas.create_oval(cx-r, cy-r, cx+r, cy+r, outline=ring_cols[i % 5], width=w)

            bx = cx + int(14 * math.sin(t * 0.14))
            by = cy + int(4  * math.sin(t * 0.28))
            self._canvas.create_text(bx, by, text="🔔", font=("Segoe UI Emoji", 32))

            random.seed(t // 3)
            for _ in range(14):
                sx = random.randint(10, cw - 10)
                sy = random.randint(8, ch - 8)
                sr = random.randint(2, 5)
                col = random.choice([C["primary"], C["primary_light"], C["copper"], C["ai"]])
                self._canvas.create_oval(sx-sr, sy-sr, sx+sr, sy+sr, fill=col, outline="")

            for d in range(7):
                dx = cx - 60 + d * 20 + int(6 * math.sin(t * 0.1 + d * 0.8))
                dy = ch - 14
                active = (t // 4 + d) % 7 == 0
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
        try:
            import pyttsx3
            engine = pyttsx3.init()
            engine.setProperty("rate", 145)
            voices = engine.getProperty("voices")
            for v in voices:
                s = (v.id + " " + v.name).lower()
                if any(k in s for k in ["spanish", "español", "sabina", "helena",
                                         "paulina", "raul", "es_", "es-", "spa"]):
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
        self._dismiss()

    def _dismiss(self):
        self._animating = False
        self._stop_media()
        if self._on_dismiss:
            self._on_dismiss()
        try:
            self.destroy()
        except Exception:
            pass

    def _stop_media(self):
        self._playing = False
        if self._vlc_player:
            try:
                self._vlc_player.stop()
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
        if self._ps_proc:
            try:
                self._ps_proc.terminate()
                self._ps_proc = None
            except Exception:
                pass
        if self._temp_audio:
            try:
                os.unlink(self._temp_audio)
                os.rmdir(os.path.dirname(self._temp_audio))
            except Exception:
                pass
            self._temp_audio = None
