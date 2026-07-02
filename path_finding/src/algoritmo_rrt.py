"""
Implementación de RRT (Rapidly-exploring Random Tree) en el espacio
continuo del almacén (no sobre una rejilla).

A diferencia de Dijkstra/A*, RRT no explora de forma sistemática:
lanza muestras aleatorias por el espacio y va construyendo un árbol
que "crece" hacia ellas, comprobando colisiones con los obstáculos.
Es muy rápido en espacios grandes, pero no garantiza el camino más
corto: el resultado depende del azar (la semilla aleatoria) y suele
dar caminos con zigzags.
"""

import time
import random
import math
from entorno import WIDTH, HEIGHT, is_segment_free, is_inside_obstacle


def distancia(p1, p2):
    return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)


def rrt(start, goal, max_iter=8000, step_size=2.5, goal_radius=2.5,
        goal_bias=0.08, seed=42):
    rng = random.Random(seed)

    nodos = [start]
    padres = {0: None}

    t0 = time.perf_counter()
    encontrado = False
    idx_meta = None

    for it in range(max_iter):
        # Muestreo con sesgo hacia el objetivo
        if rng.random() < goal_bias:
            muestra = goal
        else:
            muestra = (rng.uniform(0, WIDTH), rng.uniform(0, HEIGHT))

        # Nodo más cercano del árbol
        idx_cercano = min(range(len(nodos)),
                           key=lambda i: distancia(nodos[i], muestra))
        cercano = nodos[idx_cercano]

        # Dar un paso de tamaño fijo hacia la muestra
        d = distancia(cercano, muestra)
        if d < 1e-9:
            continue
        ratio = min(step_size / d, 1.0)
        nuevo = (cercano[0] + (muestra[0] - cercano[0]) * ratio,
                 cercano[1] + (muestra[1] - cercano[1]) * ratio)

        if not (0 <= nuevo[0] <= WIDTH and 0 <= nuevo[1] <= HEIGHT):
            continue
        if is_inside_obstacle(*nuevo, margin=0.5):
            continue
        if not is_segment_free(cercano, nuevo, margin=0.5):
            continue

        nodos.append(nuevo)
        padres[len(nodos) - 1] = idx_cercano

        if distancia(nuevo, goal) <= goal_radius:
            if is_segment_free(nuevo, goal, margin=0.5):
                nodos.append(goal)
                padres[len(nodos) - 1] = len(nodos) - 2
                idx_meta = len(nodos) - 1
                encontrado = True
                break

    t1 = time.perf_counter()

    camino = []
    longitud = None
    if encontrado:
        idx = idx_meta
        while idx is not None:
            camino.append(nodos[idx])
            idx = padres[idx]
        camino.reverse()
        longitud = sum(distancia(camino[i], camino[i + 1])
                        for i in range(len(camino) - 1))

    return {
        "camino": camino,
        "encontrado": encontrado,
        "longitud": longitud,
        "nodos_muestreados": len(nodos),
        "todos_los_nodos": nodos,
        "padres": padres,
        "tiempo_s": t1 - t0,
        "iteraciones": it + 1,
    }
