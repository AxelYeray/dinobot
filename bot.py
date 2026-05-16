"""
bot.py
Bucle principal del Dino Bot.

Orquesta: captura → preprocesamiento → detección → decisión → acción → visualización → métricas
"""

from __future__ import annotations
import time
import signal
import sys
import cv2

import config as cfg
from capture import ScreenCapture
from preprocessing import preprocess, extract_roi
from controller import GameController
from metrics import MetricsTracker
from visualizer import Visualizer
from methods.pixel_count import PixelCountDetector
from methods.contour import ContourDetector


_DETECTORS = {
    "1": PixelCountDetector,
    "2": ContourDetector,
}


class DinoBot:
    """
    Agente de control visual para el juego del dinosaurio.

    Parameters
    ----------
    region      : región de captura (devuelta por calibration.run_calibration)
    method      : "1" (Pixel Count) | "2" (Contour Detection)
    show_gui    : mostrar ventana de visualización
    save_csv    : guardar métricas al terminar
    """

    def __init__(self,
                 region: dict,
                 method: str = "1",
                 show_gui: bool = True,
                 save_csv: bool = True):
        self.region   = region
        self.show_gui = show_gui
        self.save_csv = save_csv

        # Componentes
        self.capture    = ScreenCapture(region)
        self.controller = GameController()
        self.detector   = _DETECTORS[method]()
        self.metrics    = MetricsTracker(self.detector.NAME)
        self.viz        = Visualizer() if show_gui else None

        self._running = False

        # Captura de Ctrl+C para terminar limpiamente
        signal.signal(signal.SIGINT, self._on_stop)

    # ── Bucle principal ────────────────────────────────────────────────────────

    def run(self) -> None:
        """Inicia el bot. Bloquea hasta que el usuario detenga la ejecución."""
        print(f"\n[Bot] Método: {self.detector.NAME}")
        print("[Bot] Iniciando en 3 segundos — coloca el foco en Edge…")
        time.sleep(3)
        self.controller.start_game()
        time.sleep(0.5)

        self._running = True
        frame_period = 1.0 / cfg.TARGET_FPS
        print("[Bot] Ejecutando. Pulsa Q en la ventana de visualización para detener.\n")

        while self._running:
            t0 = time.perf_counter()

            # 1. Captura
            frame = self.capture.grab()
            h, w  = frame.shape[:2]

            # 2. Preprocesar
            _, binary = preprocess(frame)

            # 3. Extraer ROI
            roi_frame,  roi_coords = extract_roi(frame)
            roi_binary, _          = extract_roi(binary)

            # 4. Detectar obstáculos
            result = self.detector.detect(roi_binary, roi_coords, w)

            # 5. Decidir y actuar
            action = self.controller.decide(result.obstacle_type, result.distance)

            # 6. Registrar métricas
            self.metrics.record(result.obstacle_type, result.distance, action)

            # 7. Visualizar
            if self.viz is not None:
                keep_running = self.viz.update(
                    frame, result.debug_img, roi_coords,
                    action, result.obstacle_type, result.distance,
                    self.metrics
                )
                if not keep_running:
                    self._running = False

            # 8. Control de velocidad del bucle
            elapsed = time.perf_counter() - t0
            sleep_t = frame_period - elapsed
            if sleep_t > 0:
                time.sleep(sleep_t)

        self._shutdown()

    # ── Cierre ─────────────────────────────────────────────────────────────────

    def _on_stop(self, *_) -> None:
        print("\n[Bot] Señal de interrupción recibida.")
        self._running = False

    def _shutdown(self) -> None:
        self.metrics.print_summary()
        if self.save_csv:
            self.metrics.save_csv()
        if self.viz:
            self.viz.close()
        print("[Bot] Detenido.")
