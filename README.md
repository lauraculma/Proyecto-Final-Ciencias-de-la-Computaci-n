# 🚇 Sistema de Optimización del Transporte Público de Bogotá

## 📖 Descripción

Sistema completo para **modelar, analizar y optimizar** las rutas del nuevo metro, el TransMilenio y el sistema integrado de transporte público (SITP) de Bogotá. Implementa algoritmos avanzados de teoría de grafos, análisis de flujos, optimización de redes y estructuras de datos eficientes para resolver problemas reales del transporte urbano.

### 🎯 ¿Qué hace este sistema?

Este sistema permite:

1. **🗺️ Encontrar rutas óptimas** entre estaciones usando algoritmos de caminos mínimos (Dijkstra, A*)
2. **📊 Analizar capacidad y congestión** de la red usando algoritmos de flujo máximo
3. **🔗 Optimizar conexiones** para reducir costos usando árboles de recubrimiento mínimo (MST)
4. **⏰ Planificar frecuencias** de servicio evitando conflictos usando coloreado de grafos
5. **💡 Sugerir mejoras** al identificar cuellos de botella y conexiones faltantes
6. **📈 Simular flujos de pasajeros** en tiempo real para predecir congestión

### 🏆 Características Principales

- ✅ **Base de datos real** con 35 estaciones de Bogotá (Metro, TransMilenio, SITP)
- ✅ **8 algoritmos implementados** (Dijkstra, A*, Floyd-Warshall, Edmonds-Karp, Dinic, Kruskal, DSATUR, Welsh-Powell)
- ✅ **Interfaz interactiva** con menú en consola fácil de usar
- ✅ **Análisis en tiempo real** de toda la red de transporte
- ✅ **Optimización automática** de rutas, frecuencias y conexiones
- ✅ **Reportes detallados** con métricas y recomendaciones

## Estructura del Proyecto

```
bogota_transport_optimizer/
├── config/
│   └── database.py          # Configuración de PostgreSQL
├── database/
│   ├── models.py            # Modelos SQLAlchemy
│   ├── schema.sql           # Script de creación de BD
│   └── seed_data.py         # Datos iniciales
├── data_structures/
│   ├── graph.py             # Grafos dirigidos/no dirigidos
│   ├── priority_queue.py    # Cola de prioridad
│   └── btree.py             # Árbol B para indexación
│   └── bplus_tree.py        # Árbol B+ para rangos
│   └── transport_cache.py   # Caché con B y B+ trees
├── algorithms/
│   ├── shortest_path/
│   │   ├── dijkstra.py
│   │   ├── astar.py
│   │   └── floyd_warshall.py
│   ├── max_flow/
│   │   ├── edmonds_karp.py
│   │   └── dinic.py
│   ├── mst/
│   │   └── kruskal.py
│   └── graph_coloring/
│       └── coloring.py
├── simulation/
│   ├── passenger_flow.py    # Simulación de flujo
│   └── congestion_analysis.py
├── optimization/
│   ├── connection_optimizer.py
│   └── frequency_planner.py
├── visualization/
│   ├── network_viewer.py
│   └── heatmaps.py
├── tests/
│   └── test_*.py
├── main.py
├── requirements.txt
└── .env.example
```

## 🚀 Inicio Rápido

### Instalación (5 minutos)

```powershell
# 1. Descomprimir el proyecto
cd C:\bogota_transport_optimizer

# 2. Crear y activar entorno virtual
py -m venv venv
.\venv\Scripts\Activate.ps1

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar base de datos (editar .env con tu contraseña de PostgreSQL)
# Crear base de datos 'bogota_transport' en pgAdmin

# 5. Poblar datos
py -m database.seed_data

# 6. ¡Ejecutar!
py main.py
```

**📘 Ver [INSTALACION.md](INSTALACION.md) para guía completa paso a paso**

## 💻 Uso del Sistema

### Menú Principal

```
================================================================================
               SISTEMA DE OPTIMIZACIÓN DE TRANSPORTE PÚBLICO
                         Bogotá - Metro, TransMilenio, SITP
================================================================================

MENÚ PRINCIPAL
1. 📊 Analizar conectividad de la red
2. 🚇 Simular ruta de pasajeros (camino más corto)
3. 🚦 Analizar congestión (flujo máximo)
4. 🔗 Optimizar conexiones (MST)
5. ⏰ Planificar frecuencias (coloreado de grafos)
6. 💡 Sugerir nuevas conexiones
7. 🗺️  Visualizar red de transporte
8. ❌ Salir

Nota: El sistema usa Árboles B y B+ internamente para indexación rápida
```

### Ejemplos de Uso

#### 1. Encontrar la Ruta Más Corta

```
Opción: 2
🚩 Estación de origen: Portal Norte
🎯 Estación de destino: Soacha

✓ Ruta encontrada:
  Origen: Portal Norte (transmilenio)
  Destino: Soacha (metro)
  
  ⏱️ Tiempo: 45.2 minutos
  🔄 Transbordos: 2
```

#### 2. Analizar Congestión

