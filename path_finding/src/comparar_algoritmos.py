"""
Ejecuta los tres algoritmos de planificación (Dijkstra, A*, RRT)
sobre el mismo entorno y con el mismo punto de inicio/destino, y
guarda todos los resultados y métricas para generar después las
imágenes del artículo.
"""

import sys
import json
sys.path.insert(0, "/home/claude/path_proyecto/src")

from entorno import build_grid, START, GOAL
from algoritmo_dijkstra import dijkstra
from algoritmo_astar import a_estrella
from algoritmo_rrt import rrt

RESOLUTION = 1.0


def rc_to_xy(rc, resolution=RESOLUTION):
    row, col = rc
    return (col * resolution, row * resolution)


def xy_to_rc(xy, resolution=RESOLUTION):
    x, y = xy
    return (int(round(y / resolution)), int(round(x / resolution)))


def ejecutar_todo():
    grid, n_rows, n_cols = build_grid(resolution=RESOLUTION, margin=0.5)
    start_rc = xy_to_rc(START)
    goal_rc = xy_to_rc(GOAL)

    print(f"Rejilla: {n_rows} x {n_cols} = {n_rows*n_cols:,} celdas")
    print(f"Inicio: {START} -> celda {start_rc}")
    print(f"Meta: {GOAL} -> celda {goal_rc}")
    print()

    # --- Dijkstra ---
    res_dij = dijkstra(grid, start_rc, goal_rc)
    camino_dij_xy = [rc_to_xy(rc) for rc in res_dij["camino"]]
    print(f"Dijkstra: {res_dij['tiempo_s']*1000:.2f} ms | "
          f"longitud={res_dij['longitud']:.2f} | "
          f"nodos expandidos={res_dij['nodos_expandidos']:,}")

    # --- A* ---
    res_astar = a_estrella(grid, start_rc, goal_rc)
    camino_astar_xy = [rc_to_xy(rc) for rc in res_astar["camino"]]
    print(f"A*:       {res_astar['tiempo_s']*1000:.2f} ms | "
          f"longitud={res_astar['longitud']:.2f} | "
          f"nodos expandidos={res_astar['nodos_expandidos']:,}")

    # --- RRT --- (promediamos varias semillas porque es un algoritmo
    # aleatorio, y el resultado de una sola ejecución puede no ser
    # representativo)
    resultados_rrt = []
    for seed in range(10):
        r = rrt(START, GOAL, max_iter=15000, step_size=2.5,
                goal_radius=2.5, goal_bias=0.08, seed=seed)
        resultados_rrt.append(r)
        estado = "OK" if r["encontrado"] else "FALLÓ"
        print(f"  RRT seed={seed}: {estado} | "
              f"{r['tiempo_s']*1000:.2f} ms | "
              f"longitud={r['longitud']} | "
              f"nodos={r['nodos_muestreados']}")

    exitosos = [r for r in resultados_rrt if r["encontrado"]]
    rrt_tiempo_medio = sum(r["tiempo_s"] for r in exitosos) / len(exitosos)
    rrt_longitud_media = sum(r["longitud"] for r in exitosos) / len(exitosos)
    rrt_nodos_medio = sum(r["nodos_muestreados"] for r in exitosos) / len(exitosos)
    # Nos quedamos con la ejecución "mediana" en longitud para visualizarla
    rrt_representativa = sorted(exitosos, key=lambda r: r["longitud"])[len(exitosos)//2]

    print(f"\nRRT (media de {len(exitosos)}/10 ejecuciones exitosas): "
          f"{rrt_tiempo_medio*1000:.2f} ms | "
          f"longitud media={rrt_longitud_media:.2f} | "
          f"nodos medios={rrt_nodos_medio:.0f}")

    print(f"\nDijkstra encontró la ruta óptima: {res_dij['longitud']:.2f}")
    print(f"A* encontró la misma ruta óptima: {res_astar['longitud']:.2f}")
    print(f"RRT (media) fue un {(rrt_longitud_media/res_dij['longitud']-1)*100:.1f}% "
          f"más larga que la óptima")

    resultados = {
        "dijkstra": {
            "tiempo_s": res_dij["tiempo_s"],
            "longitud": res_dij["longitud"],
            "nodos_expandidos": res_dij["nodos_expandidos"],
            "camino_xy": camino_dij_xy,
        },
        "astar": {
            "tiempo_s": res_astar["tiempo_s"],
            "longitud": res_astar["longitud"],
            "nodos_expandidos": res_astar["nodos_expandidos"],
            "camino_xy": camino_astar_xy,
        },
        "rrt": {
            "tiempo_s_medio": rrt_tiempo_medio,
            "longitud_media": rrt_longitud_media,
            "nodos_muestreados_medio": rrt_nodos_medio,
            "n_ejecuciones_exitosas": len(exitosos),
            "n_ejecuciones_totales": len(resultados_rrt),
            "camino_representativo_xy": rrt_representativa["camino"],
            "todas_las_longitudes": [r["longitud"] for r in exitosos],
            "todos_los_tiempos_s": [r["tiempo_s"] for r in exitosos],
            "todos_los_nodos": [r["nodos_muestreados"] for r in exitosos],
        },
        "grid_shape": [n_rows, n_cols],
        "start": START,
        "goal": GOAL,
    }

    with open("/home/claude/path_proyecto/data/resultados_paths.json", "w") as f:
        json.dump(resultados, f, indent=2)

    # También guardamos las estructuras "visitado" y el árbol de RRT
    # representativo para poder dibujarlos (no van al JSON por tamaño/tipo)
    import pickle
    with open("/home/claude/path_proyecto/data/estructuras_debug.pkl", "wb") as f:
        pickle.dump({
            "dijkstra_visitado": res_dij["visitado"],
            "astar_visitado": res_astar["visitado"],
            "rrt_representativa": rrt_representativa,
            "grid": grid,
        }, f)

    return resultados


if __name__ == "__main__":
    ejecutar_todo()
