"""
methods/contour.py
MÉTODO 2 — Detección de Contornos (cv2.findContours).

Principio:
  - Se binariza el ROI.
  - Se buscan contornos externos con cv2.findContours.
  - Se filtran por área mínima para eliminar ruido.
  - La posición vertical del bounding-box determina si es cactus o pájaro.
  - El contorno más cercano al dinosaurio define la acción.

Ventajas : más robusto ante cambios de fondo; extrae geometría del obstáculo.
Desventajas: ligeramente más costoso que el conteo simple de píxeles.
"""

from __future__ import annotations
import cv2
import numpy as np
import config as cfg
from preprocessing import get_roi_bands, distance_to_obstacle
from methods.pixel_count import DetectionResult   # reutilizamos la clase


class ContourDetector:
    """
    Detector de obstáculos basado en detección de contornos (Método 2).
    """

    NAME = "Contour Detection"

    def __init__(self):
        self.min_area = cfg.CONTOUR_MIN_AREA

    def detect(self,
               binary_roi: np.ndarray,
               roi_coords: tuple[int, int, int, int],
               frame_w: int) -> DetectionResult:
        """
        Detecta obstáculos mediante análisis de contornos.

        Parameters
        ----------
        binary_roi  : imagen binarizada de la ROI (uint8)
        roi_coords  : (x1, y1, x2, y2) de la ROI en el frame
        frame_w     : ancho total del frame

        Returns
        -------
        DetectionResult
        """
        roi_h, roi_w = binary_roi.shape[:2]
        bands = get_roi_bands(roi_h)
        roi_x1 = roi_coords[0]

        # Encontrar contornos externos
        contours, _ = cv2.findContours(binary_roi,
                                        cv2.RETR_EXTERNAL,
                                        cv2.CHAIN_APPROX_SIMPLE)

        # Filtrar por área mínima
        valid = [c for c in contours if cv2.contourArea(c) >= self.min_area]

        debug = cv2.cvtColor(binary_roi, cv2.COLOR_GRAY2BGR)

        if not valid:
            return DetectionResult(None, frame_w, roi_x1, debug)

        # ── Clasificar cada contorno ───────────────────────────────────────────
        cactus_band_mid = (bands["cactus"][0] + bands["cactus"][1]) // 2
        bird_band_mid   = (bands["bird"][0]   + bands["bird"][1])   // 2

        candidates: list[dict] = []
        for cnt in valid:
            x, y, w, h = cv2.boundingRect(cnt)
            cx = x + w // 2
            cy = y + h // 2
            area = cv2.contourArea(cnt)

            # Clasificar por posición vertical del centroide
            dist_cactus = abs(cy - cactus_band_mid)
            dist_bird   = abs(cy - bird_band_mid)

            if dist_cactus <= dist_bird:
                otype = "cactus"
            else:
                otype = "bird"

            candidates.append({
                "type":    otype,
                "x":       x,          # borde izquierdo del bbox en ROI
                "y":       y,
                "w":       w,
                "h":       h,
                "area":    area,
                "contour": cnt,
            })

        # El obstáculo más cercano (borde izquierdo más pequeño en X)
        nearest = min(candidates, key=lambda c: c["x"])

        x_in_roi  = nearest["x"]
        x_in_frame = roi_x1 + x_in_roi
        distance   = distance_to_obstacle(x_in_frame, frame_w)

        # ── Anotar imagen de debug ─────────────────────────────────────────────
        for c in candidates:
            color = (0, 255, 0) if c["type"] == "cactus" else (255, 100, 0)
            cv2.drawContours(debug, [c["contour"]], -1, color, 1)
            cv2.rectangle(debug,
                          (c["x"], c["y"]),
                          (c["x"] + c["w"], c["y"] + c["h"]),
                          color, 1)
            cv2.putText(debug,
                        f"{c['type'][0].upper()} {int(c['area'])}px²",
                        (c["x"], max(c["y"] - 4, 12)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.38, color, 1, cv2.LINE_AA)

        # Resaltar el más cercano
        nc = nearest["contour"]
        cv2.drawContours(debug, [nc], -1, (0, 0, 255), 2)
        cv2.putText(debug,
                    f"NEAREST d={distance}px",
                    (nearest["x"], roi_h - 8),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 255), 1, cv2.LINE_AA)

        return DetectionResult(nearest["type"], distance, x_in_frame, debug)
