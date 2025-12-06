"""
Análisis de congestión usando algoritmos de flujo máximo
"""
from typing import Dict, List, Tuple
from sqlalchemy.orm import Session

from config.database import SessionLocal
from database.models import Station, Connection, PassengerFlow
from algorithms.max_flow import FlowNetwork, edmonds_karp, find_min_cut, DinicFlowNetwork, dinic


def build_flow_network_from_db(db: Session, use_dinic: bool = False):
    """
    Construir red de flujo desde la base de datos
    
    Args:
        db: Sesión de base de datos
        use_dinic: Si True usa DinicFlowNetwork, si False usa FlowNetwork
        
    Returns:
        Red de flujo con capacidades de las conexiones
    """
    connections = db.query(Connection).filter(Connection.active == True).all()
    
    if use_dinic:
        # Para Dinic, necesitamos lista de aristas
        edges = []
        for conn in connections:
            edges.append((conn.from_station_id, conn.to_station_id, conn.capacity))
            # Si es bidireccional, agregar en ambas direcciones
            if conn.bidirectional:
                edges.append((conn.to_station_id, conn.from_station_id, conn.capacity))
        
        from algorithms.max_flow import create_dinic_network_from_edges
        return create_dinic_network_from_edges(edges)
    else:
        # FlowNetwork estándar
        network = FlowNetwork()
        
        for conn in connections:
            network.add_edge(conn.from_station_id, conn.to_station_id, conn.capacity)
            # Si es bidireccional, agregar en ambas direcciones
            if conn.bidirectional:
                network.add_edge(conn.to_station_id, conn.from_station_id, conn.capacity)
        
        return network


def analyze_congestion(
    db: Session,
    source_name: str,
    sink_name: str,
    use_dinic: bool = True
) -> Dict:
    """
    Analizar congestión entre dos puntos de la red
    
    Args:
        db: Sesión de base de datos
        source_name: Nombre de estación origen
        sink_name: Nombre de estación destino
        use_dinic: Si True usa Dinic (más rápido), si False usa Edmonds-Karp
        
    Returns:
        Diccionario con análisis de congestión
    """
    # Buscar estaciones
    source_station = db.query(Station).filter(
        Station.name.ilike(f'%{source_name}%')
    ).first()
    
    sink_station = db.query(Station).filter(
        Station.name.ilike(f'%{sink_name}%')
    ).first()
    
    if not source_station or not sink_station:
        return {'error': 'Estaciones no encontradas'}
    
    # Construir red de flujo
    if use_dinic:
        network = build_flow_network_from_db(db, use_dinic=True)
        max_flow = dinic(network, source_station.id, sink_station.id)
        
        from algorithms.max_flow import get_flow_distribution
        flows = get_flow_distribution(network)
    else:
        network = build_flow_network_from_db(db, use_dinic=False)
        max_flow, flows = edmonds_karp(network, source_station.id, sink_station.id)
    
    # Encontrar el camino más corto con flujo (BFS desde source hasta sink)
    from collections import deque
    
    def find_shortest_flow_path(source, sink, flows):
        """Encuentra el camino más corto que tiene flujo desde source a sink"""
        queue = deque([(source, [source])])
        visited = {source}
        
        while queue:
            current, path = queue.popleft()
            
            if current == sink:
                return path
            
            # Buscar vecinos con flujo positivo
            for next_node in network.nodes:
                if next_node not in visited:
                    flow = flows.get((current, next_node), 0)
                    if flow > 0:
                        visited.add(next_node)
                        queue.append((next_node, path + [next_node]))
        
        return []
    
    # Obtener el camino principal con flujo
    flow_path = find_shortest_flow_path(source_station.id, sink_station.id, flows)
    path_edges = set(zip(flow_path[:-1], flow_path[1:])) if len(flow_path) > 1 else set()
    
    # Analizar cuellos de botella SOLO en el camino principal
    bottlenecks = []
    all_flow_edges = []  # Para estadísticas
    connections = db.query(Connection).filter(Connection.active == True).all()
    
    for conn in connections:
        flow = flows.get((conn.from_station_id, conn.to_station_id), 0)
        
        if flow > 0:
            utilization = (flow / conn.capacity) * 100 if conn.capacity > 0 else 0
            
            # Guardar todas las aristas con flujo
            all_flow_edges.append((conn.from_station_id, conn.to_station_id))
            
            # Solo reportar cuellos de botella en el camino principal
            if (conn.from_station_id, conn.to_station_id) in path_edges and utilization >= 90:
                from_st = db.query(Station).get(conn.from_station_id)
                to_st = db.query(Station).get(conn.to_station_id)
                
                bottlenecks.append({
                    'from': from_st.name if from_st else f"Station {conn.from_station_id}",
                    'to': to_st.name if to_st else f"Station {conn.to_station_id}",
                    'capacity': conn.capacity,
                    'flow': flow,
                    'utilization': utilization
                })
    
    # Ordenar cuellos de botella por orden en el camino
    bottlenecks_ordered = []
    for i in range(len(flow_path) - 1):
        for b in bottlenecks:
            from_st = db.query(Station).filter(Station.name == b['from']).first()
            to_st = db.query(Station).filter(Station.name == b['to']).first()
            if from_st and to_st and from_st.id == flow_path[i] and to_st.id == flow_path[i+1]:
                bottlenecks_ordered.append(b)
                break
    # Ordenar cuellos de botella por orden en el camino
    bottlenecks_ordered = []
    for i in range(len(flow_path) - 1):
        for b in bottlenecks:
            from_st = db.query(Station).filter(Station.name == b['from']).first()
            to_st = db.query(Station).filter(Station.name == b['to']).first()
            if from_st and to_st and from_st.id == flow_path[i] and to_st.id == flow_path[i+1]:
                bottlenecks_ordered.append(b)
                break
    
    # Obtener nombres del camino para mostrar
    path_names = []
    for node_id in flow_path:
        station = db.query(Station).get(node_id)
        if station:
            path_names.append(station.name)
    
    return {
        'source': {
            'id': source_station.id,
            'name': source_station.name,
            'capacity': source_station.capacity
        },
        'sink': {
            'id': sink_station.id,
            'name': sink_station.name,
            'capacity': sink_station.capacity
        },
        'max_flow': max_flow,
        'algorithm': 'Dinic' if use_dinic else 'Edmonds-Karp',
        'bottlenecks': bottlenecks_ordered,
        'total_bottlenecks': len(bottlenecks_ordered),
        'flow_path': path_names,  # Camino principal con flujo
        'multiple_paths': len(all_flow_edges) > len(path_edges)  # Indica si hay rutas alternativas
    }


