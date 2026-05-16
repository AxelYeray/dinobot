"""
metrics.py
Registro y reporte de métricas de desempeño del sistema.

Métricas rastreadas:
  - FPS real de procesamiento
  - Tiempo de supervivencia (segundos)
  - Puntaje estimado (proporcional al tiempo × velocidad)
  - Conteo de acciones: saltos, agachadas
  - Falsos positivos (FP): detección sin obstáculo visible → acción errónea
  - Falsos negativos (FN): colisión sin detección previa
  - Historial de detecciones por frame
"""

from __future__ import annotations
import csv
import time
from dataclasses import dataclass, field
from collections import deque
import config as cfg


@dataclass
class FrameRecord:
    timestamp: float
    fps: float
    obstacle_type: str | None
    distance: int
    action: str
    method: str


class MetricsTracker:
    """Acumula métricas durante una sesión de juego."""

    def __init__(self, method_name: str):
        self.method_name     = method_name
        self.start_time      = time.time()
        self._frame_times    : deque[float] = deque(maxlen=30)
        self.frame_count     = 0

        # Contadores de acciones
        self.jumps           = 0
        self.ducks           = 0
        self.no_actions      = 0

        # Errores (se marcan manualmente o por heurísticas)
        self.false_positives = 0   # acción cuando no había obstáculo
        self.false_negatives = 0   # colisión sin acción previa

        self._last_action    = "none"
        self._history        : list[FrameRecord] = []

    # ── Registro por frame ─────────────────────────────────────────────────────

    def record(self,
               obstacle_type: str | None,
               distance: int,
               action: str) -> None:
        """Registra el estado de un frame."""
        now = time.time()
        self._frame_times.append(now)
        self.frame_count += 1

        fps = self.current_fps()

        if action == "jump":
            self.jumps += 1
        elif action == "duck":
            self.ducks += 1
        else:
            self.no_actions += 1

        # Heurística de falso positivo:
        # si se saltó y no había obstáculo cercano en la detección
        if action == "jump" and obstacle_type is None:
            self.false_positives += 1
        if action == "duck" and obstacle_type is None:
            self.false_positives += 1

        self._last_action = action
        self._history.append(FrameRecord(
            timestamp=now,
            fps=fps,
            obstacle_type=obstacle_type,
            distance=distance,
            action=action,
            method=self.method_name,
        ))

    def mark_false_negative(self) -> None:
        """Llama esto cuando detectas una colisión (game-over)."""
        self.false_negatives += 1

    # ── Cálculos ───────────────────────────────────────────────────────────────

    def current_fps(self) -> float:
        if len(self._frame_times) < 2:
            return 0.0
        elapsed = self._frame_times[-1] - self._frame_times[0]
        if elapsed <= 0:
            return 0.0
        return (len(self._frame_times) - 1) / elapsed

    @property
    def survival_time(self) -> float:
        return time.time() - self.start_time

    @property
    def estimated_score(self) -> int:
        """Puntaje aproximado basado en tiempo × 10 (escala del juego)."""
        return int(self.survival_time * 10)

    @property
    def avg_fps(self) -> float:
        if self.frame_count < 2:
            return 0.0
        total = self._history[-1].timestamp - self._history[0].timestamp if self._history else 0
        return self.frame_count / total if total > 0 else 0.0

    # ── Exportación ────────────────────────────────────────────────────────────

    def summary(self) -> dict:
        return {
            "method":           self.method_name,
            "survival_time_s":  round(self.survival_time, 2),
            "estimated_score":  self.estimated_score,
            "total_frames":     self.frame_count,
            "avg_fps":          round(self.avg_fps, 2),
            "current_fps":      round(self.current_fps(), 2),
            "jumps":            self.jumps,
            "ducks":            self.ducks,
            "no_actions":       self.no_actions,
            "false_positives":  self.false_positives,
            "false_negatives":  self.false_negatives,
        }

    def save_csv(self, path: str = cfg.METRICS_LOG_FILE) -> None:
        """Exporta el historial completo a un CSV."""
        if not self._history:
            return
        fieldnames = ["timestamp", "fps", "obstacle_type",
                      "distance", "action", "method"]
        with open(path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for rec in self._history:
                writer.writerow({
                    "timestamp":     round(rec.timestamp - self.start_time, 4),
                    "fps":           round(rec.fps, 2),
                    "obstacle_type": rec.obstacle_type or "none",
                    "distance":      rec.distance,
                    "action":        rec.action,
                    "method":        rec.method,
                })
        print(f"[Métricas] CSV guardado en: {path}")

    def print_summary(self) -> None:
        s = self.summary()
        print("\n" + "=" * 50)
        print(f"  RESUMEN — {s['method']}")
        print("=" * 50)
        for k, v in s.items():
            if k != "method":
                print(f"  {k:<22} : {v}")
        print("=" * 50 + "\n")
