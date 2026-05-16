"""
capture.py
Captura de pantalla en tiempo real usando mss (macOS compatible).
"""

from __future__ import annotations
import numpy as np
import cv2
import mss
import mss.tools
from typing import Optional


class ScreenCapture:
    """
    Captura frames de una región de la pantalla.
    Compatible con múltiples monitores y distintas resoluciones.
    """

    def __init__(self, region: dict):
        """
        Parameters
        ----------
        region : dict
            Diccionario con claves 'top', 'left', 'width', 'height'
            en coordenadas absolutas de pantalla.
        """
        self._region = region
        self._sct = mss.mss()

    def update_region(self, region: dict) -> None:
        """Actualiza la región de captura (útil tras cambio de resolución)."""
        self._region = region

    def grab(self) -> np.ndarray:
        """
        Captura un frame y lo devuelve como array BGR (uint8).
        """
        shot = self._sct.grab(self._region)
        # mss devuelve BGRA; convertimos a BGR
        frame = np.array(shot, dtype=np.uint8)
        return cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)

    @property
    def region(self) -> dict:
        return self._region

    def __del__(self):
        try:
            self._sct.close()
        except Exception:
            pass


def get_full_screenshot() -> np.ndarray:
    """Captura la pantalla completa (monitor primario) como BGR."""
    with mss.mss() as sct:
        monitor = sct.monitors[1]   # monitor[0] = todos; monitor[1] = primario
        shot = sct.grab(monitor)
        frame = np.array(shot, dtype=np.uint8)
        return cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
