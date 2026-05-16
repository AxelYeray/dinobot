"""
visualizer.py
Panel de visualización en tiempo real.

Muestra un panel dividido con:
  ┌─────────────────────┬────────────────────┐
  │  Frame original      │  ROI binaria       │
  │  (con ROI anotada)   │  (debug del método)│
  ├─────────────────────┴────────────────────┤
  │  Métricas en texto (FPS, acción, dist…)  │
  └──────────────────────────────────────────┘
"""

from __future__ import annotations
import cv2
import numpy as np
from metrics import MetricsTracker
import config as cfg


_PANEL_W = cfg.DISPLAY_WIDTH
_PANEL_H = cfg.DISPLAY_HEIGHT
_HALF_W  = _PANEL_W  // 2
_INFO_H  = 100


class Visualizer:

    WIN_NAME = "Dino Bot - Vision"

    def __init__(self):
        cv2.namedWindow(self.WIN_NAME, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(self.WIN_NAME, _PANEL_W, _PANEL_H)

    def update(self,
               frame: np.ndarray,
               debug_roi: np.ndarray | None,
               roi_coords: tuple[int, int, int, int],
               action: str,
               obstacle_type: str | None,
               distance: int,
               metrics: MetricsTracker) -> bool:
        """
        Actualiza la ventana de visualización.

        Returns
        -------
        bool : False si el usuario cerró la ventana o pulsó Q/ESC.
        """
        vis_h = _PANEL_H - _INFO_H

        # ── Panel izquierdo: frame original con anotaciones ────────────────────
        left = self._annotate_frame(frame, roi_coords, action, obstacle_type, distance)
        left = cv2.resize(left, (_HALF_W, vis_h))

        # ── Panel derecho: imagen binaria del ROI ──────────────────────────────
        if debug_roi is not None:
            right = cv2.resize(debug_roi, (_HALF_W, vis_h))
            if len(right.shape) == 2:
                right = cv2.cvtColor(right, cv2.COLOR_GRAY2BGR)
        else:
            right = np.zeros((_HALF_W, vis_h, 3), dtype=np.uint8)

        top_row = np.hstack([left, right])

        # ── Barra de información ───────────────────────────────────────────────
        info_bar = self._build_info_bar(metrics, action, obstacle_type, distance)

        panel = np.vstack([top_row, info_bar])
        cv2.imshow(self.WIN_NAME, panel)

        key = cv2.waitKey(1) & 0xFF
        return key not in (ord('q'), ord('Q'), 27)   # False → salir

    # ── Helpers ────────────────────────────────────────────────────────────────

    @staticmethod
    def _annotate_frame(frame: np.ndarray,
                         roi_coords: tuple,
                         action: str,
                         obstacle_type: str | None,
                         distance: int) -> np.ndarray:
        out = frame.copy()
        x1, y1, x2, y2 = roi_coords
        h, w = out.shape[:2]

        # Rectángulo del ROI
        cv2.rectangle(out, (x1, y1), (x2, y2), (255, 255, 0), 2)
        cv2.putText(out, "ROI", (x1 + 4, y1 + 16),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)

        # Línea del dinosaurio
        dino_x = int(w * cfg.DINO_X_RATIO)
        cv2.line(out, (dino_x, 0), (dino_x, h), (0, 255, 0), 1)

        # Acción actual
        action_colors = {"jump": (0, 255, 255), "duck": (0, 165, 255), "none": (180, 180, 180)}
        color = action_colors.get(action, (200, 200, 200))
        cv2.putText(out, f"ACTION: {action.upper()}", (8, 22),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, color, 2, cv2.LINE_AA)

        if obstacle_type:
            cv2.putText(out, f"{obstacle_type.upper()} @ {distance}px",
                        (8, 46), cv2.FONT_HERSHEY_SIMPLEX, 0.55,
                        (0, 80, 255), 1, cv2.LINE_AA)
        return out

    @staticmethod
    def _build_info_bar(metrics: MetricsTracker,
                         action: str,
                         obstacle_type: str | None,
                         distance: int) -> np.ndarray:
        bar = np.zeros((_INFO_H, _PANEL_W, 3), dtype=np.uint8)
        bar[:] = (30, 30, 30)

        s = metrics.summary()
        lines = [
            (f"Method: {s['method']}",
             f"FPS: {s['current_fps']:.1f}",
             f"Tiempo: {s['survival_time_s']:.1f}s",
             f"Score: ~{s['estimated_score']}"),
            (f"Saltos: {s['jumps']}",
             f"Agachadas: {s['ducks']}",
             f"FP: {s['false_positives']}",
             f"FN: {s['false_negatives']}"),
        ]
        for row_idx, row in enumerate(lines):
            x = 10
            y = 28 + row_idx * 36
            for txt in row:
                cv2.putText(bar, txt, (x, y),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.52, (220, 220, 220), 1)
                x += _PANEL_W // len(row)

        # Indicador de acción
        action_colors = {"jump": (0, 255, 255), "duck": (0, 165, 255), "none": (100, 100, 100)}
        color = action_colors.get(action, (100, 100, 100))
        cv2.circle(bar, (_PANEL_W - 30, _INFO_H // 2), 18, color, -1)
        return bar

    def close(self):
        cv2.destroyWindow(self.WIN_NAME)
