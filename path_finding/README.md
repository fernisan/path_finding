# Dijkstra vs A* vs RRT: comparando algoritmos de planificación de rutas

Comparación experimental de 3 algoritmos de planificación de rutas (Dijkstra, A*, RRT) implementados desde cero en Python, enfrentados al mismo problema de navegación de un robot móvil en un almacén simulado con obstáculos.

📄 **Lee el análisis completo en [`articulo.md`](./articulo.md)**

## Resultados

| Algoritmo | Tiempo | Longitud del camino | Nodos explorados/muestreados |
|---|---|---|---|
| Dijkstra | 17,1 ms | 128,9 m (óptimo) | 4.554 |
| A* | 14,3 ms | 128,9 m (óptimo) | 2.910 |
| RRT (media de 10 ejecuciones) | 115,8 ms | 165,9 m (+28,7%) | 726 |

## Estructura del repo

```
├── articulo.md                     # Análisis completo
├── src/
│   ├── entorno.py                  # Definición del mapa/almacén y obstáculos
│   ├── algoritmo_dijkstra.py       # Implementación de Dijkstra sobre rejilla
│   ├── algoritmo_astar.py          # Implementación de A* sobre rejilla
│   ├── algoritmo_rrt.py            # Implementación de RRT en espacio continuo
│   ├── comparar_algoritmos.py      # Ejecuta los 3 algoritmos y mide métricas
│   ├── generar_mapas.py            # Genera el mapa del entorno y la comparativa visual
│   └── generar_graficos_metricas.py # Genera gráficos de métricas y variabilidad
├── images/                         # Imágenes generadas
└── data/
    ├── resultados_paths.json       # Resultados y métricas
    └── estructuras_debug.pkl       # Estructuras auxiliares para las visualizaciones
```

## Cómo ejecutarlo

```bash
pip install numpy matplotlib

python src/comparar_algoritmos.py
python src/generar_mapas.py
python src/generar_graficos_metricas.py
```

## Stack

Python · NumPy · Matplotlib

---

Proyecto de portfolio personal sobre algoritmos de planificación de rutas en robótica móvil.
