"""
Análisis de congestión en horas pico usando flujos máximos
"""
from typing import Dict
from sqlalchemy.orm import Session
from collections import deque

from database.models import Station, Connection
from algorithms.max_flow import dinic, create_dinic_network_from_edges, get_flow_distribution


def analyze_peak_hour_congestion(
    db: Session,
    source_name: str,
    sink_name: str,
    peak_hour: str = "morning"
) -> Dict:
    """
    Analizar congestión y recomendar mejor ruta en hora pico
    
    Args:
        db: Sesión de base de datos
        source_name: Nombre de estación origen
        sink_name: Nombre de estación destino
        peak_hour: "morning" (7-9am), "afternoon" (12-2pm), "evening" (5-8pm), "night" (8pm+)
        
    Returns:
        Diccionario con mejor ruta y análisis de congestión
    """
    # Factores de reducción de capacidad por congestión
    congestion_factors = {
        "morning": 0.65,    # 35% reducción en hora pico mañana
        "afternoon": 0.85,  # 15% reducción al mediodía
        "evening": 0.70,    # 30% reducción en hora pico tarde
        "night": 1.0        # Sin reducción en la noche
    }
    
    factor = congestion_factors.get(peak_hour, 1.0)
    
    # Buscar estaciones
    source_station = db.query(Station).filter(
        Station.name.ilike(f'%{source_name}%')
    ).first()
    
    sink_station = db.query(Station).filter(
        Station.name.ilike(f'%{sink_name}%')
    ).first()
    
    if not source_station or not sink_station:
        return {'error': 'Estaciones no encontradas'}
    
    # Construir red con capacidades ajustadas por hora pico
    connections = db.query(Connection).filter(Connection.active == True).all()
    edges = []
    
    for conn in connections:
        adjusted_capacity = int(conn.capacity * factor)
        edges.append((conn.from_station_id, conn.to_station_id, adjusted_capacity))
        if conn.bidirectional:
            edges.append((conn.to_station_id, conn.from_station_id, adjusted_capacity))
    
    # Calcular flujo máximo con Dinic
    network = create_dinic_network_from_edges(edges)
    max_flow = dinic(network, source_station.id, sink_station.id)
    flows = get_flow_distribution(network)
    
    # Encontrar el camino más corto (BFS simple)
    def find_shortest_path(source, sink):
        """BFS para encontrar el camino más corto"""
        queue = deque([(source, [source])])
        visited = {source}
        
        while queue:
            current, path = queue.popleft()
            
            if current == sink:
                return path
            
            # Explorar vecinos
            for conn in connections:
                next_node = None
                
                if conn.from_station_id == current:
                    next_node = conn.to_station_id
                elif conn.bidirectional and conn.to_station_id == current:
                    next_node = conn.from_station_id
                
                if next_node and next_node not in visited:
                    visited.add(next_node)
                    queue.append((next_node, path + [next_node]))
        
        return []
    
    best_path = find_shortest_path(source_station.id, sink_station.id)
    
    # Calcular capacidad mínima del camino
    path_capacity = float('inf')
    for i in range(len(best_path) - 1):
        conn = db.query(Connection).filter(
            ((Connection.from_station_id == best_path[i]) & (Connection.to_station_id == best_path[i+1])) |
            ((Connection.to_station_id == best_path[i]) & (Connection.from_station_id == best_path[i+1]) & (Connection.bidirectional == True))
        ).first()
        
        if conn:
            adjusted_capacity = int(conn.capacity * factor)
            path_capacity = min(path_capacity, adjusted_capacity)
    
    if path_capacity == float('inf'):
        path_capacity = 0
    
    # Convertir a nombres de estaciones
    route_stations = []
    for node_id in best_path:
        station = db.query(Station).get(node_id)
        if station:
            route_stations.append({
                'name': station.name,
                'type': station.transport_type.value
            })
    
    # Calcular tiempo total y transbordos
    total_time = 0
    transfers = 0
    prev_type = None
    
    for i in range(len(best_path) - 1):
        conn = db.query(Connection).filter(
            ((Connection.from_station_id == best_path[i]) & (Connection.to_station_id == best_path[i+1])) |
            ((Connection.to_station_id == best_path[i]) & (Connection.from_station_id == best_path[i+1]) & (Connection.bidirectional == True))
        ).first()
        
        if conn:
            total_time += conn.travel_time
            
            # Detectar transbordos
            current_station = db.query(Station).get(best_path[i+1])
            if prev_type and current_station and current_station.transport_type.value != prev_type:
                transfers += 1
            if current_station:
                prev_type = current_station.transport_type.value
    
    # Evaluar nivel de congestión basado en la hora pico
    # En hora pico, menor factor = mayor congestión
    congestion_percentage = int((1 - factor) * 100)
    
    # Determinar estado basado en el factor de congestión de la hora
    if peak_hour == "morning":
        congestion_status = "🔴 ALTA"
        recommendation = "Hora pico crítica (7-9 AM). Se recomienda viajar antes de las 7 AM o después de las 9 AM."
    elif peak_hour == "evening":
        congestion_status = "🔴 ALTA"
        recommendation = "Hora pico tarde (5-8 PM). Considere salir antes de las 5 PM o después de las 8 PM."
    elif peak_hour == "afternoon":
        congestion_status = "🟡 MEDIA"
        recommendation = "Congestión moderada al mediodía. Momento aceptable para viajar."
    else:  # night
        congestion_status = "🟢 BAJA"
        recommendation = "Baja congestión nocturna. Momento óptimo para viajar con capacidad completa."
    
    # Calcular capacidad real vs ajustada
    original_capacity = int(path_capacity / factor) if factor > 0 else path_capacity
    
    peak_names = {
        "morning": "Mañana (7-9 AM)",
        "afternoon": "Mediodía (12-2 PM)",
        "evening": "Tarde (5-8 PM)",
        "night": "Noche (8 PM+)"
    }
    
    return {
        'source': source_station.name,
        'destination': sink_station.name,
        'peak_hour': peak_names.get(peak_hour, peak_hour),
        'congestion_reduction': f"{congestion_percentage}%",
        'congestion_status': congestion_status,
        'capacity_available': path_capacity,
        'capacity_original': original_capacity,
        'max_flow_capacity': max_flow,
        'recommendation': recommendation,
        'best_route': route_stations,
        'total_stations': len(route_stations),
        'transfers': transfers,
        'estimated_time_minutes': total_time
    }
