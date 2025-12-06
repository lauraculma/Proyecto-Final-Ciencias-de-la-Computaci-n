"""
Algoritmo de Floyd-Warshall para todos los caminos más cortos
"""
from typing import Dict, List, Optional, Tuple
from data_structures.graph import Graph
import math


def floyd_warshall(graph: Graph) -> Tuple[Dict[Tuple[int, int], float], Dict[Tuple[int, int], Optional[int]]]:
    """
    Algoritmo de Floyd-Warshall para encontrar todos los caminos más cortos entre todos los pares de nodos.
    
    Complejidad: O(V³) donde V es el número de vértices
    Puede manejar aristas con pesos negativos (pero no ciclos negativos)
    
    Args:
        graph: Grafo donde buscar (puede ser dirigido o no dirigido)
        
    Returns:
        Tupla (distancias, siguiente_nodo)
        - distancias: Diccionario {(origen, destino): distancia_minima}
        - siguiente_nodo: Diccionario {(origen, destino): siguiente_nodo_en_camino}
    """
    nodes = list(graph.nodes)
    n = len(nodes)
    
    # Crear mapeo de índices
    node_to_idx = {node: idx for idx, node in enumerate(nodes)}
    idx_to_node = {idx: node for idx, node in enumerate(nodes)}
    
    # Inicializar matrices de distancia y siguiente nodo
    dist = [[math.inf] * n for _ in range(n)]
    next_node = [[None] * n for _ in range(n)]
    
    # Inicializar diagonal (distancia de nodo a sí mismo = 0)
    for i in range(n):
        dist[i][i] = 0
        next_node[i][i] = idx_to_node[i]
    
    # Inicializar con aristas directas
    for node in nodes:
        i = node_to_idx[node]
        for neighbor, weight in graph.get_neighbors(node):
            j = node_to_idx[neighbor]
            dist[i][j] = weight
            next_node[i][j] = neighbor
    
    # Algoritmo de Floyd-Warshall
    for k in range(n):
        for i in range(n):
            for j in range(n):
                # Si encontramos un camino más corto pasando por k
                if dist[i][k] + dist[k][j] < dist[i][j]:
                    dist[i][j] = dist[i][k] + dist[k][j]
                    next_node[i][j] = next_node[i][k]
    
    # Convertir matrices a diccionarios
    distances = {}
    next_dict = {}
    
    for i in range(n):
        for j in range(n):
            u = idx_to_node[i]
            v = idx_to_node[j]
            distances[(u, v)] = dist[i][j]
            next_dict[(u, v)] = next_node[i][j]
    
    return distances, next_dict


def reconstruct_path_fw(next_dict: Dict[Tuple[int, int], Optional[int]], start: int, end: int) -> Optional[List[int]]:
    """
    Reconstruir camino usando el diccionario de siguiente_nodo de Floyd-Warshall.
    
    Args:
        next_dict: Diccionario de siguiente nodo
        start: Nodo inicial
        end: Nodo final
        
    Returns:
        Lista de nodos del camino, o None si no existe
    """
    if next_dict.get((start, end)) is None:
        return None
    
    path = [start]
    current = start
    
    while current != end:
        current = next_dict[(current, end)]
        if current is None:
            return None
        path.append(current)
    
    return path


def get_shortest_path_fw(graph: Graph, start: int, end: int) -> Tuple[Optional[List[int]], float]:
    """
    Obtener el camino más corto entre dos nodos usando Floyd-Warshall.
    
    Args:
        graph: Grafo donde buscar
        start: Nodo inicial
        end: Nodo destino
        
    Returns:
        Tupla (camino, distancia)
    """
    distances, next_dict = floyd_warshall(graph)
    path = reconstruct_path_fw(next_dict, start, end)
    distance = distances.get((start, end), math.inf)
    
    return path, distance


def get_all_pairs_shortest_paths(graph: Graph) -> Dict[Tuple[int, int], Tuple[Optional[List[int]], float]]:
    """
    Obtener todos los caminos más cortos entre todos los pares de nodos.
    
    Args:
        graph: Grafo donde buscar
        
    Returns:
        Diccionario {(origen, destino): (camino, distancia)}
    """
    distances, next_dict = floyd_warshall(graph)
    
    result = {}
    for node1 in graph.nodes:
        for node2 in graph.nodes:
            if node1 != node2:
                path = reconstruct_path_fw(next_dict, node1, node2)
                distance = distances[(node1, node2)]
                result[(node1, node2)] = (path, distance)
    
    return result


def has_negative_cycle(graph: Graph) -> bool:
    """
    Detectar si el grafo tiene un ciclo con peso negativo.
    
    Args:
        graph: Grafo a verificar
        
    Returns:
        True si hay ciclo negativo, False en caso contrario
    """
    distances, _ = floyd_warshall(graph)
    
    # Si alguna distancia de un nodo a sí mismo es negativa, hay ciclo negativo
    for node in graph.nodes:
        if distances[(node, node)] < 0:
            return True
    
    return False


def get_diameter(graph: Graph) -> float:
    """
    Calcular el diámetro del grafo (mayor distancia entre cualquier par de nodos).
    
    Args:
        graph: Grafo
        
    Returns:
        Diámetro del grafo
    """
    distances, _ = floyd_warshall(graph)
    
    max_distance = 0
    for node1 in graph.nodes:
        for node2 in graph.nodes:
            if node1 != node2:
                dist = distances[(node1, node2)]
                if dist != math.inf and dist > max_distance:
                    max_distance = dist
    
    return max_distance


def get_center_nodes(graph: Graph) -> List[int]:
    """
    Encontrar los nodos centrales del grafo (nodos con menor excentricidad).
    La excentricidad de un nodo es la mayor distancia a cualquier otro nodo.
    
    Args:
        graph: Grafo
        
    Returns:
        Lista de nodos centrales
    """
    distances, _ = floyd_warshall(graph)
    
    # Calcular excentricidad de cada nodo
    eccentricity = {}
    for node in graph.nodes:
        max_dist = 0
        for other in graph.nodes:
            if node != other:
                dist = distances[(node, other)]
                if dist != math.inf and dist > max_dist:
                    max_dist = dist
        eccentricity[node] = max_dist
    
    # Encontrar mínima excentricidad
    min_ecc = min(eccentricity.values())
    
    # Nodos con excentricidad mínima son los centrales
    center_nodes = [node for node, ecc in eccentricity.items() if ecc == min_ecc]
    
    return center_nodes


# Ejemplo de uso
if __name__ == "__main__":
    # Crear grafo de ejemplo
    g = Graph(directed=False)
    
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
    
    print("Ejecutando Floyd-Warshall...")
    print()
    
    # Calcular todos los caminos
    all_paths = get_all_pairs_shortest_paths(g)
    
    print("Algunos caminos más cortos:")
    for (start, end), (path, dist) in list(all_paths.items())[:5]:
        print(f"  {start} -> {end}: {path} (distancia: {dist})")
    
    print()
    print(f"Diámetro del grafo: {get_diameter(g)}")
    print(f"Nodos centrales: {get_center_nodes(g)}")
    
    # Verificar ciclos negativos
    print(f"\n¿Tiene ciclos negativos?: {has_negative_cycle(g)}")
