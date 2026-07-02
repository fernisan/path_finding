# Dijkstra vs A* vs RRT: comparando 3 algoritmos de planificación de rutas para un robot móvil

### Mismo almacén, mismo punto de partida y de destino — qué elige cada algoritmo y por qué importa

---

## Introducción

Cuando un robot móvil (una AGV de almacén, un robot de reparto, o cualquier plataforma con ROS2 usando el stack de navegación Nav2) tiene que ir de un punto A a un punto B esquivando obstáculos, hay una decisión de diseño que rara vez se cuestiona: **qué algoritmo de planificación de rutas usar**. La respuesta "normal" suele ser una de estas tres: Dijkstra, A* o RRT. Cada una tiene fama de ser "la buena" en distintos círculos, pero pocas veces se ven los tres compitiendo sobre el mismo problema exacto, con números reales encima de la mesa.

Eso es lo que he hecho en este experimento: un robot en un almacén simulado, con estanterías como obstáculos, tiene que llegar de la zona de carga a la zona de destino. Implementé los tres algoritmos desde cero en Python y los enfrenté al mismo problema, midiendo lo que de verdad importa en robótica: **tiempo de cómputo, calidad del camino encontrado, y esfuerzo de búsqueda**.

## El escenario: un almacén con pasillos

El entorno es un rectángulo de 100×60 metros con 5 filas de estanterías formando pasillos, más un obstáculo irregular cerca del destino que obliga a dar un rodeo — a propósito, para que el problema no sea trivial.

![Entorno simulado](images/01_entorno.png)
*El robot debe ir del punto verde (inicio) a la estrella roja (destino) esquivando las estanterías (gris).*

## Los tres algoritmos, en una frase cada uno

- **Dijkstra**: explora el espacio en círculos concéntricos de distancia, sin ninguna intuición sobre dónde está la meta. Exhaustivo, garantiza el camino más corto.
- **A\***: es Dijkstra con una brújula — usa una heurística (la distancia en línea recta a la meta) para priorizar explorar en la dirección correcta. Sigue garantizando el camino más corto, pero mirando muchos menos sitios.
- **RRT** (*Rapidly-exploring Random Tree*): no explora de forma sistemática. Lanza puntos aleatorios por el mapa y hace crecer un árbol hacia ellos, comprobando que no choque con nada. No garantiza el camino más corto — el resultado depende de la suerte de las muestras aleatorias.

## Los resultados

![Comparativa de exploración](images/02_comparativa_exploracion.png)
*Cada punto es un nodo que el algoritmo tuvo que examinar antes de encontrar el camino (línea de color). Dijkstra explora casi toda la zona alcanzable; A* se concentra mucho más hacia la meta; RRT construye un árbol disperso por todo el espacio libre.*

| Algoritmo | Tiempo | Longitud del camino | Nodos explorados/muestreados |
|---|---|---|---|
| **Dijkstra** | 17,1 ms | 128,9 m (óptimo) | 4.554 |
| **A\*** | 14,3 ms | 128,9 m (óptimo) | 2.910 |
| **RRT** (media de 10 ejecuciones) | 115,8 ms | 165,9 m (+28,7%) | 726 |

![Métricas comparativas](images/03_metricas_comparativas.png)

### Lo que dicen los números

- **A\* gana en todo, en este problema.** Encuentra exactamente el mismo camino óptimo que Dijkstra (128,9 m), pero explorando un **36% menos de nodos** — la heurística realmente está evitando trabajo innecesario, no solo de adorno.
- **RRT es, en este caso, el peor de los tres**: más lento (8x más que A*) y con un camino un 28,7% más largo que el óptimo, en promedio.

Esto último merece explicación, porque no es lo que mucha gente esperaría.

## El hallazgo que no esperaba: RRT pierde aquí, y por una razón concreta

Mi intuición inicial era que RRT sería el más rápido, por su fama de "eficiente en espacios grandes". Los números dicen lo contrario en este caso — y el motivo es importante de entender, porque no es que RRT esté mal implementado, es que **este problema no es el que RRT está diseñado para resolver mejor que los demás**.

