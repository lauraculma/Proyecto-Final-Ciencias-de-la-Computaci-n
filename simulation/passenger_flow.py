"""
Simulación de flujo de pasajeros usando algoritmos de caminos mínimos
"""
from typing import Dict, List, Tuple, Optional
from sqlalchemy.orm import Session
from datetime import datetime

from config.database import SessionLocal
from database.models import Station, Route, Connection, TransportType
from data_structures.graph import TransportGraph
from data_structures.transport_cache import get_cache
from algorithms.shortest_path import dijkstra, astar, haversine_heuristic


def build_transport_graph_from_db(db: Session) -> TransportGraph:
    """
    Construir grafo de transporte desde la base de datos
    
    Args:
        db: Sesión de base de datos
        
    Returns:
        Grafo de transporte con todas las estaciones y conexiones
    """
    graph = TransportGraph()
    
    # Cargar estaciones
    stations = db.query(Station).all()
    for station in stations:
        graph.add_station(
            station.id,
            station.name,
            station.transport_type.value,
            station.latitude,
            station.longitude
        )
    
    # Cargar conexiones
    connections = db.query(Connection).filter(Connection.active == True).all()
    for conn in connections:
        graph.add_connection(
            conn.from_station_id,
            conn.to_station_id,
            conn.travel_time,
            conn.bidirectional
        )
    
    return graph


def find_best_route(
    graph: TransportGraph,
    origin_id: int,
    destination_id: int,
    use_astar: bool = True
) -> Tuple[Optional[List[int]], float, List[str]]:
    """
    Encontrar la mejor ruta entre dos estaciones
    
    Args:
        graph: Grafo de transporte
        origin_id: ID de estación origen
        destination_id: ID de estación destino
        use_astar: Si True usa A*, si False usa Dijkstra
        
    Returns:
        Tupla (camino, tiempo_total, nombres_estaciones)
    """
    if use_astar:
        # Usar A* con heurística haversine
        coords = graph.station_coords
        heuristic = haversine_heuristic(coords)
        path, time = astar(graph, origin_id, destination_id, heuristic)
    else:
        # Usar Dijkstra
        distances, predecessors = dijkstra(graph, origin_id, destination_id)
        
        # Reconstruir camino
        if predecessors[destination_id] is None and origin_id != destination_id:
            path = None
            time = float('inf')
        else:
            path = []
            current = destination_id
            while current is not None:
                path.append(current)
                current = predecessors[current]
            path.reverse()
            time = distances[destination_id]
    
    # Obtener nombres de estaciones
    station_names = []
    if path:
        station_names = [graph.get_station_name(station_id) for station_id in path]
    
    return path, time, station_names


def simulate_passenger_routes(
    db: Session,
    origin_name: str,
    destination_name: str
) -> Dict:
    """
    Simular rutas de pasajeros entre dos estaciones
    Usa Árbol B+ para búsqueda eficiente de estaciones por nombre
    
    Args:
        db: Sesión de base de datos
        origin_name: Nombre de estación origen (búsqueda parcial)
        destination_name: Nombre de estación destino (búsqueda parcial)
        
    Returns:
        Diccionario con resultados de la simulación
    """
    # Usar caché con Árbol B+ para búsqueda rápida
    cache = get_cache()
    
    # Obtener todas las estaciones ordenadas del B+ tree (O(n) eficiente)
    all_stations = cache.get_all_stations_sorted()
    
    # Buscar coincidencias en el caché (más rápido que SQL LIKE)
    origin_data = None
    destination_data = None
    
    for station_name, station_info in all_stations:
        if origin_name.lower() in station_name.lower() and not origin_data:
            origin_data = station_info
        if destination_name.lower() in station_name.lower() and not destination_data:
            destination_data = station_info
        if origin_data and destination_data:
            break
    
    # Fallback a DB si no se encuentra en caché
    if not origin_data:
        origin = db.query(Station).filter(
            Station.name.ilike(f'%{origin_name}%')
        ).first()
        if origin:
            origin_data = {'id': origin.id, 'name': origin.name, 'type': origin.transport_type.value,
                          'lat': origin.latitude, 'lon': origin.longitude}
    
    if not destination_data:
        destination = db.query(Station).filter(
            Station.name.ilike(f'%{destination_name}%')
        ).first()
        if destination:
            destination_data = {'id': destination.id, 'name': destination.name, 'type': destination.transport_type.value,
                               'lat': destination.latitude, 'lon': destination.longitude}
    
    if not origin_data or not destination_data:
        return {
            'error': 'Estaciones no encontradas',
            'origin_found': origin_data is not None,
            'destination_found': destination_data is not None
        }
    
    # Construir grafo
    graph = build_transport_graph_from_db(db)
    
    # Encontrar rutas con ambos algoritmos
    path_dijkstra, time_dijkstra, names_dijkstra = find_best_route(
        graph, origin_data['id'], destination_data['id'], use_astar=False
    )
    
    path_astar, time_astar, names_astar = find_best_route(
        graph, origin_data['id'], destination_data['id'], use_astar=True
    )
    
    return {
        'origin': {
            'id': origin_data['id'],
            'name': origin_data['name'],
            'type': origin_data['type'],
            'coords': (origin_data['lat'], origin_data['lon'])
        },
        'destination': {
            'id': destination_data['id'],
            'name': destination_data['name'],
            'type': destination_data['type'],
            'coords': (destination_data['lat'], destination_data['lon'])
        },
        'dijkstra': {
            'path': path_dijkstra,
            'stations': names_dijkstra,
            'time_minutes': time_dijkstra,
            'transfers': len(path_dijkstra) - 1 if path_dijkstra else 0
        },
        'astar': {
            'path': path_astar,
            'stations': names_astar,
            'time_minutes': time_astar,
            'transfers': len(path_astar) - 1 if path_astar else 0
        }
    }


