"""
Implementación de Grafo para el sistema de transporte
Soporta grafos dirigidos y no dirigidos, ponderados
"""
from typing import Dict, List, Set, Tuple, Optional
from collections import defaultdict, deque
import heapq


class Graph:
    """
    Clase base para representar un grafo
    """
    
    def __init__(self, directed: bool = False):
        """
        Inicializar grafo
        
        Args:
            directed: Si es True, el grafo es dirigido; si es False, no dirigido
        """
        self.directed = directed
        self.adjacency_list: Dict[int, List[Tuple[int, float]]] = defaultdict(list)
        self.nodes: Set[int] = set()
        self.edges: List[Tuple[int, int, float]] = []
        
    def add_node(self, node: int):
        """Agregar un nodo al grafo"""
        self.nodes.add(node)
        if node not in self.adjacency_list:
            self.adjacency_list[node] = []
    
    def add_edge(self, from_node: int, to_node: int, weight: float = 1.0):
        """
        Agregar una arista al grafo
        
        Args:
            from_node: Nodo origen
            to_node: Nodo destino
            weight: Peso de la arista
        """
        self.add_node(from_node)
        self.add_node(to_node)
        
        # Agregar arista
        self.adjacency_list[from_node].append((to_node, weight))
        self.edges.append((from_node, to_node, weight))
        
        # Si no es dirigido, agregar arista inversa
        if not self.directed:
            self.adjacency_list[to_node].append((from_node, weight))
    
    def get_neighbors(self, node: int) -> List[Tuple[int, float]]:
        """
        Obtener vecinos de un nodo
        
        Args:
            node: Nodo del cual obtener vecinos
            
        Returns:
            Lista de tuplas (vecino, peso)
        """
        return self.adjacency_list.get(node, [])
    
    def get_edge_weight(self, from_node: int, to_node: int) -> Optional[float]:
        """
        Obtener peso de una arista específica
        
        Args:
            from_node: Nodo origen
            to_node: Nodo destino
            
        Returns:
            Peso de la arista o None si no existe
        """
        for neighbor, weight in self.adjacency_list.get(from_node, []):
            if neighbor == to_node:
                return weight
        return None
    
    def has_edge(self, from_node: int, to_node: int) -> bool:
        """Verificar si existe una arista entre dos nodos"""
        return any(neighbor == to_node for neighbor, _ in self.adjacency_list.get(from_node, []))
    
    def remove_edge(self, from_node: int, to_node: int):
        """Eliminar una arista del grafo"""
        if from_node in self.adjacency_list:
            self.adjacency_list[from_node] = [
                (n, w) for n, w in self.adjacency_list[from_node] if n != to_node
            ]
        
        if not self.directed and to_node in self.adjacency_list:
            self.adjacency_list[to_node] = [
                (n, w) for n, w in self.adjacency_list[to_node] if n != from_node
            ]
        
        # Actualizar lista de aristas
        self.edges = [
            (f, t, w) for f, t, w in self.edges 
            if not (f == from_node and t == to_node)
        ]
    
    def get_all_edges(self) -> List[Tuple[int, int, float]]:
        """
        Obtener todas las aristas del grafo
        
        Returns:
            Lista de tuplas (origen, destino, peso)
        """
        if self.directed:
            return self.edges
        else:
            # Para grafos no dirigidos, evitar duplicados
            seen = set()
            unique_edges = []
            for f, t, w in self.edges:
                edge = tuple(sorted([f, t])) + (w,)
                if edge not in seen:
                    seen.add(edge)
                    unique_edges.append((f, t, w))
            return unique_edges
    
    def get_node_count(self) -> int:
        """Obtener número de nodos"""
        return len(self.nodes)
    
    def get_edge_count(self) -> int:
        """Obtener número de aristas"""
        if self.directed:
            return len(self.edges)
        else:
            return len(self.edges) // 2  # Cada arista se cuenta dos veces
    
    def get_degree(self, node: int) -> int:
        """Obtener grado de un nodo (número de conexiones)"""
        return len(self.adjacency_list.get(node, []))
    
    def bfs(self, start_node: int) -> List[int]:
        """
        Recorrido en amplitud (BFS)
        
        Args:
            start_node: Nodo inicial
            
        Returns:
            Lista de nodos en orden de visita
        """
        if start_node not in self.nodes:
            return []
        
        visited = set()
        queue = deque([start_node])
        result = []
        
        while queue:
            node = queue.popleft()
            if node not in visited:
                visited.add(node)
                result.append(node)
                
                for neighbor, _ in self.get_neighbors(node):
                    if neighbor not in visited:
                        queue.append(neighbor)
        
        return result
    
    def dfs(self, start_node: int) -> List[int]:
        """
        Recorrido en profundidad (DFS)
        
        Args:
            start_node: Nodo inicial
            
        Returns:
            Lista de nodos en orden de visita
        """
        if start_node not in self.nodes:
            return []
        
        visited = set()
        result = []
        
        def dfs_recursive(node: int):
            visited.add(node)
            result.append(node)
            
            for neighbor, _ in self.get_neighbors(node):
                if neighbor not in visited:
                    dfs_recursive(neighbor)
        
        dfs_recursive(start_node)
        return result
    
    def is_connected(self) -> bool:
        """
        Verificar si el grafo es conexo (no dirigido) o fuertemente conexo (dirigido)
        """
        if not self.nodes:
            return True
        
        start_node = next(iter(self.nodes))
        visited = set(self.bfs(start_node))
        
        return len(visited) == len(self.nodes)
    
    def get_connected_components(self) -> List[Set[int]]:
        """
        Obtener componentes conexas del grafo
        
        Returns:
            Lista de conjuntos, cada uno representa una componente conexa
        """
        visited = set()
        components = []
        
        for node in self.nodes:
            if node not in visited:
                component = set(self.bfs(node))
                components.append(component)
                visited.update(component)
        
        return components
    
    def __repr__(self):
        return f"Graph(nodes={len(self.nodes)}, edges={self.get_edge_count()}, directed={self.directed})"
    
    def __str__(self):
        result = [f"Graph with {len(self.nodes)} nodes and {self.get_edge_count()} edges"]
        result.append(f"Directed: {self.directed}")
        result.append("\nAdjacency List:")
        for node in sorted(self.nodes):
            neighbors = self.get_neighbors(node)
            if neighbors:
                neighbor_str = ", ".join([f"{n}(w={w})" for n, w in neighbors])
                result.append(f"  {node} -> {neighbor_str}")
        return "\n".join(result)


