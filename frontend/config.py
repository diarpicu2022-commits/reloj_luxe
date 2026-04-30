"""
Configuración central — Hylian Antique.
Inspirado en relojes de bronce vintage: oro bronceado, negro profundo,
verde bosque y parchment cálido. Aesthetic medieval-lujo.
"""
import os
from dotenv import load_dotenv
load_dotenv()


class AppConfig:
    """Configuración global. NO hardcodear colores ni URLs fuera de aquí."""

    API_BASE_URL: str = "http://localhost:8000"
    DEFAULT_TIMEZONE: str = "America/Bogota"

    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = "llama-3.1-8b-instant"
    GROQ_BASE_URL: str = "https://api.groq.com/openai/v1"

    YOUTUBE_API_KEY: str = os.getenv("YOUTUBE_API_KEY", "")

    CLOCK_UPDATE_MS: int = 100
    ALARM_CHECK_MS: int = 5000
    WORLD_CLOCK_UPDATE_MS: int = 30_000

    WINDOW_WIDTH: int = 1080
    WINDOW_HEIGHT: int = 740
    WINDOW_MIN_WIDTH: int = 900
    WINDOW_MIN_HEIGHT: int = 640

    CLOCK_SIZE: int = 340
    MINI_CLOCK_SIZE: int = 112
    TIMER_ARC_SIZE: int = 210

    # Paleta Hylian Antique — Bronce · Negro · Verde bosque · Parchment
    COLORS: dict = {
        # Fondos (negro profundo con toque cálido)
        "bg":               "#08080a",
        "bg_card":          "#0d0d0f",
        "bg_input":         "#131310",
        "bg_row_alt":       "#111110",
        "bg_ai":            "#0a0a08",

        # Bronce (primario — bisel y acentos)
        "primary":          "#c8922a",
        "primary_hover":    "#a87520",
        "primary_light":    "#e8c060",
        "primary_pale":     "#1e1200",
        "primary_glow":     "#c8922a30",

        # Verde bosque (secundario — correas, estados)
        "secondary":        "#5a8c5a",
        "secondary_hover":  "#4a7c4a",
        "secondary_pale":   "#0a140a",
        "secondary_glow":   "#5a8c5a30",

        # Verde salvia (IA / acento fresco)
        "ai":               "#7aaa6a",
        "ai_pale":          "#081208",
        "ai_glow":          "#7aaa6a30",

        # Cobre oscuro (terciario)
        "copper":           "#b87333",
        "copper_light":     "#d4956a",
        "copper_pale":      "#1a0e00",

        # Texto (parchment / pergamino envejecido)
        "text_h":           "#e8d9b0",
        "text_b":           "#c0a870",
        "text_s":           "#806040",
        "text_m":           "#503820",

        # Bordes (bronce oscuro)
        "border":           "#2a1e08",
        "border_light":     "#1a1208",
        "border_gold":      "#4a3010",

        # Estados
        "running":          "#5a8c5a",
        "running_pale":     "#061006",
        "warning":          "#c8922a",
        "warning_pale":     "#1e1200",
        "error":            "#c84a2a",
        "error_pale":       "#180a06",

        # ── Reloj analógico Hylian Antique ───────────────────────
        "clock_bg":         "#08080a",
        "clock_shadow":     "#020202",

        # Bisel (capas de bronce)
        "bezel_outer":      "#0e0a04",
        "bezel_ring_dark":  "#1a1206",
        "bezel_gold":       "#c8922a",      # línea dorada del bisel
        "bezel_gold_dark":  "#6a4a10",      # sombra del bisel
        "bezel_inner":      "#0c0a06",

        # Esfera — negro casi puro, muy leve tinte cálido
        "face_edge":        "#141208",      # borde de la esfera
        "face_center":      "#060604",      # centro de la esfera

        # Anillos decorativos
        "face_ring_1":      "#2a2010",
        "face_ring_2":      "#181206",

        # Marcadores
        "mark_hour":        "#c8922a",      # cardinal (12,3,6,9) — bronce
        "mark_hour_alt":    "#8a6020",      # horas intermedias — bronce oscuro
        "mark_min":         "#302008",      # minutos — café muy oscuro
        "mark_hour_alt":    "#6a4a10",

        # Números
        "num_color":        "#e8c060",      # dorado claro

        # Manecillas
        "hand_h":           "#c8922a",      # hora — bronce
        "hand_h_glow":      "#2a1800",      # halo hora
        "hand_m":           "#e8c060",      # minutos — dorado claro
        "hand_m_glow":      "#1a1000",      # halo minutos
        "hand_s":           "#b87333",      # segundos — cobre

        # Trifuerza / emblema
        "triforce_fill":    "#c8922a",
        "triforce_glow":    "#2a1800",
        "triforce_hi":      "#e8c060",

        # Partículas de fondo (polvo dorado)
        "star":             "#8a6020",
        "clock_ring":       "#1a1206",
        "clock_face":       "#060604",
        "clock_face_ring":  "#2a2010",
    }

    # Sistema tipográfico — Georgia para títulos (aesthetic medieval)
    FONTS: dict = {
        "clock_num":        ("Georgia",       13, "bold"),
        "time_big":         ("Georgia",       48, "bold"),
        "time_med":         ("Georgia",       26, "bold"),
        "date_label":       ("Georgia",       11, "italic"),
        "tz_label":         ("Segoe UI",       9),
        "tab":              ("Georgia",       11, "bold"),
        "heading":          ("Georgia",       17, "bold"),
        "subheading":       ("Georgia",       13, "bold"),
        "body":             ("Segoe UI",      11),
        "small":            ("Segoe UI",       9),
        "stopwatch":        ("Consolas",      54, "bold"),
        "timer":            ("Consolas",      40, "bold"),
        "alarm_time":       ("Consolas",      28, "bold"),
        "mono":             ("Consolas",      10),
        "cdll_node":        ("Consolas",       9),
        "cdll_val":         ("Consolas",      12, "bold"),
        "ai_body":          ("Segoe UI",      10),
        "ai_tag":           ("Consolas",       9),
    }
