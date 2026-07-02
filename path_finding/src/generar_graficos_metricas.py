import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "/home/claude/path_proyecto/images"


def metricas_comparativas(r):
    algos = ["Dijkstra", "A*", "RRT\n(media de 10 runs)"]
    colores = ["#1a4fd8", "#1a7a4a", "#c0392b"]

    tiempos_ms = [
        r["dijkstra"]["tiempo_s"] * 1000,
        r["astar"]["tiempo_s"] * 1000,
        r["rrt"]["tiempo_s_medio"] * 1000,
    ]
    longitudes = [
        r["dijkstra"]["longitud"],
        r["astar"]["longitud"],
        r["rrt"]["longitud_media"],
    ]
    nodos = [
        r["dijkstra"]["nodos_expandidos"],
        r["astar"]["nodos_expandidos"],
        r["rrt"]["nodos_muestreados_medio"],
    ]

    fig, axes = plt.subplots(1, 3, figsize=(16, 5))

    bars = axes[0].bar(algos, tiempos_ms, color=colores)
    axes[0].set_ylabel("Tiempo (ms)")
    axes[0].set_title("Tiempo de cómputo")
    for b, v in zip(bars, tiempos_ms):
        axes[0].text(b.get_x() + b.get_width()/2, v + max(tiempos_ms)*0.02,
                     f"{v:.1f} ms", ha="center", fontsize=10, fontweight="bold")

    bars2 = axes[1].bar(algos, longitudes, color=colores)
    axes[1].set_ylabel("Longitud del camino (m)")
    axes[1].set_title("Longitud del camino encontrado")
    axes[1].axhline(longitudes[0], linestyle="--", color="#888", linewidth=1)
    for b, v in zip(bars2, longitudes):
        axes[1].text(b.get_x() + b.get_width()/2, v + max(longitudes)*0.02,
                     f"{v:.1f} m", ha="center", fontsize=10, fontweight="bold")

    bars3 = axes[2].bar(algos, nodos, color=colores)
    axes[2].set_ylabel("Nodos explorados / muestreados")
    axes[2].set_title("Esfuerzo de búsqueda")
    for b, v in zip(bars3, nodos):
        axes[2].text(b.get_x() + b.get_width()/2, v + max(nodos)*0.02,
                     f"{v:,.0f}", ha="center", fontsize=10, fontweight="bold")

    fig.suptitle("Dijkstra vs A* vs RRT — mismo problema, mismo punto de partida y meta",
                  fontsize=14, fontweight="bold")
    plt.tight_layout()
    plt.savefig(f"{OUT}/03_metricas_comparativas.png", dpi=150)
    plt.close()
    print("Gráfico de métricas comparativas generado")


def variabilidad_rrt(r):
    longitudes = r["rrt"]["todas_las_longitudes"]
    tiempos_ms = [t * 1000 for t in r["rrt"]["todos_los_tiempos_s"]]
    longitud_optima = r["dijkstra"]["longitud"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    ax1.boxplot(longitudes, vert=True, widths=0.5,
                patch_artist=True,
                boxprops=dict(facecolor="#f5b7b1"),
                medianprops=dict(color="#c0392b", linewidth=2))
    ax1.scatter([1] * len(longitudes), longitudes, color="#922b21",
                alpha=0.6, zorder=3, s=30)
    ax1.axhline(longitud_optima, linestyle="--", color="#1a4fd8",
                linewidth=1.5, label=f"Óptimo (Dijkstra/A*) = {longitud_optima:.1f} m")
    ax1.set_ylabel("Longitud del camino (m)")
    ax1.set_title("Variabilidad de RRT en 10 ejecuciones\n(misma configuración, distinta semilla aleatoria)")
    ax1.set_xticks([])
    ax1.legend(loc="lower right", fontsize=9)

    ax2.boxplot(tiempos_ms, vert=True, widths=0.5,
                patch_artist=True,
                boxprops=dict(facecolor="#aed6f1"),
                medianprops=dict(color="#1a4fd8", linewidth=2))
    ax2.scatter([1] * len(tiempos_ms), tiempos_ms, color="#1a5276",
                alpha=0.6, zorder=3, s=30)
    ax2.set_ylabel("Tiempo de cómputo (ms)")
    ax2.set_title("Variabilidad del tiempo de RRT\nen las mismas 10 ejecuciones")
    ax2.set_xticks([])

    plt.tight_layout()
    plt.savefig(f"{OUT}/04_variabilidad_rrt.png", dpi=150)
    plt.close()
    print("Gráfico de variabilidad de RRT generado")


if __name__ == "__main__":
    with open("/home/claude/path_proyecto/data/resultados_paths.json") as f:
        r = json.load(f)
    metricas_comparativas(r)
    variabilidad_rrt(r)
