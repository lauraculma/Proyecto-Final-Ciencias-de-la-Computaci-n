"""
Optimizador de conexiones usando MST (Árbol de Recubrimiento Mínimo)
"""
from typing import Dict, List, Tuple
from sqlalchemy.orm import Session

from config.database import SessionLocal
from database.models import Station, Connection
from data_structures.graph import Graph
from data_structures.transport_cache import get_cache
from algorithms.mst import kruskal


def optimize_connections(db: Session, transport_type: str = None) -> Dict:
    """
    Optimizar conexiones del sistema de transporte usando Kruskal MST
    
    Args:
        db: Sesión de base de datos
        transport_type: Filtrar por tipo (metro, transmilenio, sitp) o None para todos
        
    Returns:
        Diccionario con análisis de optimización
    """
    # Cargar estaciones
    query = db.query(Station)
    if transport_type:
        from database.models import TransportType
        query = query.filter(Station.transport_type == TransportType(transport_type))
    
    stations = query.all()
    
    if len(stations) < 2:
        return {'error': 'Insuficientes estaciones para optimizar'}
    
    # Construir grafo con todas las conexiones activas
    g = Graph(directed=False)
    
    for station in stations:
        g.add_node(station.id)
    
    # Cargar conexiones
    connections = db.query(Connection).filter(
        Connection.active == True,
        Connection.from_station_id.in_([s.id for s in stations]),
        Connection.to_station_id.in_([s.id for s in stations])
    ).all()
    
    connection_map = {}
    for conn in connections:
        g.add_edge(conn.from_station_id, conn.to_station_id, conn.cost)
        connection_map[(conn.from_station_id, conn.to_station_id)] = conn
    
    # Aplicar Kruskal para encontrar conexiones esenciales
    mst_edges, total_cost = kruskal(g)
    
    # Calcular costos
    total_connections = len(connections)
    essential_connections = len(mst_edges)
    redundant_connections = total_connections - essential_connections
    
    original_cost = sum(conn.cost for conn in connections)
    optimized_cost = total_cost
    savings = original_cost - optimized_cost
    savings_pct = (savings / original_cost * 100) if original_cost > 0 else 0
    
    # Identificar conexiones esenciales
    essential = []
    for u, v, cost in mst_edges:
        conn = connection_map.get((u, v)) or connection_map.get((v, u))
        if conn:
            from_st = db.query(Station).get(u)
            to_st = db.query(Station).get(v)
            essential.append({
                'from': from_st.name if from_st else f"Station {u}",
                'to': to_st.name if to_st else f"Station {v}",
                'cost': cost,
                'distance_km': conn.distance,
                'time_min': conn.travel_time
            })
    
    # Identificar conexiones redundantes
    mst_set = set()
    for u, v, _ in mst_edges:
        mst_set.add((min(u, v), max(u, v)))
    
    redundant = []
    for conn in connections:
        pair = (min(conn.from_station_id, conn.to_station_id), 
                max(conn.from_station_id, conn.to_station_id))
        
        if pair not in mst_set:
            from_st = db.query(Station).get(conn.from_station_id)
            to_st = db.query(Station).get(conn.to_station_id)
            redundant.append({
                'from': from_st.name if from_st else f"Station {conn.from_station_id}",
                'to': to_st.name if to_st else f"Station {conn.to_station_id}",
                'cost': conn.cost,
                'distance_km': conn.distance,
                'savings_potential': conn.cost
            })
    
    return {
        'transport_type': transport_type or 'all',
        'total_stations': len(stations),
        'connections': {
            'total': total_connections,
            'essential': essential_connections,
            'redundant': redundant_connections
        },
        'costs': {
            'original': round(original_cost, 2),
            'optimized': round(optimized_cost, 2),
            'savings': round(savings, 2),
            'savings_percent': round(savings_pct, 1)
        },
        'essential_connections': essential,
        'redundant_connections': redundant
    }


