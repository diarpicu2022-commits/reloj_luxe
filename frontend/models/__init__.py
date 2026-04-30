"""Modelos locales del frontend (lógica de negocio sin UI)."""

from .stopwatch_model import StopwatchModel, LapRecord
from .timer_model import TimerModel

__all__ = ["StopwatchModel", "LapRecord", "TimerModel"]
