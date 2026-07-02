import sys
sys.path.insert(0, "/home/claude/path_proyecto/src")
import json
import pickle
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
from entorno import OBSTACLES, START, GOAL, WIDTH, HEIGHT

OUT = "/home/claude/path_proyecto/images"


def dibujar_obstaculos(ax):
    for (xmin, ymin, xmax, ymax) in OBSTACLES:
        ax.add_patch(Rectangle((xmin, ymin), xmax - xmin, ymax - ymin,
                                 color="#555", zorder=2))


def mapa_entorno():
    fig, ax = plt.subplots(figsize=(11, 6.6))
    dibujar_obstaculos(ax)
    ax.plot(*START, "o", color="#1a7a4a", markersize=14, zorder=5,
            markeredgecolor="white", markeredgewidth=1.5)
    ax.text(START[0], START[1] - 4, "START", ha="center", fontsize=10,
            fontweight="bold", color="#1a7a4a")
    ax.plot(*GOAL, "*", color="#c0392b", markersize=22, zorder=5,
            markeredgecolor="white", markeredgewidth=1)
    ax.text(GOAL[0], GOAL[1] + 3, "GOAL", ha="center", fontsize=10,
            fontweight="bold", color="#c0392b")
    ax.set_xlim(0, WIDTH)
    ax.set_ylim(0, HEIGHT)
    ax.set_aspect("equal")
    ax.set_title("Simulated warehouse: shelves as obstacles",
                  fontsize=14, fontweight="bold")
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    plt.tight_layout()
    plt.savefig(f"{OUT}/01_entorno.png", dpi=150)
    plt.close()
    print("Mapa del entorno generado")


def mapa_exploracion(ax, visitado, camino_xy, titulo, color_path,
                      color_explored, resolution=1.0):
    n_rows, n_cols = visitado.shape
    ys, xs = np.where(visitado)
    ax.scatter(xs * resolution, ys * resolution, s=1.5, color=color_explored,
               alpha=0.35, zorder=1, label="Nodos explorados")
    dibujar_obstaculos(ax)
    if camino_xy:
        px = [p[0] for p in camino_xy]
        py = [p[1] for p in camino_xy]
        ax.plot(px, py, "-", color=color_path, linewidth=2.5, zorder=4)
    ax.plot(*START, "o", color="#1a7a4a", markersize=9, zorder=5,
            markeredgecolor="white")
    ax.plot(*GOAL, "*", color="#c0392b", markersize=16, zorder=5,
            markeredgecolor="white")
    ax.set_xlim(0, WIDTH)
    ax.set_ylim(0, HEIGHT)
    ax.set_aspect("equal")
    ax.set_title(titulo, fontsize=12, fontweight="bold")
    ax.set_xticks([])
    ax.set_yticks([])


def mapa_rrt(ax, rrt_data, titulo, color_tree, color_path):
    nodos = rrt_data["todos_los_nodos"]
    padres = rrt_data["padres"]
    for idx, p in padres.items():
        if p is None:
            continue
        x1, y1 = nodos[idx]
        x2, y2 = nodos[p]
        ax.plot([x1, x2], [y1, y2], "-", color=color_tree, linewidth=0.5,
                 alpha=0.5, zorder=1)
    dibujar_obstaculos(ax)
    camino = rrt_data["camino"]
    if camino:
        px = [p[0] for p in camino]
        py = [p[1] for p in camino]
        ax.plot(px, py, "-", color=color_path, linewidth=2.5, zorder=4)
    ax.plot(*START, "o", color="#1a7a4a", markersize=9, zorder=5,
            markeredgecolor="white")
    ax.plot(*GOAL, "*", color="#c0392b", markersize=16, zorder=5,
            markeredgecolor="white")
    ax.set_xlim(0, WIDTH)
    ax.set_ylim(0, HEIGHT)
    ax.set_aspect("equal")
    ax.set_title(titulo, fontsize=12, fontweight="bold")
    ax.set_xticks([])
    ax.set_yticks([])


def comparativa_exploracion():
    with open("/home/claude/path_proyecto/data/resultados_paths.json") as f:
        r = json.load(f)
    with open("/home/claude/path_proyecto/data/estructuras_debug.pkl", "rb") as f:
        deb = pickle.load(f)

    fig, axes = plt.subplots(1, 3, figsize=(18, 6.5))

    mapa_exploracion(
        axes[0], deb["dijkstra_visitado"], r["dijkstra"]["camino_xy"],
        f"Dijkstra\n{r['dijkstra']['nodos_expandidos']:,} nodes expanded · "
        f"{r['dijkstra']['tiempo_s']*1000:.1f} ms",
        color_path="#1a4fd8", color_explored="#a8c0f0")

    mapa_exploracion(
        axes[1], deb["astar_visitado"], r["astar"]["camino_xy"],
        f"A*\n{r['astar']['nodos_expandidos']:,} nodes expanded · "
        f"{r['astar']['tiempo_s']*1000:.1f} ms",
        color_path="#1a7a4a", color_explored="#a8e0c0")

    mapa_rrt(
        axes[2], deb["rrt_representativa"],
        f"RRT (representative run)\n"
        f"{deb['rrt_representativa']['nodos_muestreados']:,} nodes sampled · "
        f"{deb['rrt_representativa']['tiempo_s']*1000:.1f} ms",
        color_tree="#c0392b", color_path="#c0392b")

    fig.suptitle("Explored space: Dijkstra vs A* vs RRT (same problem)",
                  fontsize=15, fontweight="bold")
    plt.tight_layout()
    plt.savefig(f"{OUT}/02_comparativa_exploracion.png", dpi=150)
    plt.close()
    print("Comparativa de exploración generada")


if __name__ == "__main__":
    mapa_entorno()
    comparativa_exploracion()
