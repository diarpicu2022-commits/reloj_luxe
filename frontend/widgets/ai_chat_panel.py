"""
Panel de Chat IA — integrado con Groq (LLaMA 3 70B).
Interfaz de conversación estilo messenger dentro de la app.
"""

import threading
import customtkinter as ctk
from config import AppConfig
from groq_service import GroqService


class AiChatPanel(ctk.CTkFrame):
    """
    Panel de chat con IA integrado.
    Mantiene historial de conversación y muestra burbujas de mensaje.
    """

    MAX_HISTORY = 20  # máximo de mensajes en el historial visual

    def __init__(self, parent, groq: GroqService, **kwargs) -> None:
        C = AppConfig.COLORS
        super().__init__(parent, fg_color=C["bg_ai"],
                         corner_radius=14,
                         border_color=C["ai"],
                         border_width=1,
                         **kwargs)
        self._groq = groq
        self._history: list = []   # {role: "user"|"assistant", content: str}
        self._thinking = False
        self._build_ui()

    def _build_ui(self) -> None:
        C = AppConfig.COLORS

        # ── Encabezado del panel ─────────────────────────────────
        header = ctk.CTkFrame(self, fg_color=C["ai_pale"], corner_radius=10)
        header.pack(fill="x", padx=8, pady=(8, 4))

        ctk.CTkLabel(
            header, text="🤖  Asistente IA  —  LLaMA 3 70B",
            font=AppConfig.FONTS["subheading"],
            text_color=C["ai"],
        ).pack(side="left", padx=12, pady=7)

        self._status_dot = ctk.CTkLabel(
            header, text="● Listo",
            font=AppConfig.FONTS["small"],
            text_color=C["running"],
        )
        self._status_dot.pack(side="right", padx=12)

        # ── Área de mensajes (scrollable) ────────────────────────
        self._msg_scroll = ctk.CTkScrollableFrame(
            self, fg_color="transparent",
            scrollbar_button_color=C["border"],
            scrollbar_button_hover_color=C["ai"],
            height=170,
        )
        self._msg_scroll.pack(fill="x", padx=8, pady=4)

        # Mensaje de bienvenida
        self._add_bubble(
            "¡Hola! 👋 Soy el asistente del CronoLink. Puedo explicarte "
            "cómo funcionan las LCDN, darte datos curiosos del tiempo o "
            "ayudarte con productividad. ¿Qué quieres saber?",
            role="assistant"
        )

        # ── Acciones rápidas ─────────────────────────────────────
        quick_frame = ctk.CTkFrame(self, fg_color="transparent")
        quick_frame.pack(fill="x", padx=8, pady=(0, 4))

        quick_actions = [
            ("🕐 ¿Qué hora es?",        "Dime qué hora es ahora y algo interesante sobre este momento del día"),
            ("🔬 Explica CronoLink",     "Explícame qué es una Lista Circular Doblemente Enlazada con un ejemplo del reloj"),
            ("💡 Dato curioso",          "Dame un dato curioso e histórico sobre los relojes o el tiempo"),
            ("📚 Tip de estudio",        "Dame un consejo de productividad para estudiantes de ingeniería"),
        ]

        for label, prompt in quick_actions:
            ctk.CTkButton(
                quick_frame, text=label,
                command=lambda p=prompt: self._send(p),
                fg_color=C["ai_pale"],
                hover_color=C["border"],
                text_color=C["ai"],
                corner_radius=8,
                font=AppConfig.FONTS["small"],
                height=26,
            ).pack(side="left", padx=3, pady=3)

        # ── Campo de entrada ─────────────────────────────────────
        input_row = ctk.CTkFrame(self, fg_color="transparent")
        input_row.pack(fill="x", padx=8, pady=(0, 8))

        self._input = ctk.CTkEntry(
            input_row,
            placeholder_text="Escribe tu pregunta…",
            fg_color=C["bg_input"],
            border_color=C["ai"],
            text_color=C["text_b"],
            font=AppConfig.FONTS["body"],
            height=38,
        )
        self._input.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self._input.bind("<Return>", lambda e: self._send_from_input())

        self._send_btn = ctk.CTkButton(
            input_row, text="Enviar",
            command=self._send_from_input,
            fg_color=C["ai"],
            hover_color="#18b2d4",
            text_color="#000000",
            corner_radius=10,
            font=AppConfig.FONTS["subheading"],
            width=80, height=38,
        )
        self._send_btn.pack(side="left")

    # ── Lógica de chat ───────────────────────────────────────────

    def _send_from_input(self) -> None:
        text = self._input.get().strip()
        if not text or self._thinking:
            return
        self._input.delete(0, "end")
        self._send(text)

    def _send(self, text: str) -> None:
        if self._thinking:
            return
        self._thinking = True
        C = AppConfig.COLORS

        # Mostrar mensaje del usuario
        self._add_bubble(text, role="user")

        # Placeholder "pensando"
        thinking_lbl = self._add_bubble("💭  pensando…", role="thinking")
        self._status_dot.configure(text="● Procesando", text_color=C["warning"])
        self._send_btn.configure(state="disabled", text="…")

        def _do():
            response = self._groq.chat(self._history, text)
            # Añadir al historial
            self._history.append({"role": "user", "content": text})
            self._history.append({"role": "assistant", "content": response})

            def _update():
                # Quitar placeholder y mostrar respuesta
                thinking_lbl.destroy()
                self._add_bubble(response, role="assistant")
                self._status_dot.configure(text="● Listo", text_color=C["running"])
                self._send_btn.configure(state="normal", text="Enviar")
                self._thinking = False

            self.after(0, _update)

        threading.Thread(target=_do, daemon=True).start()

    def _add_bubble(self, text: str, role: str) -> ctk.CTkLabel:
        """Añade una burbuja de mensaje al scroll y retorna el label."""
        C = AppConfig.COLORS
        is_user = role == "user"
        is_thinking = role == "thinking"

        bubble_color = C["primary_pale"] if is_user else C["ai_pale"] if not is_thinking else C["border"]
        text_color = C["text_h"] if not is_thinking else C["text_s"]
        anchor = "e" if is_user else "w"

        outer = ctk.CTkFrame(self._msg_scroll, fg_color="transparent")
        outer.pack(fill="x", pady=3)

        prefix = "Tú:  " if is_user else "🤖  " if not is_thinking else ""
        lbl = ctk.CTkLabel(
            outer,
            text=f"{prefix}{text}",
            font=AppConfig.FONTS["ai_body"],
            text_color=text_color,
            wraplength=320,
            justify="left",
            fg_color=bubble_color,
            corner_radius=8,
            padx=10, pady=6,
        )
        lbl.pack(anchor=anchor, padx=(30 if is_user else 0, 30 if not is_user else 0))

        # Scroll al fondo
        self.after(50, lambda: self._msg_scroll._parent_canvas.yview_moveto(1.0))
        return lbl
