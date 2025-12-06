"""
Algoritmo de Dinic para flujo máximo
Más eficiente que Edmonds-Karp
"""
from typing import Dict, List, Optional
from collections import deque
import math


class DinicFlowNetwork:
    """
    Red de flujo optimizada para el algoritmo de Dinic
    """
    
    def __init__(self):
        """Inicializar red de flujo"""
        self.graph = {}     # u -> [(v, capacidad, índice_arista_reversa)]
        self.level = {}     # Niveles en BFS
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
        
        if u not in self.graph:
            self.graph[u] = []
        if v not in self.graph:
            self.graph[v] = []
        
        # Índices de aristas reversas
        idx_forward = len(self.graph[u])
        idx_backward = len(self.graph[v])
        
        # Arista directa
        self.graph[u].append([v, capacity, idx_backward])
        # Arista reversa con capacidad 0
        self.graph[v].append([u, 0, idx_forward])
    
    def bfs(self, source: int, sink: int) -> bool:
        """
        BFS para construir grafo de niveles
        
        Args:
            source: Nodo fuente
            sink: Nodo sumidero
            
        Returns:
            True si existe camino a sink, False si no
        """
        self.level = {node: -1 for node in self.nodes}
        self.level[source] = 0
        
        queue = deque([source])
        
        while queue:
            u = queue.popleft()
            
            for v, capacity, _ in self.graph.get(u, []):
                if self.level[v] < 0 and capacity > 0:
                    self.level[v] = self.level[u] + 1
                    queue.append(v)
        
        return self.level[sink] >= 0
    
    def dfs(self, u: int, sink: int, flow: float, start: List[int]) -> float:
        """
        DFS para enviar flujo a través del grafo de niveles
        
        Args:
            u: Nodo actual
            sink: Nodo sumidero
            flow: Flujo a enviar
            start: Índices de inicio para cada nodo (optimización)
            
        Returns:
            Flujo enviado
        """
        if u == sink:
            return flow
        
        # Explorar aristas desde el último índice visitado
        while start[u] < len(self.graph.get(u, [])):
            edge = self.graph[u][start[u]]
            v, capacity, rev_idx = edge
            
            # Solo usar aristas del grafo de niveles con capacidad residual
            if self.level[v] == self.level[u] + 1 and capacity > 0:
                # Flujo que podemos enviar por esta arista
                min_flow = min(flow, capacity)
                pushed_flow = self.dfs(v, sink, min_flow, start)
                
                if pushed_flow > 0:
                    # Actualizar capacidades
                    edge[1] -= pushed_flow
                    self.graph[v][rev_idx][1] += pushed_flow
                    return pushed_flow
            
            start[u] += 1
        
        return 0


def dinic(network: DinicFlowNetwork, source: int, sink: int) -> float:
    """
    Algoritmo de Dinic para encontrar el flujo máximo.
    
    Complejidad: O(V² * E) en general, O(E * V^(1/2)) para grafos bipartitos
    
    Args:
        network: Red de flujo
        source: Nodo fuente
        sink: Nodo sumidero
        
    Returns:
        Flujo máximo
    """
    max_flow = 0
    
    # Mientras exista camino aumentante
    while network.bfs(source, sink):
        # Inicializar índices de inicio para DFS
        start = {node: 0 for node in network.nodes}
        
        # Enviar flujo mientras sea posible
        while True:
            flow = network.dfs(source, sink, math.inf, start)
            if flow == 0:
                break
            max_flow += flow
    
    return max_flow


def create_dinic_network_from_edges(edges: List[tuple]) -> DinicFlowNetwork:
    """
    Crear red de Dinic desde lista de aristas
    
    Args:
        edges: Lista de tuplas (u, v, capacidad)
        
    Returns:
        Red de flujo para Dinic
    """
    network = DinicFlowNetwork()
    for u, v, capacity in edges:
        network.add_edge(u, v, capacity)
    return network


def get_flow_distribution(network: DinicFlowNetwork) -> Dict[tuple, float]:
    """
    Obtener distribución de flujo después de ejecutar Dinic
    
    Args:
        network: Red de flujo después de ejecutar el algoritmo
        
    Returns:
        Diccionario {(u, v): flujo}
    """
    flows = {}
    
    for u in network.graph:
        for v, remaining_capacity, rev_idx in network.graph[u]:
            # La capacidad original menos la residual es el flujo
            original_capacity = remaining_capacity + network.graph[v][rev_idx][1]
            flow = network.graph[v][rev_idx][1]
            
            if flow > 0:
                flows[(u, v)] = flow
    
    return flows


# Ejemplo de uso
if __name__ == "__main__":
    print("=" * 60)
    print("ALGORITMO DE DINIC - FLUJO MÁXIMO (Optimizado)")
    print("=" * 60)
    
    # Crear red de flujo de ejemplo
    edges = [
        (1, 2, 10),
        (1, 3, 5),
        (2, 3, 15),
        (2, 4, 10),
        (3, 4, 10),
        (3, 5, 5),
        (4, 5, 10),
    ]
    
    network = create_dinic_network_from_edges(edges)
    
    print("\nRed de flujo creada:")
    print(f"Nodos: {sorted(network.nodes)}")
    print(f"Aristas y capacidades:")
    for u in sorted(network.graph.keys()):
        for v, cap, _ in network.graph[u]:
            if cap > 0:
                print(f"  {u} -> {v}: capacidad {cap}")
    
    # Calcular flujo máximo
    source, sink = 1, 5
    
    print(f"\nCalculando flujo máximo de {source} a {sink}...")
    max_flow = dinic(network, source, sink)
    
    print(f"\n{'='*60}")
    print(f"FLUJO MÁXIMO: {max_flow}")
    print(f"{'='*60}")
    
    # Mostrar distribución de flujo
    flows = get_flow_distribution(network)
    print("\nDistribución de flujo:")
    for (u, v), flow in sorted(flows.items()):
        print(f"  {u} -> {v}: {flow}")
    
    # Comparación de eficiencia
    print("\n" + "=" * 60)
    print("COMPARACIÓN:")
    print("  Edmonds-Karp: O(V * E²) - Usa BFS en cada iteración")
    print("  Dinic: O(V² * E) - Usa BFS + múltiples DFS por fase")
    print("  → Dinic es más eficiente para redes grandes")
    print("=" * 60)
