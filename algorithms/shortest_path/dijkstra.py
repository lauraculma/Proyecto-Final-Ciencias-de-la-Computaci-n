"""
Algoritmo de Dijkstra para encontrar el camino más corto
"""
from typing import Dict, List, Optional, Tuple
from data_structures.priority_queue import MinPriorityQueue
from data_structures.graph import Graph
import math


def dijkstra(graph: Graph, start: int, end: Optional[int] = None) -> Tuple[Dict[int, float], Dict[int, Optional[int]]]:
    """
    Algoritmo de Dijkstra para encontrar los caminos más cortos desde un nodo origen.
    
    Args:
        graph: Grafo donde buscar
        start: Nodo inicial
        end: Nodo destino (opcional, si se especifica se puede terminar temprano)
        
    Returns:
        Tupla de (distancias, predecesores)
        - distancias: Diccionario {nodo: distancia_desde_inicio}
        - predecesores: Diccionario {nodo: nodo_previo_en_camino}
    """
    # Inicializar estructuras
    distances = {node: math.inf for node in graph.nodes}
    distances[start] = 0
    predecessors = {node: None for node in graph.nodes}
    
    # Cola de prioridad
    pq = MinPriorityQueue()
    pq.push(start, 0)
    
    visited = set()
    
    while not pq.is_empty():
        current, current_dist = pq.pop()
        
        # Si ya fue visitado, continuar
        if current in visited:
            continue
        
        visited.add(current)
        
        # Si llegamos al destino, podemos terminar (optimización)
        if end is not None and current == end:
            break
        
        # Explorar vecinos
        for neighbor, weight in graph.get_neighbors(current):
            if neighbor in visited:
                continue
            
            # Calcular nueva distancia
            new_distance = distances[current] + weight
            
            # Si encontramos un camino más corto, actualizar
            if new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                predecessors[neighbor] = current
                pq.push(neighbor, new_distance)
    
    return distances, predecessors


def reconstruct_path(predecessors: Dict[int, Optional[int]], start: int, end: int) -> Optional[List[int]]:
    """
    Reconstruir el camino desde el inicio hasta el final usando los predecesores.
    
    Args:
        predecessors: Diccionario de predecesores del algoritmo de Dijkstra
        start: Nodo inicial
        end: Nodo final
        
    Returns:
        Lista de nodos que forman el camino, o None si no hay camino
    """
    if predecessors[end] is None and start != end:
        return None  # No hay camino
    
    path = []
    current = end
    
    while current is not None:
        path.append(current)
        current = predecessors[current]
    
    path.reverse()
    
    # Verificar que el camino comienza en start
    if path[0] != start:
        return None
    
    return path


def shortest_path(graph: Graph, start: int, end: int) -> Tuple[Optional[List[int]], float]:
    """
    Encontrar el camino más corto entre dos nodos.
    
    Args:
        graph: Grafo donde buscar
        start: Nodo inicial
        end: Nodo destino
        
    Returns:
        Tupla (camino, distancia)
        - camino: Lista de nodos del camino, o None si no existe
        - distancia: Distancia total del camino, o inf si no existe
    """
    distances, predecessors = dijkstra(graph, start, end)
    
    path = reconstruct_path(predecessors, start, end)
    distance = distances[end]
    
    return path, distance


def all_shortest_paths(graph: Graph, start: int) -> Tuple[Dict[int, Optional[List[int]]], Dict[int, float]]:
    """
    Encontrar todos los caminos más cortos desde un nodo inicial.
    
    Args:
        graph: Grafo donde buscar
        start: Nodo inicial
        
    Returns:
        Tupla (caminos, distancias)
        - caminos: Diccionario {nodo_destino: camino}
        - distancias: Diccionario {nodo_destino: distancia}
    """
    distances, predecessors = dijkstra(graph, start)
    
    paths = {}
    for node in graph.nodes:
        if node == start:
            paths[node] = [start]
        else:
            paths[node] = reconstruct_path(predecessors, start, node)
    
    return paths, distances


# Ejemplo de uso
if __name__ == "__main__":
    # Crear un grafo de ejemplo
    g = Graph(directed=False)
    
    # Agregar nodos y aristas
    edges = [
        (1, 2, 4),
        (1, 3, 2),
        (2, 3, 1),
        (2, 4, 5),
        (3, 4, 8),
        (3, 5, 10),
        (4, 5, 2),
    ]
    
    for u, v, w in edges:
        g.add_edge(u, v, w)
    
    print("Grafo creado:")
    print(g)
    print()
    
    # Encontrar camino más corto de 1 a 5
    path, dist = shortest_path(g, 1, 5)
    print(f"Camino más corto de 1 a 5: {path}")
    print(f"Distancia: {dist}")
    print()
    
    # Todos los caminos desde 1
    paths, distances = all_shortest_paths(g, 1)
    print("Todos los caminos más cortos desde nodo 1:")
    for node in sorted(g.nodes):
        print(f"  Hacia {node}: {paths[node]} (distancia: {distances[node]})")
