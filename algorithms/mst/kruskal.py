"""
Algoritmo de Kruskal para Árbol de Recubrimiento Mínimo (MST)
Usa Union-Find (Disjoint Set Union) para detección de ciclos
"""
from typing import List, Tuple, Set
from data_structures.graph import Graph


class UnionFind:
    """
    Estructura Union-Find (Disjoint Set Union) para detección de ciclos
    """
    
    def __init__(self, nodes: Set[int]):
        """
        Inicializar estructura Union-Find
        
        Args:
            nodes: Conjunto de nodos
        """
        self.parent = {node: node for node in nodes}
        self.rank = {node: 0 for node in nodes}
    
    def find(self, node: int) -> int:
        """
        Encontrar representante del conjunto (con compresión de camino)
        
        Args:
            node: Nodo a buscar
            
        Returns:
            Representante del conjunto
        """
        if self.parent[node] != node:
            self.parent[node] = self.find(self.parent[node])
        return self.parent[node]
    
    def union(self, node1: int, node2: int) -> bool:
        """
        Unir dos conjuntos (por rango)
        
        Args:
            node1: Primer nodo
            node2: Segundo nodo
            
        Returns:
            True si se unieron, False si ya estaban en el mismo conjunto
        """
        root1 = self.find(node1)
        root2 = self.find(node2)
        
        if root1 == root2:
            return False  # Ya están en el mismo conjunto
        
        # Union por rango
        if self.rank[root1] < self.rank[root2]:
            self.parent[root1] = root2
        elif self.rank[root1] > self.rank[root2]:
            self.parent[root2] = root1
        else:
            self.parent[root2] = root1
            self.rank[root1] += 1
        
        return True


def kruskal(graph: Graph) -> Tuple[List[Tuple[int, int, float]], float]:
    """
    Algoritmo de Kruskal para encontrar el Árbol de Recubrimiento Mínimo.
    
    Complejidad: O(E log E) donde E es el número de aristas
    
    Args:
        graph: Grafo no dirigido y conexo
        
    Returns:
        Tupla (aristas_mst, peso_total)
        - aristas_mst: Lista de aristas del MST [(u, v, peso), ...]
        - peso_total: Peso total del MST
    """
    if graph.directed:
        raise ValueError("El grafo debe ser no dirigido para Kruskal")
    
    # Obtener todas las aristas y ordenar por peso
    edges = graph.get_all_edges()
    edges.sort(key=lambda x: x[2])  # Ordenar por peso
    
    # Inicializar Union-Find
    uf = UnionFind(graph.nodes)
    
    mst_edges = []
    total_weight = 0
    
    # Procesar aristas en orden de peso
    for u, v, weight in edges:
        # Si agregar esta arista no crea ciclo
        if uf.union(u, v):
            mst_edges.append((u, v, weight))
            total_weight += weight
            
            # Si ya tenemos V-1 aristas, terminamos
            if len(mst_edges) == len(graph.nodes) - 1:
                break
    
    return mst_edges, total_weight


def create_mst_graph(mst_edges: List[Tuple[int, int, float]]) -> Graph:
    """
    Crear un grafo a partir de las aristas del MST
    
    Args:
        mst_edges: Lista de aristas del MST
        
    Returns:
        Grafo con las aristas del MST
    """
    mst_graph = Graph(directed=False)
    
    for u, v, weight in mst_edges:
        mst_graph.add_edge(u, v, weight)
    
    return mst_graph


def is_tree(graph: Graph) -> bool:
    """
    Verificar si un grafo es un árbol
    (conexo y sin ciclos)
    
    Args:
        graph: Grafo a verificar
        
    Returns:
        True si es árbol, False si no
    """
    if graph.directed:
        return False
    
    # Un árbol con V vértices tiene V-1 aristas
    if graph.get_edge_count() != len(graph.nodes) - 1:
        return False
    
    # Debe ser conexo
    if not graph.is_connected():
        return False
    
    return True


