"""
Algoritmo A* (A-star) para búsqueda de caminos con heurística
"""
from typing import Dict, List, Optional, Tuple, Callable
from data_structures.priority_queue import MinPriorityQueue
from data_structures.graph import Graph
import math


def astar(
    graph: Graph,
    start: int,
    end: int,
    heuristic: Callable[[int, int], float]
) -> Tuple[Optional[List[int]], float]:
    """
    Algoritmo A* para encontrar el camino más corto usando una heurística.
    
    Args:
        graph: Grafo donde buscar
        start: Nodo inicial
        end: Nodo destino
        heuristic: Función heurística h(nodo_actual, nodo_destino) -> estimación_distancia
        
    Returns:
        Tupla (camino, distancia_real)
        - camino: Lista de nodos del camino, o None si no existe
        - distancia_real: Distancia total real del camino
    """
    # g_score: costo real desde el inicio
    g_score = {node: math.inf for node in graph.nodes}
    g_score[start] = 0
    
    # f_score: costo estimado total (g + h)
    f_score = {node: math.inf for node in graph.nodes}
    f_score[start] = heuristic(start, end)
    
    # Predecesores para reconstruir el camino
    predecessors = {node: None for node in graph.nodes}
    
    # Cola de prioridad (ordenada por f_score)
    pq = MinPriorityQueue()
    pq.push(start, f_score[start])
    
    visited = set()
    
    while not pq.is_empty():
        current, _ = pq.pop()
        
        # Si ya visitamos este nodo, continuar
        if current in visited:
            continue
        
        visited.add(current)
        
        # Si llegamos al destino, reconstruir camino
        if current == end:
            path = []
            node = end
            while node is not None:
                path.append(node)
                node = predecessors[node]
            path.reverse()
            return path, g_score[end]
        
        # Explorar vecinos
        for neighbor, weight in graph.get_neighbors(current):
            if neighbor in visited:
                continue
            
            # Calcular nuevo costo real
            tentative_g_score = g_score[current] + weight
            
            # Si encontramos un mejor camino
            if tentative_g_score < g_score[neighbor]:
                predecessors[neighbor] = current
                g_score[neighbor] = tentative_g_score
                f_score[neighbor] = tentative_g_score + heuristic(neighbor, end)
                pq.push(neighbor, f_score[neighbor])
    
    # No se encontró camino
    return None, math.inf


def euclidean_heuristic(coords: Dict[int, Tuple[float, float]]) -> Callable[[int, int], float]:
    """
    Crear una función heurística basada en distancia euclidiana.
    
    Args:
        coords: Diccionario {nodo: (x, y)} con coordenadas de cada nodo
        
    Returns:
        Función heurística que calcula distancia euclidiana
    """
    def h(node1: int, node2: int) -> float:
        x1, y1 = coords[node1]
        x2, y2 = coords[node2]
        return math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
    return h


def manhattan_heuristic(coords: Dict[int, Tuple[float, float]]) -> Callable[[int, int], float]:
    """
    Crear una función heurística basada en distancia Manhattan.
    
    Args:
        coords: Diccionario {nodo: (x, y)} con coordenadas de cada nodo
        
    Returns:
        Función heurística que calcula distancia Manhattan
    """
    def h(node1: int, node2: int) -> float:
        x1, y1 = coords[node1]
        x2, y2 = coords[node2]
        return abs(x2 - x1) + abs(y2 - y1)
    return h


def haversine_heuristic(coords: Dict[int, Tuple[float, float]]) -> Callable[[int, int], float]:
    """
    Crear una función heurística basada en distancia haversine (para coordenadas geográficas).
    Útil para el sistema de transporte de Bogotá con lat/lon.
    
    Args:
        coords: Diccionario {nodo: (lat, lon)} con coordenadas geográficas
        
    Returns:
        Función heurística que calcula distancia haversine en km
    """
    def h(node1: int, node2: int) -> float:
        lat1, lon1 = coords[node1]
        lat2, lon2 = coords[node2]
        
        # Radio de la Tierra en km
        R = 6371.0
        
        # Convertir a radianes
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        
        # Fórmula haversine
        a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        return R * c
    
    return h


# Ejemplo de uso
if __name__ == "__main__":
    # Crear grafo con coordenadas
    g = Graph(directed=False)
    
    # Coordenadas de nodos (x, y)
    coords = {
        1: (0, 0),
        2: (1, 0),
        3: (1, 1),
        4: (2, 1),
        5: (2, 2),
    }
    
    # Agregar aristas
    edges = [
        (1, 2, 1.0),
        (2, 3, 1.0),
        (3, 4, 1.0),
        (4, 5, 1.0),
        (1, 3, 1.5),
        (2, 4, 1.5),
        (3, 5, 1.5),
    ]
    
    for u, v, w in edges:
        g.add_edge(u, v, w)
    
    print("Grafo creado con coordenadas:")
    for node, coord in coords.items():
        print(f"  Nodo {node}: {coord}")
    print()
    
    # Crear heurística euclidiana
    heuristic = euclidean_heuristic(coords)
    
    # Buscar camino de 1 a 5
    path, distance = astar(g, 1, 5, heuristic)
    print(f"Camino A* de 1 a 5: {path}")
    print(f"Distancia: {distance}")
    
    # Comparar con heurística Manhattan
    heuristic_manhattan = manhattan_heuristic(coords)
    path2, distance2 = astar(g, 1, 5, heuristic_manhattan)
    print(f"\nCon heurística Manhattan:")
    print(f"Camino: {path2}")
    print(f"Distancia: {distance2}")
