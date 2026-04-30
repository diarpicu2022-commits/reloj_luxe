"""
Modelo del cronómetro. Lógica pura sin dependencias de UI.
Usa time.perf_counter para mayor precisión que time.time.
"""

import time
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class LapRecord:
    """Registro de una vuelta del cronómetro."""
    number: int
    split_ms: int   # tiempo de esta vuelta
    total_ms: int   # tiempo total al tomar la vuelta

class StopwatchModel:
    """
    Cronómetro con soporte para vueltas (laps).
    No depende de ningún framework de UI.
    """

    def __init__(self) -> None:
        self._start_time: float = 0.0
        self._accumulated_ms: int = 0
        self._last_lap_ms: int = 0
        self._is_running: bool = False
        self.laps: List[LapRecord] = []

    @property
    def is_running(self) -> bool:
        return self._is_running

    @property
    def elapsed_ms(self) -> int:
        """Milisegundos transcurridos desde que se inició."""
        if self._is_running:
            delta = (time.perf_counter() - self._start_time) * 1000
            return int(self._accumulated_ms + delta)
        return self._accumulated_ms

    def start(self) -> None:
        """Inicia o reanuda el cronómetro."""
        if not self._is_running:
            self._start_time = time.perf_counter()
            self._is_running = True

    def pause(self) -> None:
        """Pausa el cronómetro conservando el tiempo acumulado."""
        if self._is_running:
            delta = (time.perf_counter() - self._start_time) * 1000
            self._accumulated_ms += int(delta)
            self._is_running = False

    def reset(self) -> None:
        """Reinicia el cronómetro a cero."""
        self._is_running = False
        self._accumulated_ms = 0
        self._last_lap_ms = 0
        self.laps.clear()

    def lap(self) -> Optional[LapRecord]:
        """Registra una vuelta. Retorna el registro creado o None si no está corriendo."""
        if not self._is_running:
            return None
        total = self.elapsed_ms
        split = total - self._last_lap_ms
        self._last_lap_ms = total
        record = LapRecord(
            number=len(self.laps) + 1,
            split_ms=split,
            total_ms=total,
        )
        self.laps.append(record)
        return record

    @staticmethod
    def format_ms(milliseconds: int) -> str:
        """Formatea milisegundos como MM:SS.cc"""
        ms = max(0, milliseconds)
        centiseconds = (ms // 10) % 100
        seconds = (ms // 1000) % 60
        minutes = ms // 60_000
        return f"{minutes:02d}:{seconds:02d}.{centiseconds:02d}"
