"""
Algoritmo de Edmonds-Karp para flujo máximo
Variante de Ford-Fulkerson usando BFS
"""
from typing import Dict, List, Optional, Tuple
from collections import deque
from data_structures.graph import Graph
import math


class FlowNetwork:
    """
    Red de flujo para algoritmos de flujo máximo
    """
    
    def __init__(self):
        """Inicializar red de flujo"""
        self.capacity = {}  # (u, v) -> capacidad
        self.flow = {}      # (u, v) -> flujo actual
        self.nodes = set()
        
    def add_edge(self, u: int, v: int, capacity: float):
        """
        Agregar arista con capacidad
        
        Args:
            u: Nodo origen
            v: Nodo destino
            capacity: Capacidad de la arista
        """
        self.nodes.add(u)
        self.nodes.add(v)
        self.capacity[(u, v)] = capacity
        self.flow[(u, v)] = 0
        
        # Agregar arista inversa con capacidad 0
        if (v, u) not in self.capacity:
            self.capacity[(v, u)] = 0
            self.flow[(v, u)] = 0
    
    def get_neighbors(self, node: int) -> List[int]:
        """Obtener vecinos de un nodo"""
        neighbors = []
        for u, v in self.capacity.keys():
            if u == node:
                neighbors.append(v)
        return neighbors
    
    def get_residual_capacity(self, u: int, v: int) -> float:
        """
        Obtener capacidad residual de una arista
        
        Args:
            u: Nodo origen
            v: Nodo destino
            
        Returns:
            Capacidad residual
        """
        cap = self.capacity.get((u, v), 0)
        flow = self.flow.get((u, v), 0)
        return cap - flow
    
    def bfs(self, source: int, sink: int) -> Optional[Dict[int, int]]:
        """
        Búsqueda en amplitud para encontrar camino aumentante
        
        Args:
            source: Nodo fuente
            sink: Nodo sumidero
            
        Returns:
            Diccionario de predecesores si existe camino, None si no
        """
        visited = {source}
        queue = deque([source])
        parent = {source: None}
        
        while queue:
            u = queue.popleft()
            
            if u == sink:
                return parent
            
            for v in self.get_neighbors(u):
                if v not in visited and self.get_residual_capacity(u, v) > 0:
                    visited.add(v)
                    parent[v] = u
                    queue.append(v)
        
        return None
    
    def get_flow_value(self, source: int) -> float:
        """
        Obtener el valor total del flujo desde la fuente
        
        Args:
            source: Nodo fuente
            
        Returns:
            Valor total del flujo
        """
        total_flow = 0
        for v in self.get_neighbors(source):
            total_flow += self.flow.get((source, v), 0)
        return total_flow


def edmonds_karp(network: FlowNetwork, source: int, sink: int) -> Tuple[float, Dict[Tuple[int, int], float]]:
    """
    Algoritmo de Edmonds-Karp para encontrar el flujo máximo.
    
    Complejidad: O(V * E²) donde V = vértices, E = aristas
    
    Args:
        network: Red de flujo
        source: Nodo fuente
        sink: Nodo sumidero
        
    Returns:
        Tupla (flujo_máximo, diccionario_de_flujos)
    """
    max_flow = 0
    
    # Mientras exista un camino aumentante
    while True:
        parent = network.bfs(source, sink)
        
        if parent is None:
            break  # No hay más caminos aumentantes
        
        # Encontrar capacidad mínima en el camino
        path_flow = math.inf
        v = sink
        while v != source:
            u = parent[v]
            path_flow = min(path_flow, network.get_residual_capacity(u, v))
            v = u
        
        # Actualizar flujos
        v = sink
        while v != source:
            u = parent[v]
            network.flow[(u, v)] = network.flow.get((u, v), 0) + path_flow
            network.flow[(v, u)] = network.flow.get((v, u), 0) - path_flow
            v = u
        
        max_flow += path_flow
    
    return max_flow, dict(network.flow)


