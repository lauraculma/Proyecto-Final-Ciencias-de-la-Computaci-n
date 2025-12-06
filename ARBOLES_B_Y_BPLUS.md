# Implementación de Árboles B y B+ en el Sistema de Transporte

## 📚 Descripción General

Este proyecto implementa **Árboles B y B+** como estructuras de datos activas para el almacenamiento y consulta eficiente del sistema de transporte de Bogotá. No son una demostración aislada - están completamente integrados en las operaciones del sistema.

## 🎯 Uso en el Sistema

Los árboles se cargan automáticamente al iniciar el programa y se usan en:
- **Opción 2:** Búsqueda de estaciones por nombre (Árbol B+)
- **Opción 6:** Búsqueda de conexiones por rango de distancia (Árbol B+)
- **Todo el sistema:** Indexación rápida de estaciones, rutas y conexiones

📘 Ver [USO_ARBOLES_EN_SISTEMA.md](USO_ARBOLES_EN_SISTEMA.md) para detalles de integración

## 🌳 Árbol B (B-Tree)

### Ubicación
`data_structures/btree.py`

### Características
- **Orden**: Configurable (t=3 por defecto)
- **Búsqueda**: O(log n)
- **Inserción**: O(log n)
- **Datos**: Almacenados en todos los nodos (internos y hojas)
- **Uso**: Búsquedas puntuales por ID

### Implementación
```python
class BTreeNode:
    def __init__(self, t, leaf=False):
        self.keys = []      # Lista de claves ordenadas
        self.values = []    # Lista de valores asociados
        self.children = []  # Lista de hijos (nodos)
        self.leaf = leaf    # Indica si es hoja
        self.t = t          # Grado mínimo

class BTree:
    def __init__(self, t=3):
        self.root = BTreeNode(t, leaf=True)
        self.t = t
    
    def insert(self, key, value)
    def search(self, key)
    def traverse(self)
```

### Operaciones Soportadas
1. **Insert**: Inserta clave-valor con división de nodos cuando están llenos
2. **Search**: Búsqueda binaria en cada nodo, recursiva en hijos
3. **Traverse**: Recorrido inorden del árbol

### Caso de Uso en el Proyecto
```python
# Buscar estación por ID (rápido)
cache = TransportDataCache()
station = cache.search_station_by_id(1)
# Retorna: {'id': 1, 'name': 'Portal El Dorado', 'type': 'metro', ...}
```

## 🌲 Árbol B+ (B+ Tree)

### Ubicación
`data_structures/bplus_tree.py`

### Características
- **Orden**: Configurable (order=4 por defecto)
- **Búsqueda**: O(log n)
- **Inserción**: O(log n)
- **Búsqueda por rango**: O(log n + k) donde k = resultados
- **Datos**: Almacenados **solo en hojas**
- **Hojas enlazadas**: Cada hoja tiene puntero a la siguiente (next_leaf)
- **Uso**: Búsquedas, rangos y recorridos secuenciales

### Implementación
```python
class BPlusNode:
    def __init__(self, order, is_leaf=False):
        self.keys = []       # Lista de claves ordenadas
        self.children = []   # Lista de hijos (nodos)
        self.is_leaf = is_leaf
        self.next_leaf = None  # Puntero a siguiente hoja (linked list)
        self.values = []     # Valores (solo en hojas)
        self.order = order

class BPlusTree:
    def __init__(self, order=4):
        self.root = BPlusNode(order, is_leaf=True)
        self.order = order
    
    def insert(self, key, value)
    def search(self, key)
    def range_search(self, start_key, end_key)  # ¡Característica clave!
    def get_all_sorted()
```

### Operaciones Soportadas
1. **Insert**: Inserta en hoja con promoción de claves y división
2. **Search**: Busca en nodos internos, retorna datos de hojas
3. **Range Search**: Encuentra inicio y recorre hojas enlazadas (eficiente)
4. **Get All Sorted**: Recorre hojas enlazadas en O(n) sin recursión

### Caso de Uso en el Proyecto
```python
# Búsqueda por rango de distancias (eficiente)
connections = cache.search_connections_by_distance_range(1.0, 5.0)
# Retorna: [{'distance': 1.04, ...}, {'distance': 1.33, ...}, ...]

# Obtener todas las estaciones ordenadas (eficiente)
stations = cache.get_all_stations_sorted()
# Recorre hojas enlazadas en O(n), sin recursión
```

## 📊 Comparación: Árbol B vs Árbol B+

| Característica          | Árbol B          | Árbol B+         |
|-------------------------|------------------|------------------|
| **Búsqueda**            | O(log n)         | O(log n)         |
| **Inserción**           | O(log n)         | O(log n)         |
| **Datos en internos**   | ✓ Sí             | ✗ No             |
| **Datos solo en hojas** | ✗ No             | ✓ Sí             |
| **Hojas enlazadas**     | ✗ No             | ✓ Sí             |
| **Búsqueda por rango**  | O(n) ineficiente | O(log n + k) eficiente |
| **Recorrido secuencial**| O(n log n)       | O(n) óptimo      |
| **Altura**              | Menor (+ datos)  | Mayor (- datos)  |
| **Uso típico**          | Búsquedas punto  | DB + rangos      |

