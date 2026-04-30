"""Vistas (tabs) del frontend del Reloj Analógico LCDN."""

from .clock_tab import ClockTab
from .world_clock_tab import WorldClockTab
from .stopwatch_tab import StopwatchTab
from .timer_tab import TimerTab
from .alarm_tab import AlarmTab
from .cdll_panel import CdllPanel

__all__ = [
    "ClockTab",
    "WorldClockTab",
    "StopwatchTab",
    "TimerTab",
    "AlarmTab",
    "CdllPanel",
]
