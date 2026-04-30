"""
Modelo del temporizador de cuenta regresiva.
Lógica pura sin dependencias de UI.
"""

import time


class TimerModel:
    """
    Temporizador de cuenta regresiva (countdown).
    Gestiona el tiempo configurado, el progreso y el estado de ejecución.
    """

    def __init__(self) -> None:
        self._total_ms: int = 0           # tiempo total configurado
        self._remaining_ms: int = 0       # milisegundos restantes
        self._start_time: float = 0.0     # momento en que se inició/reanudó
        self._is_running: bool = False
        self._is_finished: bool = False

    @property
    def is_running(self) -> bool:
        return self._is_running

    @property
    def is_finished(self) -> bool:
        return self._is_finished

    @property
    def total_ms(self) -> int:
        return self._total_ms

    @property
    def remaining_ms(self) -> int:
        """Milisegundos restantes actualizados en tiempo real."""
        if not self._is_running:
            return max(0, self._remaining_ms)
        elapsed = (time.perf_counter() - self._start_time) * 1000
        remaining = self._remaining_ms - int(elapsed)
        return max(0, remaining)

    @property
    def progress(self) -> float:
        """Proporción completada [0.0 – 1.0]. Útil para dibujar el arco."""
        if self._total_ms == 0:
            return 0.0
        completed = self._total_ms - self.remaining_ms
        return min(1.0, completed / self._total_ms)

    def set(self, hours: int, minutes: int, seconds: int) -> None:
        """Configura la duración del temporizador."""
        self._total_ms = (hours * 3600 + minutes * 60 + seconds) * 1000
        self._remaining_ms = self._total_ms
        self._is_running = False
        self._is_finished = False

    def start(self) -> None:
        """Inicia o reanuda el temporizador."""
        if self._remaining_ms > 0 and not self._is_running:
            self._start_time = time.perf_counter()
            self._is_running = True
            self._is_finished = False

    def pause(self) -> None:
        """Pausa conservando el tiempo restante."""
        if self._is_running:
            elapsed = (time.perf_counter() - self._start_time) * 1000
            self._remaining_ms = max(0, int(self._remaining_ms - elapsed))
            self._is_running = False

    def reset(self) -> None:
        """Reinicia al tiempo configurado."""
        self._remaining_ms = self._total_ms
        self._is_running = False
        self._is_finished = False

    def tick(self) -> bool:
        """
        Verifica si el temporizador ha terminado.
        Retorna True si justo en este tick se llegó a cero.
        """
        if self._is_running and self.remaining_ms == 0:
            self._is_running = False
            self._is_finished = True
            return True
        return False

    @staticmethod
    def format_ms(milliseconds: int) -> str:
        """Formatea milisegundos como HH:MM:SS."""
        ms = max(0, milliseconds)
        seconds = (ms // 1000) % 60
        minutes = (ms // 60_000) % 60
        hours = ms // 3_600_000
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