## 🏗️ Arquitectura del Sistema de Caché

### Módulo Principal
`data_structures/transport_cache.py`

### Clase TransportDataCache
```python
class TransportDataCache:
    def __init__(self):
        # Árbol B para estaciones (por ID)
        self.stations_btree = BTreeIndex(t=3)
        
        # Árbol B+ para estaciones (por nombre)
        self.stations_bplus = BPlusTreeIndex(order=4)
        
        # Árbol B para rutas (por ID)
        self.routes_btree = BTreeIndex(t=3)
        
        # Árbol B+ para rutas (por código)
        self.routes_bplus = BPlusTreeIndex(order=4)
        
        # Árbol B+ para conexiones (por distancia)
        self.connections_bplus = BPlusTreeIndex(order=4)
```

### Métodos Principales

#### 1. load_from_database(db)
Carga datos desde PostgreSQL a los árboles B y B+:
- Lee estaciones, rutas y conexiones
- Inserta en árboles B (por ID)
- Inserta en árboles B+ (por nombre/código/distancia)

#### 2. search_station_by_id(station_id)
Búsqueda en **Árbol B** por ID:
```python
station = cache.search_station_by_id(1)
# O(log n) - Búsqueda directa en B-tree
```

#### 3. search_station_by_name(name)
Búsqueda en **Árbol B+** por nombre:
```python
station = cache.search_station_by_name("Calle 19")
# O(log n) - Búsqueda en B+ tree
```

#### 4. search_connections_by_distance_range(min, max)
Búsqueda por rango en **Árbol B+**:
```python
connections = cache.search_connections_by_distance_range(1.0, 5.0)
# O(log n + k) - Encuentra inicio y recorre hojas enlazadas
```

#### 5. get_all_stations_sorted()
Recorrido secuencial en **Árbol B+**:
```python
stations = cache.get_all_stations_sorted()
# O(n) - Recorre hojas enlazadas sin recursión
```

## 🚀 Demostración de Uso

### 1. El sistema los usa automáticamente
```bash
# Ejecutar aplicación - los árboles se cargan al inicio
python main.py

# Al iniciar verás:
# 🌳 Inicializando índices (Árboles B y B+)...
# ✓ Índices cargados: 32 estaciones, 3 rutas
```

### 2. Verificar funcionamiento
```bash
# Script de verificación
python verify_btrees.py
```

### 3. Tests automatizados
```bash
# Tests completos
python -m tests.test_btrees
```

### 4. Demo standalone (opcional)
```bash
# Demostración detallada
python -m data_structures.transport_cache
```

## 📈 Resultados de la Implementación

### Datos Indexados
```python
from data_structures.transport_cache import initialize_cache
from config.database import SessionLocal

db = SessionLocal()
cache = initialize_cache(db)

# Búsqueda por ID (B-tree)
station = cache.search_station_by_id(1)

# Búsqueda por nombre (B+ tree)
station = cache.search_station_by_name("Calle 19")

# Búsqueda por rango (B+ tree - característica única)
connections = cache.search_connections_by_distance_range(1.0, 5.0)

# Obtener todos ordenados (B+ tree - eficiente)
all_stations = cache.get_all_stations_sorted()

# Estadísticas
cache.print_tree_structure()

db.close()
```

## 📈 Resultados de la Demostración

### Datos Cargados
```
✅ Cargados: 32 estaciones, 3 rutas, 33 conexiones

📊 ESTADÍSTICAS:
  • Árbol B (Estaciones por ID): 32 nodos
  • Árbol B+ (Estaciones por nombre): 32 nodos
  • Árbol B (Rutas por ID): 3 nodos
  • Árbol B+ (Rutas por código): 3 nodos
  • Árbol B+ (Conexiones por distancia): 33 nodos
```

### Ejemplos de Búsqueda

#### 1. Búsqueda en Árbol B (por ID)
```
1️⃣  Búsqueda en Árbol B (Estación por ID=1):
   Algoritmo: Árbol B con búsqueda O(log n)
   ✓ ID 1: Portal El Dorado - metro
   Capacidad: 30000 pasajeros/hora
```

#### 2. Búsqueda en Árbol B+ (por nombre)
```
2️⃣  Búsqueda en Árbol B+ (Estación por nombre='Calle 19'):
   Algoritmo: Árbol B+ con búsqueda O(log n)
   ✓ 'Calle 19': ID=11, Tipo=metro
```

#### 3. Búsqueda por Rango (B+ tree)
```
4️⃣  Búsqueda por RANGO en Árbol B+ (Conexiones 1-5 km):
   Algoritmo: Árbol B+ con range_search() - O(log n + k)
   Ventaja: B+ mantiene hojas enlazadas para recorrido eficiente
   ✓ Encontradas: 24 conexiones en el rango
      1. 1.04 km, Tiempo: 2 min
      2. 1.33 km, Tiempo: 3 min
      3. 1.43 km, Tiempo: 2 min
      ... y 21 más
```

