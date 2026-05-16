"""
methods/pixel_count.py
MÉTODO 1 — Conteo de Píxeles (Umbralización).

Principio:
  - Se binariza el ROI (fondo blanco → negro, obstáculos oscuros → blanco).
  - Se separa el ROI en banda inferior (cactus) y banda media (pájaro).
  - Se cuenta el número de píxeles blancos en cada banda.
  - Si supera el umbral configurado → se reporta el obstáculo más cercano.

Ventajas : extremadamente rápido, sin dependencias adicionales.
Desventajas: sensible a variaciones de brillo / modo oscuro del navegador.
"""

from __future__ import annotations
import cv2
import numpy as np
import config as cfg
from preprocessing import get_roi_bands, distance_to_obstacle


class DetectionResult:
    """Resultado de detección para un frame."""
    __slots__ = ("obstacle_type", "distance", "x_in_frame", "debug_img")

    def __init__(self,
                 obstacle_type: str | None,
                 distance: int,
                 x_in_frame: int,
                 debug_img: np.ndarray | None = None):
        self.obstacle_type = obstacle_type   # "cactus" | "bird" | None
        self.distance      = distance        # píxeles al dino
        self.x_in_frame    = x_in_frame      # coord X en frame completo
        self.debug_img     = debug_img       # imagen anotada para visualización


class PixelCountDetector:
    """
    Detector de obstáculos basado en conteo de píxeles (Método 1).
    """

    NAME = "Pixel Count"

    def __init__(self):
        self.threshold_cactus = cfg.PIXEL_THRESHOLD_CACTUS
        self.threshold_bird   = cfg.PIXEL_THRESHOLD_BIRD

    def detect(self,
               binary_roi: np.ndarray,
               roi_coords: tuple[int, int, int, int],
               frame_w: int) -> DetectionResult:
        """
        Detecta obstáculos en la imagen binaria del ROI.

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

        # ── Banda de cactus ────────────────────────────────────────────────────
        cy1, cy2 = bands["cactus"]
        cactus_band = binary_roi[cy1:cy2, :]
        cactus_pixels = int(np.count_nonzero(cactus_band))

        # ── Banda de pájaro ────────────────────────────────────────────────────
        by1, by2 = bands["bird"]
        bird_band = binary_roi[by1:by2, :]
        bird_pixels = int(np.count_nonzero(bird_band))

        # ── Clasificación ──────────────────────────────────────────────────────
        obstacle_type = None
        x_in_roi = roi_w  # si no hay obstáculo, distancia máxima

        if cactus_pixels >= self.threshold_cactus:
            obstacle_type = "cactus"
            # Columna más a la izquierda con píxeles en la banda de cactus
            cols = np.any(cactus_band > 0, axis=0)
            nonzero = np.where(cols)[0]
            if len(nonzero) > 0:
                x_in_roi = int(nonzero[0])

        elif bird_pixels >= self.threshold_bird:
            obstacle_type = "bird"
            cols = np.any(bird_band > 0, axis=0)
            nonzero = np.where(cols)[0]
            if len(nonzero) > 0:
                x_in_roi = int(nonzero[0])

        # Coordenada X en frame completo
        x_in_frame = roi_x1 + x_in_roi
        distance   = distance_to_obstacle(x_in_frame, frame_w)

        # ── Imagen de debug ────────────────────────────────────────────────────
        debug = cv2.cvtColor(binary_roi, cv2.COLOR_GRAY2BGR)
        # Bandas coloreadas
        debug[cy1:cy2, :, 1] = debug[cy1:cy2, :, 1] // 2   # verde atenuado en cactus
        debug[by1:by2, :, 0] = debug[by1:by2, :, 0] // 2   # azul atenuado en bird
        if obstacle_type:
            color = (0, 255, 0) if obstacle_type == "cactus" else (255, 100, 0)
            cv2.line(debug, (x_in_roi, 0), (x_in_roi, roi_h), color, 2)
            cv2.putText(debug, f"{obstacle_type} d={distance}px",
                        (max(0, x_in_roi - 60), 18),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.45, color, 1, cv2.LINE_AA)

        return DetectionResult(obstacle_type, distance, x_in_frame, debug)