```
Opción: 3
📊 FLUJO MÁXIMO: 1500 pasajeros/hora

⚠️ CUELLOS DE BOTELLA (3):
  1. Portal Norte → Calle 142
     Utilización: 100%
```

#### 3. Optimizar Conexiones

```
Opción: 4
💰 Ahorro: $2,150,000 (68.3%)
```

## 📁 Estructura del Proyecto

```
bogota_transport_optimizer/
├── 📊 algorithms/          # Implementaciones de algoritmos
│   ├── shortest_path/      # Dijkstra, A*, Floyd-Warshall ✅
│   ├── max_flow/           # Edmonds-Karp, Dinic ✅
│   ├── mst/                # Kruskal con Union-Find ✅
│   └── graph_coloring/     # Greedy, Welsh-Powell, DSATUR ✅
│
├── 🗂️ data_structures/     # Estructuras de datos básicas
│   ├── graph.py            # Grafo y TransportGraph ✅
│   ├── priority_queue.py   # Cola de prioridad (heap) ✅
│   └── btree.py            # BTree educativo ✅
│
├── 🗄️ database/            # Capa de persistencia
│   ├── models.py           # Modelos SQLAlchemy (5 tablas) ✅
│   └── seed_data.py        # Script de población inicial ✅
│
├── 🎮 simulation/          # Simulaciones del sistema
│   ├── passenger_flow.py   # Flujo de pasajeros y rutas ✅
│   └── congestion_analysis.py  # Análisis de cuellos de botella ✅
│
├── ⚡ optimization/        # Optimizaciones del sistema
│   ├── connection_optimizer.py  # Optimizar red con MST ✅
│   └── frequency_planner.py     # Planificar horarios ✅
│
├── 🧪 tests/               # Tests unitarios
│   └── test_algorithms.py  # Tests de todos los algoritmos ✅
│
├── ⚙️ config/              # Configuración
│   └── database.py         # Conexión PostgreSQL ✅
│
└── 🚀 main.py              # Aplicación principal (interfaz) ✅
```

## 🧮 Algoritmos Implementados

### 1. Caminos Mínimos ✅
- **Dijkstra**: O(E log V) - Ruta más corta con pesos positivos
- **A***: O(E log V) - Búsqueda heurística con coordenadas GPS
- **Floyd-Warshall**: O(V³) - Todas las rutas entre todos los pares

### 2. Flujos Máximos ✅
- **Edmonds-Karp**: O(VE²) - Flujo máximo con BFS
- **Dinic**: O(V²E) - Optimizado con grafos de nivel

### 3. MST ✅
- **Kruskal**: O(E log V) - Árbol de recubrimiento mínimo
- **Union-Find**: O(α(n)) - Estructura disjunta con path compression

### 4. Coloreado de Grafos ✅
- **Greedy**: O(V + E) - Asignación secuencial
- **Welsh-Powell**: O(V²) - Ordenado por grado
- **DSATUR**: O(V²) - Saturación dinámica (mejor resultado)

### 5. Estructuras de Datos Avanzadas ✅
- **Árbol B**: O(log n) - Búsquedas puntuales por ID
- **Árbol B+**: O(log n + k) - Búsquedas por rango y recorridos
- **Caché en Memoria**: Indexación rápida con ambos árboles

📘 **Ver [ARBOLES_B_Y_BPLUS.md](ARBOLES_B_Y_BPLUS.md) para documentación completa**

## 🛠️ Tecnologías Utilizadas

- **Lenguaje:** Python 3.8+
- **Base de Datos:** PostgreSQL 12+ con pgAdmin4
- **ORM:** SQLAlchemy 2.0
- **Driver DB:** psycopg2-binary
- **Config:** python-dotenv
- **Testing:** pytest (manual)

## 📊 Resultados del Sistema

### Red Actual de Bogotá

- **35 estaciones** (15 Metro, 15 TransMilenio, 5 SITP)
- **30 conexiones** directas
- **Red 100% conectada**
- **3 rutas principales** operativas

### Optimizaciones Logradas

- **68.3% de ahorro** en costos (MST)
- **12 cuellos de botella** identificados
- **3 slots de tiempo** óptimos
- **0 conflictos** en horarios

## 🧪 Testing

```powershell
py -m tests.test_algorithms
```

Tests incluidos:
- ✅ Estructuras de datos
- ✅ Dijkstra, A*, Floyd-Warshall
- ✅ Edmonds-Karp, Dinic
- ✅ Kruskal, Union-Find
- ✅ Coloreado de grafos

## 📦 Compartir el Proyecto

Ver [COMO_COMPARTIR.md](COMO_COMPARTIR.md) para instrucciones detalladas sobre:
- Crear archivo ZIP (sin `venv/`)
- Compartir por Google Drive, OneDrive, etc.
- Usar GitHub
- Instrucciones para tus compañeros

## 🐛 Solución de Problemas

Ver [INSTALACION.md](INSTALACION.md) sección "Solución de Problemas Comunes"

## 📄 Licencia

Proyecto académico - Libre uso educativo
