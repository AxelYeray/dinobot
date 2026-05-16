"""
methods package - Métodos de detección de obstáculos.
"""
from .pixel_count import PixelCountDetector
from .contour import ContourDetector

__all__ = ["PixelCountDetector", "ContourDetector"]