def analyze_network_connectivity(db: Session) -> Dict:
    """
    Analizar conectividad de la red de transporte
    
    Args:
        db: Sesión de base de datos
        
    Returns:
        Diccionario con métricas de conectividad
    """
    graph = build_transport_graph_from_db(db)
    
    # Estadísticas básicas
    total_stations = len(graph.nodes)
    total_connections = graph.get_edge_count()
    
    # Conectividad
    is_connected = graph.is_connected()
    components = graph.get_connected_components()
    
    # Grados de nodos (número de conexiones)
    degrees = {node: graph.get_degree(node) for node in graph.nodes}
    avg_degree = sum(degrees.values()) / len(degrees) if degrees else 0
    max_degree = max(degrees.values()) if degrees else 0
    min_degree = min(degrees.values()) if degrees else 0
    
    # Estaciones por tipo
    stations_by_type = {}
    for node in graph.nodes:
        stype = graph.get_station_type(node)
        stations_by_type[stype] = stations_by_type.get(stype, 0) + 1
    
    return {
        'total_stations': total_stations,
        'total_connections': total_connections,
        'is_connected': is_connected,
        'num_components': len(components),
        'stations_by_type': stations_by_type,
        'connectivity': {
            'avg_degree': round(avg_degree, 2),
            'max_degree': max_degree,
            'min_degree': min_degree
        }
    }


# Ejemplo de uso
if __name__ == "__main__":
    print("=" * 70)
    print("SIMULACIÓN DE FLUJO DE PASAJEROS")
    print("=" * 70)
    
    db = SessionLocal()
    
    try:
        # Analizar conectividad
        print("\n1. ANÁLISIS DE CONECTIVIDAD DE LA RED")
        print("-" * 70)
        
        connectivity = analyze_network_connectivity(db)
        
        print(f"\nEstadísticas generales:")
        print(f"  Total de estaciones: {connectivity['total_stations']}")
        print(f"  Total de conexiones: {connectivity['total_connections']}")
        print(f"  Red conectada: {'✓ Sí' if connectivity['is_connected'] else '✗ No'}")
        print(f"  Componentes: {connectivity['num_components']}")
        
        print(f"\nEstaciones por tipo:")
        for stype, count in connectivity['stations_by_type'].items():
            print(f"  {stype}: {count}")
        
        print(f"\nConectividad:")
        print(f"  Grado promedio: {connectivity['connectivity']['avg_degree']}")
        print(f"  Grado máximo: {connectivity['connectivity']['max_degree']}")
        print(f"  Grado mínimo: {connectivity['connectivity']['min_degree']}")
        
        # Simular rutas específicas
        print("\n\n2. SIMULACIÓN DE RUTAS")
        print("-" * 70)
        
        # Ejemplo 1: Metro a TransMilenio
        print("\nRuta 1: Portal El Dorado → Av. Jiménez")
        result1 = simulate_passenger_routes(db, "Portal El Dorado", "Av. Jiménez")
        
        if 'error' not in result1:
            print(f"\nOrigen: {result1['origin']['name']} ({result1['origin']['type']})")
            print(f"Destino: {result1['destination']['name']} ({result1['destination']['type']})")
            
            print(f"\nRuta óptima (Dijkstra):")
            print(f"  Tiempo: {result1['dijkstra']['time_minutes']:.1f} minutos")
            print(f"  Paradas: {result1['dijkstra']['transfers']}")
            print(f"  Estaciones:")
            for i, station in enumerate(result1['dijkstra']['stations'], 1):
                print(f"    {i}. {station}")
        else:
            print(f"  Error: {result1['error']}")
        
        # Ejemplo 2: Dentro del mismo sistema
        print("\n\nRuta 2: Portal Norte → Flores")
        result2 = simulate_passenger_routes(db, "Portal Norte", "Flores")
        
        if 'error' not in result2:
            print(f"\nOrigen: {result2['origin']['name']} ({result2['origin']['type']})")
            print(f"Destino: {result2['destination']['name']} ({result2['destination']['type']})")
            
            print(f"\nRuta óptima (A*):")
            print(f"  Tiempo: {result2['astar']['time_minutes']:.1f} minutos")
            print(f"  Paradas: {result2['astar']['transfers']}")
            print(f"  Estaciones:")
            for i, station in enumerate(result2['astar']['stations'], 1):
                print(f"    {i}. {station}")
        else:
            print(f"  Error: {result2['error']}")
        
    finally:
        db.close()
    
    print("\n" + "=" * 70)
    print("Simulación completada")
    print("=" * 70)
