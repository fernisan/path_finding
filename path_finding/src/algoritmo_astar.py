"""
Implementación de A* sobre la misma rejilla de ocupación.

A* añade a Dijkstra una heurística (distancia euclídea al objetivo)
que "guía" la búsqueda hacia la meta, evitando explorar en
direcciones que claramente no llevan a ningún sitio. Con una
heurística admisible, sigue garantizando el camino óptimo, pero
explorando muchos menos nodos.
"""

import heapq
import math
import time
import numpy as np
from algoritmo_dijkstra import vecinos_8


def heuristica(a, b):
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2)


def a_estrella(grid, start_rc, goal_rc):
    n_rows, n_cols = grid.shape
    g_score = np.full((n_rows, n_cols), np.inf)
    g_score[start_rc] = 0.0
    prev = {}
    visitado = np.zeros((n_rows, n_cols), dtype=bool)

    h0 = heuristica(start_rc, goal_rc)
    heap = [(h0, start_rc)]
    nodos_expandidos = 0

    t0 = time.perf_counter()
    while heap:
        f, (r, c) = heapq.heappop(heap)
        if visitado[r, c]:
            continue
        visitado[r, c] = True
        nodos_expandidos += 1

        if (r, c) == goal_rc:
            break

        for nr, nc, coste in vecinos_8(r, c, n_rows, n_cols):
            if not grid[nr, nc] or visitado[nr, nc]:
                continue
            ng = g_score[r, c] + coste
            if ng < g_score[nr, nc]:
                g_score[nr, nc] = ng
                prev[(nr, nc)] = (r, c)
                f_score = ng + heuristica((nr, nc), goal_rc)
                heapq.heappush(heap, (f_score, (nr, nc)))
    t1 = time.perf_counter()

    camino = []
    nodo = goal_rc
    if nodo in prev or nodo == start_rc:
        while nodo != start_rc:
            camino.append(nodo)
            nodo = prev[nodo]
        camino.append(start_rc)
        camino.reverse()

    return {
        "camino": camino,
        "encontrado": len(camino) > 0,
        "longitud": g_score[goal_rc] if g_score[goal_rc] != np.inf else None,
        "nodos_expandidos": nodos_expandidos,
        "visitado": visitado,
        "tiempo_s": t1 - t0,
    }
