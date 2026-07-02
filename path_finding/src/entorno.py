"""
Entorno de simulación: un almacén de 100x60 unidades con estanterías
(obstáculos rectangulares) dispuestas en pasillos, como en un almacén
logístico real. Un robot móvil tiene que ir del punto de partida
(zona de carga) al punto de destino (otra zona del almacén)
esquivando las estanterías.

Este módulo es compartido por los tres algoritmos de planificación
para garantizar que todos resuelven exactamente el mismo problema.
"""

import numpy as np

WIDTH = 100
HEIGHT = 60

START = (5, 5)
GOAL = (95, 55)

# Estanterías: cada una es (x_min, y_min, x_max, y_max)
# Diseñadas como 4 filas de estanterías con pasillos entre ellas,
# más algunos obstáculos irregulares para hacerlo más realista.
OBSTACLES = [
    # Fila 1 de estanterías
    (15, 5, 20, 45),
    (30, 5, 35, 45),
    (45, 5, 50, 45),
    (60, 5, 65, 45),
    (75, 5, 80, 45),
    # Obstáculo irregular (zona de embalaje) arriba a la derecha
    (85, 40, 92, 50),
    # Obstáculo cerca del inicio (mesa de recepción)
    (8, 20, 13, 30),
    # Pared parcial cerca del final para forzar un rodeo
    (55, 48, 90, 52),
]


def is_inside_obstacle(x, y, margin=0.0):
    """Comprueba si un punto (x, y) está dentro de algún obstáculo
    (con un margen de seguridad opcional, útil para el radio del robot)."""
    for (xmin, ymin, xmax, ymax) in OBSTACLES:
        if (xmin - margin) <= x <= (xmax + margin) and \
           (ymin - margin) <= y <= (ymax + margin):
            return True
    return False


def is_segment_free(p1, p2, margin=0.5, steps=30):
    """Comprueba si el segmento entre p1 y p2 no atraviesa ningún
    obstáculo, muestreando puntos intermedios. Usado por RRT."""
    x1, y1 = p1
    x2, y2 = p2
    for i in range(steps + 1):
        t = i / steps
        x = x1 + (x2 - x1) * t
        y = y1 + (y2 - y1) * t
        if is_inside_obstacle(x, y, margin=margin):
            return False
        if not (0 <= x <= WIDTH and 0 <= y <= HEIGHT):
            return False
    return True


def build_grid(resolution=1.0, margin=0.5):
    """Construye una rejilla booleana de ocupación para Dijkstra/A*.
    True = libre, False = ocupado."""
    n_cols = int(WIDTH / resolution) + 1
    n_rows = int(HEIGHT / resolution) + 1
    grid = np.ones((n_rows, n_cols), dtype=bool)
    for row in range(n_rows):
        for col in range(n_cols):
            x = col * resolution
            y = row * resolution
            if is_inside_obstacle(x, y, margin=margin):
                grid[row, col] = False
    return grid, n_rows, n_cols
