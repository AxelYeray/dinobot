# Dino Bot — Manual de Instalación y Uso

Sistema de visión por computadora para jugar automáticamente al dinosaurio de Chrome/Edge.
**Plataforma:** macOS | **Navegador:** Microsoft Edge

---

## Tabla de contenidos

1. [Requisitos del sistema](#1-requisitos-del-sistema)  
2. [Instalación](#2-instalación)  
3. [Permisos en macOS](#3-permisos-en-macos)  
4. [Estructura del proyecto](#4-estructura-del-proyecto)  
5. [Uso rápido](#5-uso-rápido)  
6. [Calibración](#6-calibración)  
7. [Métodos de detección](#7-métodos-de-detección)  
8. [Métricas y resultados](#8-métricas-y-resultados)  
9. [Parámetros y configuración](#9-parámetros-y-configuración)  
10. [Solución de problemas](#10-solución-de-problemas)  

---

## 1. Requisitos del sistema

| Componente | Versión mínima |
|---|---|
| macOS | 12 Monterey o superior |
| Python | 3.10+ |
| Microsoft Edge | Cualquier versión reciente |
| RAM libre | 512 MB |

---

## 2. Instalación

### 2.1 Clonar el repositorio
```bash
git clone https://github.com/TU_USUARIO/dino-bot.git
cd dino-bot
```

### 2.2 Crear entorno virtual (recomendado)
```bash
python3 -m venv venv
source venv/bin/activate
```

### 2.3 Instalar dependencias
```bash
pip install -r requirements.txt
```

Las dependencias son:

| Librería | Uso |
|---|---|
| `opencv-python` | Procesamiento de imágenes y visualización |
| `mss` | Captura de pantalla en tiempo real (macOS) |
| `numpy` | Operaciones matriciales sobre frames |
| `pynput` | Control de teclado (saltar/agacharse) |

---

## 3. Permisos en macOS

macOS requiere permisos explícitos para dos funcionalidades:

### 3.1 Permiso de captura de pantalla
1. Abre **Preferencias del Sistema → Privacidad y Seguridad → Grabación de pantalla**.
2. Agrega tu terminal (Terminal.app, iTerm2, VS Code, etc.).
3. Reinicia la terminal.

### 3.2 Permiso de accesibilidad (control de teclado)
1. Abre **Preferencias del Sistema → Privacidad y Seguridad → Accesibilidad**.
2. Agrega tu terminal.
3. Reinicia la terminal.

> **Nota:** Sin estos permisos, `mss` devolverá capturas en negro y `pynput` no podrá controlar el teclado.

---

## 4. Estructura del proyecto

```
dino_bot/
├── main.py              # Punto de entrada y menú
├── bot.py               # Bucle principal del agente
├── calibration.py       # Pantalla de calibración interactiva
├── capture.py           # Captura de pantalla (mss)
├── preprocessing.py     # Preprocesamiento de frames y ROI
├── controller.py        # Control de teclado (pynput)
├── metrics.py           # Registro de métricas y exportación CSV
├── visualizer.py        # Panel de visualización en tiempo real
├── config.py            # Parámetros configurables
├── requirements.txt     # Dependencias Python
├── game_config.json     # Región calibrada (se genera automáticamente)
├── metrics_log.csv      # Historial de métricas (se genera al correr)
└── methods/
    ├── __init__.py
    ├── pixel_count.py   # Método 1: Conteo de píxeles
    └── contour.py       # Método 2: Detección de contornos
```

---

## 5. Uso rápido

### Menú interactivo (recomendado para la primera vez)
```bash
python main.py
```

Verás un menú con las opciones:
- `[1]` Conteo de Píxeles  
- `[2]` Detección de Contornos  
- `[3]` Benchmark (ejecuta ambos en secuencia)  
- `[C]` Recalibrar  

### Ejecución directa por línea de comandos
```bash
# Método 1 — Pixel Count
python main.py --method 1

# Método 2 — Contour Detection
python main.py --method 2

# Benchmark completo
python main.py --benchmark

# Forzar recalibración antes de ejecutar
python main.py --method 1 --calibrate

# Sin ventana de visualización (más velocidad)
python main.py --method 2 --no-gui
```

---

## 6. Calibración

La calibración define qué parte de la pantalla contiene el canvas del juego.

**Pasos:**
1. Abre Microsoft Edge y navega a `edge://surf` o desconecta el internet para ver la pantalla de error con el dinosaurio.
2. Ejecuta `python main.py --calibrate`.
3. Se abrirá una ventana mostrando tu pantalla completa.
4. **Arrastra con el mouse** para dibujar un rectángulo alrededor del canvas del juego (incluye el suelo y algo de espacio arriba del dinosaurio).
5. Presiona **Enter** o **Espacio** para confirmar la selección.
6. Aparecerá una vista previa con la línea verde marcando la posición del dinosaurio. Presiona **Enter** para aceptar o **R** para recalibrar.

La región se guarda en `game_config.json` y se reutiliza en ejecuciones futuras.

> **Tip:** Calibra con el juego en pausa (pantalla de inicio) para una mejor selección.

---

## 7. Métodos de detección

### Método 1: Conteo de Píxeles (Umbralización)

**Principio:** Convierte el ROI a imagen binaria y cuenta píxeles oscuros en dos bandas:
- Banda inferior (suelo) → cactus
- Banda media (aire) → pájaros

**Regla de decisión:**
- Cactus detectado y distancia ≤ 160 px → **SALTAR** (Espacio)
- Pájaro detectado y distancia ≤ 150 px → **AGACHARSE** (↓)
- Sin obstáculo → **Ninguna acción**

**Ventajas:** Muy rápido (~60 FPS), bajo uso de CPU.  
**Desventajas:** Sensible a variaciones de brillo y modo oscuro.

### Método 2: Detección de Contornos

**Principio:** Busca contornos externos en el ROI binarizado con `cv2.findContours`. Filtra por área mínima y clasifica por posición vertical del centroide.

**Ventajas:** Más robusto ante fondos variados, extrae geometría del obstáculo.  
**Desventajas:** Ligero overhead de CPU respecto al Método 1.

---

## 8. Métricas y resultados

Al terminar cada sesión (Ctrl+C o cerrar ventana con Q) se muestra:

```
==================================================
  RESUMEN — Pixel Count
==================================================
  survival_time_s        : 45.3
  estimated_score        : 453
  total_frames           : 2718
  avg_fps                : 60.0
  current_fps            : 59.8
  jumps                  : 12
  ducks                  : 3
  no_actions             : 2703
  false_positives        : 0
  false_negatives        : 1
==================================================
```

También se genera `metrics_log.csv` con el historial frame a frame:

| Campo | Descripción |
|---|---|
| `timestamp` | Tiempo en segundos desde el inicio |
| `fps` | FPS en ese frame |
| `obstacle_type` | cactus / bird / none |
| `distance` | Distancia en píxeles al obstáculo |
| `action` | jump / duck / none |
| `method` | Nombre del método usado |

---

## 9. Parámetros y configuración

Edita `config.py` para ajustar el comportamiento:

| Parámetro | Default | Descripción |
|---|---|---|
| `JUMP_TRIGGER_DISTANCE` | 160 px | Distancia mínima para saltar |
| `DUCK_TRIGGER_DISTANCE` | 150 px | Distancia mínima para agacharse |
| `PIXEL_THRESHOLD_CACTUS` | 60 px | Mínimo de píxeles para detectar cactus (M1) |
| `PIXEL_THRESHOLD_BIRD` | 30 px | Mínimo de píxeles para detectar pájaro (M1) |
| `CONTOUR_MIN_AREA` | 100 px² | Área mínima de contorno (M2) |
| `BINARIZE_THRESHOLD` | 128 | Umbral de binarización |
| `TARGET_FPS` | 60 | FPS objetivo del bucle |
| `ROI_X_START_RATIO` | 0.13 | Inicio horizontal del ROI (% del ancho) |
| `ROI_X_END_RATIO` | 0.60 | Fin horizontal del ROI |

---

## 10. Solución de problemas

| Problema | Solución |
|---|---|
| La pantalla aparece en negro | Habilitar permiso de Grabación de pantalla en macOS |
| El bot no controla el teclado | Habilitar permiso de Accesibilidad en macOS |
| El bot salta demasiado pronto | Reducir `JUMP_TRIGGER_DISTANCE` en `config.py` |
| El bot no detecta obstáculos | Recalibrar con `--calibrate` y verificar que la ROI cubre el área del juego |
| FPS muy bajos | Usar `--no-gui` para desactivar visualización |
| El juego está en modo oscuro | Ajustar `BINARIZE_THRESHOLD` a un valor más bajo (ej. 100) |
| `ImportError: No module named 'cv2'` | Ejecutar `pip install opencv-python` |

---

*Proyecto Final — Visión y Animación por Computadora*  
*Desarrollado por: Axel Yeray*
