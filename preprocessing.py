"""
preprocessing.py
Preprocesamiento de frames y extracción de la Región de Interés (ROI).
"""

from __future__ import annotations
import cv2
import numpy as np
import config as cfg


def to_gray(frame: np.ndarray) -> np.ndarray:
    """Convierte BGR → escala de grises."""
    return cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)


def binarize(gray: np.ndarray, threshold: int = cfg.BINARIZE_THRESHOLD) -> np.ndarray:
    """
    Binarización inversa: los píxeles oscuros (obstáculos) se vuelven blancos.
    El fondo claro del juego se vuelve negro.
    """
    _, binary = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY_INV)
    return binary


def denoise(binary: np.ndarray, ksize: int = 3) -> np.ndarray:
    """Elimina ruido con apertura morfológica."""
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (ksize, ksize))
    return cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)


def preprocess(frame: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """
    Pipeline completo de preprocesamiento.

    Returns
    -------
    gray   : imagen en escala de grises (uint8)
    binary : imagen binarizada y denoisada (uint8, 0 o 255)
    """
    gray   = to_gray(frame)
    binary = binarize(gray)
    binary = denoise(binary)
    return gray, binary


def extract_roi(frame: np.ndarray) -> tuple[np.ndarray, tuple[int, int, int, int]]:
    """
    Extrae la Región de Interés (ROI) del frame.

    Returns
    -------
    roi    : recorte del frame original
    coords : (x1, y1, x2, y2) en coordenadas del frame completo
    """
    h, w = frame.shape[:2]
    x1 = int(w * cfg.ROI_X_START_RATIO)
    x2 = int(w * cfg.ROI_X_END_RATIO)
    y1 = int(h * cfg.ROI_Y_START_RATIO)
    y2 = int(h * cfg.ROI_Y_END_RATIO)
    return frame[y1:y2, x1:x2], (x1, y1, x2, y2)


def get_roi_bands(roi_h: int) -> dict[str, tuple[int, int]]:
    """
    Calcula las bandas verticales dentro del ROI para clasificar obstáculos.

    Returns
    -------
    dict con 'cactus' y 'bird', cada uno con (y_start, y_end) en px del ROI
    """
    cactus_y1 = int(roi_h * cfg.CACTUS_Y_START_RATIO)
    cactus_y2 = int(roi_h * cfg.CACTUS_Y_END_RATIO)
    bird_y1   = int(roi_h * cfg.BIRD_Y_START_RATIO)
    bird_y2   = int(roi_h * cfg.BIRD_Y_END_RATIO)
    return {
        "cactus": (cactus_y1, cactus_y2),
        "bird":   (bird_y1,   bird_y2),
    }


def distance_to_obstacle(obstacle_x: int, frame_w: int) -> int:
    """
    Calcula la distancia horizontal en píxeles entre el dinosaurio
    y el extremo izquierdo del obstáculo en el frame completo.
    """
    dino_x = int(frame_w * cfg.DINO_X_RATIO)
    return max(0, obstacle_x - dino_x)