RRT brilla en espacios de **alta dimensionalidad continua** — por ejemplo, planificar el movimiento de un brazo robótico con 6 grados de libertad, donde discretizar el espacio en una rejilla (como hacen Dijkstra y A*) sería computacionalmente inviable por la "maldición de la dimensionalidad" (una rejilla de 6 dimensiones con resolución razonable tiene miles de millones de celdas). Ahí, muestrear aleatoriamente el espacio en vez de recorrerlo sistemáticamente es la única opción práctica.

Pero este problema es un espacio 2D de tamaño moderado (6.161 celdas en la rejilla) — el peor caso posible para lucimiento de RRT y el mejor caso posible para búsqueda en rejilla. A* puede permitirse examinar miles de celdas en milisegundos porque el espacio es pequeño; RRT, en cambio, tiene que comprobar colisiones contra segmentos de línea en espacio continuo por cada muestra, lo cual es más caro por operación, sin ninguna ventaja de dimensionalidad que lo compense aquí.

### Además, RRT es no determinista — y eso también hay que medirlo

A diferencia de Dijkstra y A* (que siempre dan exactamente el mismo resultado), cada ejecución de RRT depende de la semilla aleatoria. Por eso no medí una sola ejecución, sino **10 ejecuciones con semillas distintas**:

![Variabilidad de RRT](images/04_variabilidad_rrt.png)
*La longitud del camino varía entre 148 m y 183 m según la suerte del muestreo aleatorio — nunca llega a igualar el óptimo de 128,9 m (línea azul discontinua). El tiempo de cómputo varía igual de fuerte, de 57 ms a 206 ms.*

Esto es, en sí mismo, una diferencia práctica importante: si necesitas que tu robot se comporte de forma **predecible y repetible** (por ejemplo, para pruebas de certificación de seguridad), un algoritmo no determinista como RRT añade una complejidad extra que Dijkstra y A* no tienen.

## Entonces, ¿quién gana?

Con los datos de este experimento, para un robot móvil navegando un almacén en 2D:

- **A\* es la elección correcta** en la inmensa mayoría de los casos: mismo resultado óptimo que Dijkstra, con menos esfuerzo de cómputo. De hecho, así es como funciona el planificador global por defecto en Nav2 (el stack de navegación de ROS2).
- **Dijkstra tiene sentido** si necesitas encontrar el camino más corto hacia *múltiples* destinos a la vez desde un mismo origen (por ejemplo, calcular distancias a todos los puntos de recogida de un almacén) — ahí su exploración exhaustiva deja de ser una desventaja y se convierte en la única forma de resolver ese problema distinto.
- **RRT gana cuando el espacio de configuración es de alta dimensión** — brazos robóticos, drones con orientación además de posición, o robots con restricciones cinemáticas complejas — donde discretizar en una rejilla no es viable. Para un robot con ruedas moviéndose en un plano, como en este experimento, no es la mejor herramienta.

La lección general, otra vez, no es "cuál algoritmo es mejor" sino **entender qué problema resuelve mejor cada uno** — y estar dispuesto a medir en vez de asumir, porque a veces (como aquí con RRT) la intuición popular no encaja con el caso concreto que tienes delante.

---

## Código y reproducibilidad

Todo el experimento está implementado en Python puro (sin librerías de robótica externas) y es reproducible con:

```bash
pip install numpy matplotlib

python src/comparar_algoritmos.py       # ejecuta los 3 algoritmos y guarda métricas
python src/generar_mapas.py             # genera el mapa del entorno y la comparativa visual
python src/generar_graficos_metricas.py # genera los gráficos de métricas y variabilidad
```

**Stack usado:** Python · NumPy · Matplotlib

---

*Este proyecto forma parte de una serie de análisis técnicos sobre robótica, datos e IA aplicados a casos reales. Los tres algoritmos están implementados desde cero para este experimento, sin usar librerías de planificación ya existentes, precisamente para poder medir y comparar su comportamiento interno de forma justa.*
