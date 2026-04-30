"""
Ventana para buscar videos de YouTube con carátulas.
"""
import threading
import customtkinter as ctk
from config import AppConfig
from .youtube_search import search_videos, load_thumbnail


class YouTubeSearchWindow(ctk.CTkToplevel):
    """Ventana emergente para buscar y seleccionar videos de YouTube."""

    def __init__(self, parent, callback, **kwargs):
        super().__init__(parent, **kwargs)
        self._callback = callback
        C = AppConfig.COLORS

        self.title("Buscar en YouTube")
        self.geometry("650x500")
        self.configure(fg_color=C["bg"])
        self.resizable(False, False)
        self.grab_set()
        self.lift()

        search_frame = ctk.CTkFrame(self, fg_color="transparent")
        search_frame.pack(fill="x", padx=20, pady=20)

        ctk.CTkLabel(search_frame, text="Buscar canción:",
                     font=AppConfig.FONTS["body"],
                     text_color=C["text_h"]).pack(anchor="w", pady=(0, 8))

        self._entry_var = ctk.StringVar()
        entry = ctk.CTkEntry(search_frame, textvariable=self._entry_var,
                              placeholder_text="Ej: Imagine Dragons Wake Up",
                              fg_color=C["bg_input"], border_color=C["border"],
                              text_color=C["text_b"], font=AppConfig.FONTS["body"],
                              height=36)
        entry.pack(fill="x", pady=(0, 10))
        entry.focus()

        ctk.CTkButton(search_frame, text="🔍 Buscar",
                      command=self._start_search,
                      fg_color=C["primary"], hover_color=C["primary_hover"],
                      text_color="#ffffff", height=36, width=100).pack()

        self._results_frame = ctk.CTkScrollableFrame(
            self, fg_color=C["bg_card"],
            border_color=C["border"], border_width=1
        )
        self._results_frame.pack(fill="both", expand=True, padx=20, pady=(10, 20))

        self._thumbnails = []

    def _start_search(self):
        """Inicia la búsqueda: limpia UI en main thread, lanza red en hilo."""
        query = self._entry_var.get().strip()
        if not query:
            return
        C = AppConfig.COLORS
        for w in self._results_frame.winfo_children():
            w.destroy()
        ctk.CTkLabel(self._results_frame, text="Buscando...",
                      text_color=C["text_s"]).pack(pady=20)
        threading.Thread(target=lambda: self._fetch(query), daemon=True).start()

    def _fetch(self, query: str):
        """Ejecuta la búsqueda de red (solo I/O, sin tocar widgets)."""
        try:
            results = search_videos(query, max_results=6)
            self.after(0, lambda r=results: self._show_results(r))
        except Exception as e:
            self.after(0, lambda err=e: self._show_error(str(err)))

    def _show_results(self, results: list):
        """Renderiza los resultados en el hilo principal."""
        C = AppConfig.COLORS
        for w in self._results_frame.winfo_children():
            w.destroy()

        if not results:
            ctk.CTkLabel(self._results_frame, text="No se encontraron resultados",
                          text_color=C["text_s"]).pack(pady=20)
            return

        for video in results:
            video_frame = ctk.CTkFrame(self._results_frame, fg_color="transparent")
            video_frame.pack(fill="x", pady=5, padx=10)

            thumb_label = ctk.CTkLabel(video_frame, text="...")
            thumb_label.pack(side="left", padx=(0, 10))

            def _load_img(vid=video, lbl=thumb_label):
                img = load_thumbnail(vid['thumbnail'])
                if img:
                    def _update(i=img, l=lbl):
                        try:
                            if l.winfo_exists():
                                l.configure(image=i, text="")
                                self._thumbnails.append(i)
                        except Exception:
                            pass
                    try:
                        self.after(0, _update)
                    except Exception:
                        pass

            threading.Thread(target=_load_img, daemon=True).start()

            info_frame = ctk.CTkFrame(video_frame, fg_color="transparent")
            info_frame.pack(side="left", fill="x", expand=True)

            ctk.CTkLabel(info_frame,
                          text=video['title'][:60] + ("..." if len(video['title']) > 60 else ""),
                          font=AppConfig.FONTS["body"],
                          text_color=C["text_h"],
                          anchor="w").pack(fill="x")

            ctk.CTkLabel(info_frame, text=video['channel'],
                          font=AppConfig.FONTS["small"],
                          text_color=C["text_s"],
                          anchor="w").pack(fill="x")

            ctk.CTkButton(video_frame, text="Seleccionar",
                           command=lambda v=video: self._select(v),
                           fg_color=C["secondary_pale"], hover_color=C["border"],
                           text_color=C["secondary"],
                           width=90, height=32).pack(side="right", padx=10)

    def _show_error(self, msg: str):
        C = AppConfig.COLORS
        for w in self._results_frame.winfo_children():
            w.destroy()
        ctk.CTkLabel(self._results_frame, text=f"Error: {msg[:40]}",
                      text_color=C["error"]).pack(pady=20)

    def _select(self, video):
        """Selecciona un video y cierra la ventana."""
        url = f"https://www.youtube.com/watch?v={video['video_id']}"
        if self._callback:
            self._callback(url, video['title'])
        self.destroy()