class TransportGraph(Graph):
    """
    Grafo especializado para el sistema de transporte
    Extiende Graph con funcionalidades específicas
    """
    
    def __init__(self):
        super().__init__(directed=False)  # Sistema de transporte generalmente bidireccional
        self.station_names: Dict[int, str] = {}
        self.station_types: Dict[int, str] = {}
        self.station_coords: Dict[int, Tuple[float, float]] = {}
    
    def add_station(self, station_id: int, name: str, 
                    station_type: str, lat: float, lon: float):
        """
        Agregar una estación al grafo
        
        Args:
            station_id: ID único de la estación
            name: Nombre de la estación
            station_type: Tipo (metro, transmilenio, sitp)
            lat: Latitud
            lon: Longitud
        """
        self.add_node(station_id)
        self.station_names[station_id] = name
        self.station_types[station_id] = station_type
        self.station_coords[station_id] = (lat, lon)
    
    def add_connection(self, from_station: int, to_station: int, 
                      travel_time: float, bidirectional: bool = True):
        """
        Agregar conexión entre estaciones
        
        Args:
            from_station: ID estación origen
            to_station: ID estación destino
            travel_time: Tiempo de viaje en minutos
            bidirectional: Si la conexión es bidireccional
        """
        self.add_edge(from_station, to_station, travel_time)
        
        if bidirectional and self.directed:
            self.add_edge(to_station, from_station, travel_time)
    
    def get_station_name(self, station_id: int) -> str:
        """Obtener nombre de una estación"""
        return self.station_names.get(station_id, f"Station {station_id}")
    
    def get_station_type(self, station_id: int) -> str:
        """Obtener tipo de una estación"""
        return self.station_types.get(station_id, "unknown")
    
    def get_station_coords(self, station_id: int) -> Optional[Tuple[float, float]]:
        """Obtener coordenadas de una estación"""
        return self.station_coords.get(station_id)
    
    def get_stations_by_type(self, station_type: str) -> List[int]:
        """Obtener todas las estaciones de un tipo específico"""
        return [
            station_id for station_id, stype in self.station_types.items()
            if stype == station_type
        ]
    
    def __repr__(self):
        return f"TransportGraph(stations={len(self.nodes)}, connections={self.get_edge_count()})"
