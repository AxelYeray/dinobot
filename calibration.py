"""
calibration.py
Pantalla de calibración: el usuario selecciona la ventana del juego
con cv2.selectROI y el resultado se persiste en config.json.
"""

from __future__ import annotations
import cv2
import numpy as np
from capture import get_full_screenshot
from config import save_region, load_region


_INSTRUCTIONS = [
    "CALIBRACION - Dino Bot",
    "1. Abre Edge con el juego del dinosaurio",
    "2. Arrastra para seleccionar SOLO el canvas del juego",
    "   (incluyendo el suelo y espacio sobre el dino)",
    "3. Pulsa ENTER o ESPACIO para confirmar",
    "   Pulsa C para cancelar",
]


def _draw_instructions(img: np.ndarray) -> np.ndarray:
    """Superpone texto de instrucciones sobre la imagen."""
    overlay = img.copy()
    h, w = overlay.shape[:2]
    # Fondo semitransparente
    cv2.rectangle(overlay, (0, 0), (w, 160), (0, 0, 0), -1)
    result = cv2.addWeighted(overlay, 0.55, img, 0.45, 0)
    for i, line in enumerate(_INSTRUCTIONS):
        color = (0, 255, 255) if i == 0 else (220, 220, 220)
        scale = 0.75 if i == 0 else 0.55
        thickness = 2 if i == 0 else 1
        cv2.putText(result, line, (20, 30 + i * 26),
                    cv2.FONT_HERSHEY_SIMPLEX, scale, color, thickness, cv2.LINE_AA)
    return result


def run_calibration(force: bool = False) -> dict:
    """
    Lanza la pantalla de calibración interactiva.

    Parameters
    ----------
    force : bool
        Si True, ignora la configuración guardada y pide calibrar de nuevo.

    Returns
    -------
    dict : región de captura con claves top, left, width, height
    """
    if not force:
        saved = load_region()
        if saved:
            print(f"[Calibración] Región cargada: {saved}")
            return saved

    print("[Calibración] Capturando pantalla completa...")
    screenshot = get_full_screenshot()
    annotated = _draw_instructions(screenshot)

    # Escalar para que quepa en pantalla si es muy grande
    h, w = annotated.shape[:2]
    max_w, max_h = 1440, 900
    scale = min(max_w / w, max_h / h, 1.0)
    if scale < 1.0:
        display = cv2.resize(annotated, (int(w * scale), int(h * scale)))
    else:
        display = annotated
        scale = 1.0

    win_name = "Calibracion - Dino Bot"
    cv2.namedWindow(win_name, cv2.WINDOW_NORMAL)
    cv2.setWindowProperty(win_name, cv2.WND_PROP_TOPMOST, 1)

    roi = cv2.selectROI(win_name, display, showCrosshair=True, fromCenter=False)
    cv2.destroyAllWindows()

    rx, ry, rw, rh = roi
    if rw == 0 or rh == 0:
        raise ValueError("Calibración cancelada o región inválida.")

    # Ajustar por el factor de escala
    region = {
        "top":    int(ry / scale),
        "left":   int(rx / scale),
        "width":  int(rw / scale),
        "height": int(rh / scale),
    }
    save_region(region)
    print(f"[Calibración] Región guardada: {region}")
    return region


def verify_calibration(region: dict) -> bool:
    """
    Captura un frame con la región dada y muestra una vista previa.
    Devuelve True si el usuario confirma.
    """
    from capture import ScreenCapture
    cap = ScreenCapture(region)
    frame = cap.grab()

    h, w = frame.shape[:2]
    # Dibujar guías
    dino_x = int(w * 0.12)
    cv2.line(frame, (dino_x, 0), (dino_x, h), (0, 255, 0), 2)
    cv2.putText(frame, "Dino ~aqui", (dino_x + 4, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 1)
    cv2.putText(frame, "Confirmar: ENTER  |  Recalibrar: R  |  Salir: ESC",
                (10, h - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)

    cv2.imshow("Vista previa calibracion", frame)
    key = cv2.waitKey(0)
    cv2.destroyAllWindows()
    return key in (13, ord('\r'))   # ENTER
