"""
Implementación de Dijkstra sobre una rejilla de ocupación (8-conectada).

Dijkstra explora el espacio en orden estricto de distancia acumulada,
sin ninguna guía hacia el objetivo: es exhaustivo y garantiza el
camino más corto, pero a costa de explorar muchos más nodos de los
estrictamente necesarios.
"""

import heapq
import math
import time
import numpy as np


def vecinos_8(row, col, n_rows, n_cols):
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            nr, nc = row + dr, col + dc
            if 0 <= nr < n_rows and 0 <= nc < n_cols:
                coste = math.sqrt(2) if dr != 0 and dc != 0 else 1.0
                yield nr, nc, coste


def dijkstra(grid, start_rc, goal_rc):
    n_rows, n_cols = grid.shape
    dist = np.full((n_rows, n_cols), np.inf)
    dist[start_rc] = 0.0
    prev = {}
    visitado = np.zeros((n_rows, n_cols), dtype=bool)

    heap = [(0.0, start_rc)]
    nodos_expandidos = 0

    t0 = time.perf_counter()
    while heap:
        d, (r, c) = heapq.heappop(heap)
        if visitado[r, c]:
            continue
        visitado[r, c] = True
        nodos_expandidos += 1

        if (r, c) == goal_rc:
            break

        for nr, nc, coste in vecinos_8(r, c, n_rows, n_cols):
            if not grid[nr, nc] or visitado[nr, nc]:
                continue
            nd = d + coste
            if nd < dist[nr, nc]:
                dist[nr, nc] = nd
                prev[(nr, nc)] = (r, c)
                heapq.heappush(heap, (nd, (nr, nc)))
    t1 = time.perf_counter()

    # Reconstruir camino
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
        "longitud": dist[goal_rc] if dist[goal_rc] != np.inf else None,
        "nodos_expandidos": nodos_expandidos,
        "visitado": visitado,
        "tiempo_s": t1 - t0,
    }
