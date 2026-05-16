"""
main.py
Punto de entrada del sistema Dino Bot.

Uso:
    python main.py                      → menú interactivo
    python main.py --method 1           → Pixel Count, sin recalibrar
    python main.py --method 2           → Contour Detection, sin recalibrar
    python main.py --calibrate          → fuerza recalibración
    python main.py --method 1 2         → ejecuta ambos métodos en secuencia
    python main.py --no-gui             → sin ventana de visualización
    python main.py --benchmark          → ejecuta ambos y muestra tabla comparativa
"""

from __future__ import annotations
import argparse
import sys
import time

from calibration import run_calibration, verify_calibration
from bot import DinoBot


# ── CLI ────────────────────────────────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Dino Bot — Sistema de visión por computadora para el juego del dinosaurio"
    )
    p.add_argument("--method", nargs="+", choices=["1", "2"],
                   default=None,
                   help="Método(s) de detección: 1=Pixel Count  2=Contour Detection")
    p.add_argument("--calibrate", action="store_true",
                   help="Fuerza una nueva calibración antes de ejecutar")
    p.add_argument("--no-gui", action="store_true",
                   help="Desactiva la ventana de visualización")
    p.add_argument("--no-csv", action="store_true",
                   help="No guardar CSV de métricas al finalizar")
    p.add_argument("--benchmark", action="store_true",
                   help="Ejecuta ambos métodos y muestra tabla comparativa")
    return p.parse_args()


# ── Menú interactivo ───────────────────────────────────────────────────────────

def interactive_menu() -> tuple[list[str], bool, bool]:
    print("\n" + "╔" + "═" * 48 + "╗")
    print("║        DINO BOT — Visión por Computadora       ║")
    print("╠" + "═" * 48 + "╣")
    print("║  Métodos disponibles:                          ║")
    print("║  [1] Conteo de Píxeles (Umbralización)         ║")
    print("║  [2] Detección de Contornos                    ║")
    print("║  [3] Benchmark (ambos métodos en secuencia)    ║")
    print("║  [C] Recalibrar ventana del juego              ║")
    print("║  [Q] Salir                                     ║")
    print("╚" + "═" * 48 + "╝")

    choice = input("\nSelecciona una opción: ").strip().upper()

    if choice == "Q":
        sys.exit(0)
    elif choice == "C":
        return [], True, False       # solo calibrar
    elif choice == "3":
        return ["1", "2"], False, True
    elif choice in ("1", "2"):
        return [choice], False, False
    else:
        print("Opción no válida.")
        return interactive_menu()


# ── Comparativa ────────────────────────────────────────────────────────────────

def print_comparison(summaries: list[dict]) -> None:
    if len(summaries) < 2:
        return
    print("\n" + "=" * 65)
    print("  TABLA COMPARATIVA DE MÉTODOS")
    print("=" * 65)
    keys = ["survival_time_s", "estimated_score", "avg_fps",
            "false_positives", "false_negatives", "jumps", "ducks"]
    labels = ["Supervivencia (s)", "Score Estimado", "FPS promedio",
              "Falsos Positivos", "Falsos Negativos", "Saltos", "Agachadas"]
    header = f"{'Métrica':<22}" + "".join(f"{s['method']:<22}" for s in summaries)
    print(header)
    print("-" * 65)
    for key, label in zip(keys, labels):
        row = f"{label:<22}"
        for s in summaries:
            row += f"{str(s.get(key, '-')):<22}"
        print(row)
    print("=" * 65 + "\n")


# ── Punto de entrada ───────────────────────────────────────────────────────────

def main() -> None:
    args = parse_args()

    # Determinar opciones desde CLI o menú
    if args.benchmark:
        methods  = ["1", "2"]
        recalib  = args.calibrate
        show_gui = not args.no_gui
    elif args.method:
        methods  = args.method
        recalib  = args.calibrate
        show_gui = not args.no_gui
    else:
        # Menú interactivo
        methods, only_calibrate, _ = interactive_menu()
        recalib  = only_calibrate or args.calibrate
        show_gui = True

    # Calibración
    region = run_calibration(force=recalib)
    if not verify_calibration(region):
        print("[Main] Recalibrando…")
        region = run_calibration(force=True)

    # Ejecutar método(s)
    summaries = []
    for method in methods:
        print(f"\n[Main] ── Ejecutando Método {method} ──")
        bot = DinoBot(
            region   = region,
            method   = method,
            show_gui = show_gui,
            save_csv = not args.no_csv,
        )
        bot.run()
        summaries.append(bot.metrics.summary())

        if len(methods) > 1:
            print("\n[Main] Preparando siguiente método en 5 segundos…")
            time.sleep(5)

    if len(summaries) > 1:
        print_comparison(summaries)


if __name__ == "__main__":
    main()