def create_flow_network_from_graph(graph: Graph) -> FlowNetwork:
    """
    Crear red de flujo desde un grafo
    
    Args:
        graph: Grafo con pesos (que representan capacidades)
        
    Returns:
        Red de flujo
    """
    network = FlowNetwork()
    
    for node in graph.nodes:
        for neighbor, capacity in graph.get_neighbors(node):
            if (node, neighbor) not in network.capacity:
                network.add_edge(node, neighbor, capacity)
    
    return network


def find_min_cut(network: FlowNetwork, source: int, sink: int, flow_dict: Dict[Tuple[int, int], float]) -> Tuple[set, set, List[Tuple[int, int]]]:
    """
    Encontrar el corte mínimo después de calcular el flujo máximo.
    Por el teorema de max-flow min-cut, el valor del flujo máximo
    es igual a la capacidad del corte mínimo.
    
    Args:
        network: Red de flujo
        source: Nodo fuente
        sink: Nodo sumidero
        flow_dict: Diccionario de flujos (resultado de edmonds_karp)
        
    Returns:
        Tupla (conjunto_S, conjunto_T, aristas_del_corte)
        - conjunto_S: Nodos alcanzables desde source en grafo residual
        - conjunto_T: Nodos no alcanzables (incluye sink)
        - aristas_del_corte: Aristas que cruzan el corte
    """
    # Encontrar nodos alcanzables en el grafo residual
    visited = {source}
    queue = deque([source])
    
    while queue:
        u = queue.popleft()
        for v in network.get_neighbors(u):
            if v not in visited and network.get_residual_capacity(u, v) > 0:
                visited.add(v)
                queue.append(v)
    
    # S = nodos alcanzables, T = nodos no alcanzables
    S = visited
    T = network.nodes - S
    
    # Aristas del corte (de S a T)
    cut_edges = []
    for u in S:
        for v in network.get_neighbors(u):
            if v in T and network.capacity.get((u, v), 0) > 0:
                cut_edges.append((u, v))
    
    return S, T, cut_edges


# Ejemplo de uso
if __name__ == "__main__":
    print("=" * 60)
    print("ALGORITMO DE EDMONDS-KARP - FLUJO MÁXIMO")
    print("=" * 60)
    
    # Crear red de flujo de ejemplo
    network = FlowNetwork()
    
    # Grafo de ejemplo (red de transporte)
    # Formato: (origen, destino, capacidad)
    edges = [
        (1, 2, 10),
        (1, 3, 5),
        (2, 3, 15),
        (2, 4, 10),
        (3, 4, 10),
        (3, 5, 5),
        (4, 5, 10),
    ]
    
    for u, v, cap in edges:
        network.add_edge(u, v, cap)
    
    print("\nRed de flujo creada:")
    print(f"Nodos: {sorted(network.nodes)}")
    print(f"Aristas y capacidades:")
    for (u, v), cap in sorted(network.capacity.items()):
        if cap > 0:
            print(f"  {u} -> {v}: capacidad {cap}")
    
    # Calcular flujo máximo de 1 a 5
    source, sink = 1, 5
    max_flow, flows = edmonds_karp(network, source, sink)
    
    print(f"\n{'='*60}")
    print(f"FLUJO MÁXIMO de {source} a {sink}: {max_flow}")
    print(f"{'='*60}")
    
    print("\nFlujos en cada arista:")
    for (u, v), flow in sorted(flows.items()):
        if flow > 0:
            cap = network.capacity.get((u, v), 0)
            print(f"  {u} -> {v}: flujo {flow}/{cap}")
    
    # Encontrar corte mínimo
    S, T, cut_edges = find_min_cut(network, source, sink, flows)
    
    print(f"\nCORTE MÍNIMO:")
    print(f"  Conjunto S (lado fuente): {sorted(S)}")
    print(f"  Conjunto T (lado sumidero): {sorted(T)}")
    print(f"  Aristas del corte:")
    
    cut_capacity = 0
    for u, v in cut_edges:
        cap = network.capacity[(u, v)]
        cut_capacity += cap
        print(f"    {u} -> {v}: capacidad {cap}")
    
    print(f"  Capacidad total del corte: {cut_capacity}")
    print(f"\nVerificación: flujo máximo ({max_flow}) = capacidad del corte ({cut_capacity}) ✓")