def kruskal_for_transport_optimization(
    stations: List[int],
    connections: List[Tuple[int, int, float]],
    max_budget: float = None
) -> Tuple[List[Tuple[int, int, float]], float, List[Tuple[int, int, float]]]:
    """
    Aplicar Kruskal para optimizar conexiones de transporte.
    Útil para decidir qué conexiones construir/mantener.
    
    Args:
        stations: Lista de IDs de estaciones
        connections: Lista de conexiones posibles (u, v, costo)
        max_budget: Presupuesto máximo (opcional)
        
    Returns:
        Tupla (conexiones_esenciales, costo_total, conexiones_opcionales)
    """
    # Crear grafo temporal
    g = Graph(directed=False)
    for station in stations:
        g.add_node(station)
    
    for u, v, cost in connections:
        g.add_edge(u, v, cost)
    
    # Encontrar MST (conexiones esenciales)
    mst_edges, total_cost = kruskal(g)
    
    # Identificar conexiones opcionales (redundantes)
    optional_connections = []
    for u, v, cost in connections:
        is_in_mst = any(
            (u == e[0] and v == e[1]) or (u == e[1] and v == e[0])
            for e in mst_edges
        )
        if not is_in_mst:
            optional_connections.append((u, v, cost))
    
    # Si hay presupuesto máximo, ajustar
    if max_budget is not None and total_cost > max_budget:
        # Seleccionar subset de aristas que caben en presupuesto
        adjusted_mst = []
        adjusted_cost = 0
        
        for u, v, cost in mst_edges:
            if adjusted_cost + cost <= max_budget:
                adjusted_mst.append((u, v, cost))
                adjusted_cost += cost
        
        return adjusted_mst, adjusted_cost, optional_connections
    
    return mst_edges, total_cost, optional_connections


# Ejemplo de uso
if __name__ == "__main__":
    print("=" * 70)
    print("ALGORITMO DE KRUSKAL - ÁRBOL DE RECUBRIMIENTO MÍNIMO (MST)")
    print("=" * 70)
    
    # Crear grafo de ejemplo
    g = Graph(directed=False)
    
    # Ejemplo: Red de transporte entre estaciones
    # (estación1, estación2, costo/distancia)
    edges = [
        (1, 2, 4),
        (1, 3, 2),
        (2, 3, 1),
        (2, 4, 5),
        (3, 4, 8),
        (3, 5, 10),
        (4, 5, 2),
        (4, 6, 6),
        (5, 6, 3),
    ]
    
    print("\nGrafo original:")
    print(f"Nodos (estaciones): {list(range(1, 7))}")
    print("Aristas (conexiones posibles):")
    
    for u, v, weight in edges:
        g.add_edge(u, v, weight)
        print(f"  Estación {u} ↔ Estación {v}: costo {weight}")
    
    print(f"\nTotal de aristas: {g.get_edge_count()}")
    print(f"Total de nodos: {g.get_node_count()}")
    
    # Aplicar Kruskal
    print("\n" + "=" * 70)
    print("Ejecutando algoritmo de Kruskal...")
    print("=" * 70)
    
    mst_edges, total_weight = kruskal(g)
    
    print("\n✓ ÁRBOL DE RECUBRIMIENTO MÍNIMO ENCONTRADO:")
    print(f"\nConexiones esenciales (MST):")
    for u, v, weight in mst_edges:
        print(f"  Estación {u} ↔ Estación {v}: costo {weight}")
    
    print(f"\nTotal de aristas en MST: {len(mst_edges)}")
    print(f"Costo total mínimo: {total_weight}")
    
    # Verificar que es un árbol
    mst_graph = create_mst_graph(mst_edges)
    print(f"\n¿Es un árbol válido?: {is_tree(mst_graph)}")
    print(f"¿Es conexo?: {mst_graph.is_connected()}")
    
    # Análisis de optimización
    original_cost = sum(e[2] for e in edges)
    savings = original_cost - total_weight
    savings_pct = (savings / original_cost) * 100
    
    print("\n" + "=" * 70)
    print("ANÁLISIS DE OPTIMIZACIÓN:")
    print("=" * 70)
    print(f"Costo de construir todas las conexiones: {original_cost}")
    print(f"Costo con MST (conexiones esenciales): {total_weight}")
    print(f"Ahorro: {savings} ({savings_pct:.1f}%)")
    print(f"Conexiones eliminadas: {len(edges) - len(mst_edges)}")
    
    # Conexiones redundantes
    redundant = []
    for u, v, w in edges:
        is_in_mst = any(
            (u == e[0] and v == e[1]) or (u == e[1] and v == e[0])
            for e in mst_edges
        )
        if not is_in_mst:
            redundant.append((u, v, w))
    
    if redundant:
        print(f"\nConexiones redundantes (pueden eliminarse):")
        for u, v, weight in redundant:
            print(f"  Estación {u} ↔ Estación {v}: costo {weight}")