def identify_critical_connections(db: Session) -> List[Dict]:
    """
    Identificar conexiones críticas de la red usando cortes mínimos
    
    Args:
        db: Sesión de base de datos
        
    Returns:
        Lista de conexiones críticas
    """
    # Obtener estaciones principales (alta capacidad)
    main_stations = db.query(Station).order_by(
        Station.capacity.desc()
    ).limit(5).all()
    
    critical_connections = []
    
    for i, source in enumerate(main_stations):
        for sink in main_stations[i+1:]:
            # Construir red y calcular flujo máximo
            network = build_flow_network_from_db(db, use_dinic=False)
            max_flow, flows = edmonds_karp(network, source.id, sink.id)
            
            # Encontrar corte mínimo
            S, T, cut_edges = find_min_cut(network, source.id, sink.id, flows)
            
            # Las aristas del corte son críticas
            for u, v in cut_edges:
                from_st = db.query(Station).get(u)
                to_st = db.query(Station).get(v)
                conn = db.query(Connection).filter(
                    Connection.from_station_id == u,
                    Connection.to_station_id == v
                ).first()
                
                if conn:
                    critical_connections.append({
                        'from': from_st.name if from_st else f"Station {u}",
                        'to': to_st.name if to_st else f"Station {v}",
                        'capacity': conn.capacity,
                        'criticality': 'high',
                        'affects_flow_between': f"{source.name} ↔ {sink.name}"
                    })
    
    return critical_connections


# Ejemplo de uso
if __name__ == "__main__":
    print("=" * 70)
    print("ANÁLISIS DE CONGESTIÓN - FLUJO MÁXIMO")
    print("=" * 70)
    
    db = SessionLocal()
    
    try:
        # Análisis 1: Congestión Portal El Dorado → Soacha
        print("\n1. ANÁLISIS DE CONGESTIÓN")
        print("-" * 70)
        print("\nRuta: Portal El Dorado → Soacha (Metro Línea 1)")
        
        result = analyze_congestion(db, "Portal El Dorado", "Soacha", use_dinic=True)
        
        if 'error' not in result:
            print(f"\nOrigen: {result['source']['name']}")
            print(f"  Capacidad de estación: {result['source']['capacity']} pasajeros/hora")
            
            print(f"\nDestino: {result['sink']['name']}")
            print(f"  Capacidad de estación: {result['sink']['capacity']} pasajeros/hora")
            
            print(f"\n{'='*70}")
            print(f"FLUJO MÁXIMO: {result['max_flow']} pasajeros/hora")
            print(f"Algoritmo usado: {result['algorithm']}")
            print(f"{'='*70}")
            
            if result['bottlenecks']:
                print(f"\n⚠️ CUELLOS DE BOTELLA DETECTADOS: {result['total_bottlenecks']}")
                print("\nConexiones congestionadas (>90% utilización):")
                
                for i, bottleneck in enumerate(result['bottlenecks'][:5], 1):
                    print(f"\n  {i}. {bottleneck['from']} → {bottleneck['to']}")
                    print(f"     Capacidad: {bottleneck['capacity']} pasajeros/hora")
                    print(f"     Flujo actual: {bottleneck['flow']:.0f} pasajeros/hora")
                    print(f"     Utilización: {bottleneck['utilization']:.1f}%")
            else:
                print("\n✓ No se detectaron cuellos de botella significativos")
        
        # Análisis 2: Otra ruta
        print("\n\n2. ANÁLISIS COMPARATIVO")
        print("-" * 70)
        print("\nRuta: Portal Norte → Tercer Milenio (TransMilenio)")
        
        result2 = analyze_congestion(db, "Portal Norte", "Tercer Milenio", use_dinic=True)
        
        if 'error' not in result2:
            print(f"\nFlujo máximo: {result2['max_flow']} pasajeros/hora")
            print(f"Cuellos de botella: {result2['total_bottlenecks']}")
            
            if result2['bottlenecks']:
                worst = result2['bottlenecks'][0]
                print(f"\nConexión más congestionada:")
                print(f"  {worst['from']} → {worst['to']}")
                print(f"  Utilización: {worst['utilization']:.1f}%")
        
        # Recomendaciones
        print("\n\n3. RECOMENDACIONES")
        print("-" * 70)
        
        if result.get('bottlenecks'):
            print("\n💡 Acciones recomendadas para reducir congestión:")
            print("  1. Aumentar frecuencia de servicio en conexiones críticas")
            print("  2. Agregar vehículos de mayor capacidad")
            print("  3. Considerar rutas alternas para distribuir carga")
            print("  4. Implementar control de flujo en horas pico")
    
    finally:
        db.close()
    
    print("\n" + "=" * 70)
    print("Análisis completado")
    print("=" * 70)