#### 4. Recorrido Secuencial (B+ tree)
```
5️⃣  Recorrido secuencial en Árbol B+ (Estaciones ordenadas):
   Algoritmo: Recorrido de hojas enlazadas - O(n)
   Ventaja: B+ mantiene datos en hojas con enlaces next_leaf
   ✓ Total: 32 estaciones en orden alfabético
      • Av. 1ro de Mayo (metro)
      • Av. Caracas (metro)
      • Av. Jiménez (metro)
      ... y 29 más
```

## 💡 Ventajas de Esta Implementación

### Árbol B
1. **Búsqueda Rápida**: O(log n) para acceso por ID
2. **Eficiencia en Memoria**: Datos distribuidos en todos los nodos
3. **Altura Menor**: Menos niveles que B+ con misma cantidad de datos

### Árbol B+
1. **Búsqueda por Rango**: O(log n + k) gracias a hojas enlazadas
2. **Recorrido Secuencial**: O(n) óptimo sin recursión
3. **Escaneo Completo**: Eficiente para reportes y análisis
4. **Ideal para DB**: Diseño similar a índices de bases de datos

### Combinación B + B+
- **B-tree** para búsquedas puntuales rápidas (IDs)
- **B+ tree** para operaciones avanzadas (rangos, ordenamiento)
- Aprovecha lo mejor de ambos mundos

## 🔬 Casos de Uso Reales

### 1. Búsqueda de Estación por ID (B-tree)
**Escenario**: Usuario selecciona estación desde un dropdown con IDs
```python
station = cache.search_station_by_id(15)
# Rápido: O(log 32) = ~5 comparaciones
```

### 2. Autocompletado de Nombres (B+ tree)
**Escenario**: Usuario escribe nombre y necesita sugerencias ordenadas
```python
all_stations = cache.get_all_stations_sorted()
suggestions = [s for s in all_stations if 'Calle' in s[0]]
# Eficiente: O(n) una vez, luego filtrado en memoria
```

### 3. Conexiones Cercanas (B+ tree)
**Escenario**: Encontrar todas las conexiones entre 2-4 km
```python
connections = cache.search_connections_by_distance_range(2.0, 4.0)
# Eficiente: O(log n + k) donde k son los resultados
# No necesita escanear todas las 33 conexiones
```

### 4. Análisis de Capacidad (B+ tree)
**Escenario**: Reportes de todas las estaciones ordenadas por capacidad
```python
# Insertar en B+ tree con capacidad como clave
# Luego obtener todas ordenadas en O(n)
stations_by_capacity = cache.get_all_stations_sorted()
```

## 🎓 Conceptos Avanzados Implementados

### 1. División de Nodos (Split)
Cuando un nodo alcanza capacidad máxima:
- **B-tree**: División simétrica, clave mediana sube
- **B+ tree**: División en hojas con copia de clave mediana

### 2. Promoción de Claves
- **B-tree**: Clave y valor suben juntos
- **B+ tree**: Solo clave sube (valor queda en hoja)

### 3. Hojas Enlazadas (B+ tree)
```python
current = leftmost_leaf
while current:
    yield current.keys, current.values
    current = current.next_leaf  # Sigue al siguiente
```

### 4. Búsqueda por Rango (B+ tree)
```python
def range_search(self, start, end):
    leaf = find_leaf(start)  # O(log n)
    while leaf and leaf.keys[0] <= end:
        for key, value in leaf.items:
            if start <= key <= end:
                yield (key, value)
        leaf = leaf.next_leaf  # O(k)
```

## 📚 Referencias y Recursos

### Complejidad Temporal
| Operación          | B-tree    | B+ tree   |
|--------------------|-----------|-----------|
| Search             | O(log n)  | O(log n)  |
| Insert             | O(log n)  | O(log n)  |
| Delete             | O(log n)  | O(log n)  |
| Range Search       | O(n)      | O(log n + k) |
| Sequential Scan    | O(n log n)| O(n)      |

### Complejidad Espacial
- **B-tree**: O(n) - datos en todos los nodos
- **B+ tree**: O(n) - datos solo en hojas + índices internos

### Ventana de Nodos
- **B-tree de orden t**: Entre t-1 y 2t-1 claves por nodo
- **B+ tree de orden m**: Entre ⌈m/2⌉-1 y m-1 claves por nodo

## 🛠️ Archivos del Proyecto

```
data_structures/
├── btree.py              # Implementación de Árbol B
├── bplus_tree.py         # Implementación de Árbol B+
└── transport_cache.py    # Sistema de caché con ambos árboles

tests/
└── test_algorithms.py    # Tests para verificar funcionamiento
```

## ✅ Conclusión

Esta implementación demuestra:
1. **Teoría**: Conceptos de Árboles B y B+ según literatura académica
2. **Práctica**: Aplicación real en sistema de transporte de Bogotá
3. **Rendimiento**: Búsquedas O(log n) y rangos O(log n + k)
4. **Diseño**: Arquitectura modular con clases reutilizables

Los árboles B y B+ son fundamentales en sistemas de bases de datos y este proyecto muestra su valor en un contexto real de optimización de transporte.
