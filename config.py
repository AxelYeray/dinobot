"""
config.py
Constantes y configuración global del sistema Dino Bot.
"""
from __future__ import annotations

import json
import os

CONFIG_FILE = os.path.join(os.path.dirname(__file__), "game_config.json")

# ── Proporciones relativas a la ventana del juego ──────────────────────────────
# El dinosaurio ocupa aprox. el 12 % izquierdo del canvas
DINO_X_RATIO   = 0.12   # posición X del dino (fracción del ancho)
DINO_Y_RATIO   = 0.78   # posición Y del suelo (fracción del alto)

# Región de interés (ROI) delante del dino
ROI_X_START_RATIO = 0.13   # inicio horizontal del ROI
ROI_X_END_RATIO   = 0.60   # fin horizontal del ROI
ROI_Y_START_RATIO = 0.50   # inicio vertical (cielo + pájaros)
ROI_Y_END_RATIO   = 0.95   # fin vertical   (suelo + cactus)

# Sub-banda para detectar pájaros (zona media del ROI vertical)
BIRD_Y_START_RATIO = 0.50  # dentro del ROI
BIRD_Y_END_RATIO   = 0.70

# Sub-banda para detectar cactus (zona inferior del ROI vertical)
CACTUS_Y_START_RATIO = 0.70
CACTUS_Y_END_RATIO   = 1.00

# ── Umbrales de detección ──────────────────────────────────────────────────────
PIXEL_THRESHOLD_CACTUS  = 60    # Método 1: píxeles oscuros mínimos → cactus
PIXEL_THRESHOLD_BIRD    = 30    # Método 1: píxeles oscuros mínimos → pájaro
CONTOUR_MIN_AREA        = 100   # Método 2: área mínima de contorno (px²)
BINARIZE_THRESHOLD      = 128   # Umbral de binarización (0-255)

# ── Umbrales de decisión ───────────────────────────────────────────────────────
# Distancia horizontal (px en el ROI) a la que se activa la acción
JUMP_TRIGGER_DISTANCE   = 160   # saltar cuando obstáculo está a ≤ N px del dino
DUCK_TRIGGER_DISTANCE   = 150   # agacharse cuando pájaro está a ≤ N px
DUCK_MIN_FRAMES         = 8     # cuántos frames mantener la tecla abajo

# ── Teclas ─────────────────────────────────────────────────────────────────────
JUMP_KEY  = "space"
DUCK_KEY  = "down"

# ── Captura ────────────────────────────────────────────────────────────────────
TARGET_FPS = 60    # FPS objetivo del bucle de captura

# ── Métricas ───────────────────────────────────────────────────────────────────
METRICS_LOG_FILE = os.path.join(os.path.dirname(__file__), "metrics_log.csv")

# ── Ventana de visualización ───────────────────────────────────────────────────
DISPLAY_SCALE   = 1.5    # factor de escala para la ventana de debug
DISPLAY_WIDTH   = 900    # ancho del panel de visualización
DISPLAY_HEIGHT  = 420    # alto del panel de visualización


def save_region(region: dict) -> None:
    """Persiste la región del juego en disco."""
    with open(CONFIG_FILE, "w") as f:
        json.dump(region, f)


def load_region() -> dict | None:
    """Carga la región guardada. Devuelve None si no existe."""
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    return None
