"""
controller.py
Control automatizado del teclado para macOS usando pynput.
Envía eventos de tecla al proceso activo (el navegador Edge).
"""

from __future__ import annotations
import time
import threading
import config as cfg
from pynput.keyboard import Key, Controller as _KeyboardController


class GameController:
    """Controla el dinosaurio enviando pulsaciones de tecla."""

    def __init__(self):
        self._kb             = _KeyboardController()
        self._duck_frames    = 0        # frames restantes de agachado
        self._last_action    = None     # "jump" | "duck" | None
        self._action_lock    = threading.Lock()

    # ── Acciones básicas ───────────────────────────────────────────────────────

    def jump(self) -> None:
        """Pulsa la barra espaciadora (saltar)."""
        with self._action_lock:
            self._kb.press(Key.space)
            time.sleep(0.05)
            self._kb.release(Key.space)
            self._last_action = "jump"

    def duck_start(self) -> None:
        """Mantiene pulsada la flecha abajo (agacharse)."""
        with self._action_lock:
            self._kb.press(Key.down)
            self._duck_frames = cfg.DUCK_MIN_FRAMES
            self._last_action = "duck"

    def duck_end(self) -> None:
        """Suelta la flecha abajo."""
        with self._action_lock:
            self._kb.release(Key.down)
            self._duck_frames = 0

    def start_game(self) -> None:
        """Inicia el juego pulsando espacio (desde la pantalla de inicio)."""
        self._kb.press(Key.space)
        time.sleep(0.1)
        self._kb.release(Key.space)

    # ── Lógica de decisión ─────────────────────────────────────────────────────

    def decide(self, obstacle_type: str | None, distance: int) -> str:
        """
        Aplica la regla de decisión y ejecuta la acción correspondiente.

        Reglas:
          - Si hay cactus y distancia ≤ JUMP_TRIGGER_DISTANCE → saltar.
          - Si hay pájaro  y distancia ≤ DUCK_TRIGGER_DISTANCE → agacharse.
          - De lo contrario → no action.
          - Si estamos agachados y no hay pájaro cercano → soltar flecha abajo.

        Returns
        -------
        str : "jump" | "duck" | "none"
        """
        action = "none"

        if obstacle_type == "cactus" and distance <= cfg.JUMP_TRIGGER_DISTANCE:
            self.jump()
            action = "jump"

        elif obstacle_type == "bird" and distance <= cfg.DUCK_TRIGGER_DISTANCE:
            if self._duck_frames == 0:
                self.duck_start()
            else:
                self._duck_frames -= 1
            action = "duck"

        else:
            # Soltar flecha si ya no hay pájaro cercano
            if self._duck_frames > 0:
                self._duck_frames -= 1
                if self._duck_frames == 0:
                    self.duck_end()

        return action

    @property
    def last_action(self) -> str | None:
        return self._last_action