def suggest_new_connections(db: Session, max_distance_km: float = 5.0) -> List[Dict]:
    """
    Sugerir nuevas conexiones potenciales basadas en proximidad
    Usa Árbol B+ para búsqueda eficiente de conexiones por rango de distancia
    
    Args:
        db: Sesión de base de datos
        max_distance_km: Distancia máxima para considerar nueva conexión
        
    Returns:
        Lista de conexiones sugeridas
    """
    import math
    
    # Usar caché para obtener conexiones existentes en el rango
    cache = get_cache()
    existing_connections = cache.search_connections_by_distance_range(0, max_distance_km)
    
    # Crear set de pares conectados para búsqueda O(1)
    connected_pairs = set()
    for conn in existing_connections:
        pair = (min(conn['from'], conn['to']), max(conn['from'], conn['to']))
        connected_pairs.add(pair)
    
    stations = db.query(Station).all()
    suggestions = []
    
    for i, station1 in enumerate(stations):
        for station2 in stations[i+1:]:
            # Verificar rápidamente si ya existe en el set (O(1))
            pair = (min(station1.id, station2.id), max(station1.id, station2.id))
            if pair in connected_pairs:
                continue
            
            # Calcular distancia haversine
            lat1, lon1 = station1.latitude, station1.longitude
            lat2, lon2 = station2.latitude, station2.longitude
            
            R = 6371.0  # Radio de la Tierra en km
            lat1_rad = math.radians(lat1)
            lat2_rad = math.radians(lat2)
            dlat = math.radians(lat2 - lat1)
            dlon = math.radians(lon2 - lon1)
            
            a = (math.sin(dlat / 2)**2 + 
                 math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2)
            c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
            distance = R * c
            
            if distance <= max_distance_km:
                # Estimar tiempo de viaje (asumiendo 30 km/h promedio)
                estimated_time = (distance / 30) * 60  # en minutos
                
                suggestions.append({
                    'from': station1.name,
                    'from_type': station1.transport_type.value,
                    'to': station2.name,
                    'to_type': station2.transport_type.value,
                    'distance_km': round(distance, 2),
                    'estimated_time_min': round(estimated_time, 1),
                    'benefit': 'transfer' if station1.transport_type != station2.transport_type else 'direct',
                    'priority': 'high' if station1.transport_type != station2.transport_type else 'medium'
                })
    
    # Ordenar por distancia
    suggestions.sort(key=lambda x: x['distance_km'])
    
    return suggestions


# Ejemplo de uso
if __name__ == "__main__":
    print("=" * 70)
    print("OPTIMIZACIÓN DE CONEXIONES - MST")
    print("=" * 70)
    
    db = SessionLocal()
    
    try:
        # Optimizar todo el sistema
        print("\n1. OPTIMIZACIÓN GLOBAL DEL SISTEMA")
        print("-" * 70)
        
        result = optimize_connections(db)
        
        if 'error' not in result:
            print(f"\nEstadísticas:")
            print(f"  Total de estaciones: {result['total_stations']}")
            print(f"  Conexiones totales: {result['connections']['total']}")
            print(f"  Conexiones esenciales: {result['connections']['essential']}")
            print(f"  Conexiones redundantes: {result['connections']['redundant']}")
            
            print(f"\nAnálisis de costos:")
            print(f"  Costo original: ${result['costs']['original']}")
            print(f"  Costo optimizado: ${result['costs']['optimized']}")
            print(f"  Ahorro: ${result['costs']['savings']} ({result['costs']['savings_percent']}%)")
            
            if result['redundant_connections']:
                print(f"\nConexiones redundantes (pueden optimizarse):")
                for i, conn in enumerate(result['redundant_connections'][:5], 1):
                    print(f"  {i}. {conn['from']} ↔ {conn['to']}")
                    print(f"     Costo: ${conn['cost']}, Distancia: {conn['distance_km']} km")
        
        # Optimizar por tipo
        print("\n\n2. OPTIMIZACIÓN POR SISTEMA")
        print("-" * 70)
        
        for transport_type in ['metro', 'transmilenio']:
            print(f"\n{transport_type.upper()}:")
            result_type = optimize_connections(db, transport_type)
            
            if 'error' not in result_type:
                print(f"  Estaciones: {result_type['total_stations']}")
                print(f"  Conexiones esenciales: {result_type['connections']['essential']}")
                print(f"  Ahorro potencial: ${result_type['costs']['savings']}")
        
        # Sugerir nuevas conexiones
        print("\n\n3. NUEVAS CONEXIONES SUGERIDAS")
        print("-" * 70)
        
        suggestions = suggest_new_connections(db, max_distance_km=3.0)
        
        if suggestions:
            print(f"\nSe encontraron {len(suggestions)} oportunidades de conexión (<3km):")
            print("\nPrioridad ALTA (transferencias entre sistemas):")
            
            high_priority = [s for s in suggestions if s['priority'] == 'high']
            for i, sug in enumerate(high_priority[:5], 1):
                print(f"\n  {i}. {sug['from']} ({sug['from_type']}) ↔ {sug['to']} ({sug['to_type']})")
                print(f"     Distancia: {sug['distance_km']} km")
                print(f"     Tiempo estimado: {sug['estimated_time_min']} minutos")
        else:
            print("\nNo se encontraron oportunidades de nuevas conexiones cercanas.")
        
        # Recomendaciones
        print("\n\n4. RECOMENDACIONES")
        print("-" * 70)
        print("\n💡 Estrategias de optimización:")
        print("  1. Mantener todas las conexiones esenciales (MST)")
        print("  2. Evaluar costo-beneficio de conexiones redundantes")
        print("  3. Priorizar nuevas conexiones entre sistemas diferentes")
        print("  4. Considerar demanda de pasajeros al tomar decisiones")
    
    finally:
        db.close()
    
    print("\n" + "=" * 70)
    print("Optimización completada")
    print("=" * 70)
