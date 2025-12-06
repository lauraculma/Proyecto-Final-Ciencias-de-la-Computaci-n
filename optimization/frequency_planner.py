"""
Planificador de frecuencias usando coloreado de grafos
"""
from typing import Dict, List
from sqlalchemy.orm import Session

from config.database import SessionLocal
from database.models import Route, Connection, Timetable
from algorithms.graph_coloring import dsatur_coloring, welsh_powell_coloring, get_chromatic_number, get_color_classes
from data_structures.graph import Graph


def build_conflict_graph(db: Session) -> tuple:
    """
    Construir grafo de conflictos entre rutas
    Dos rutas tienen conflicto si comparten estaciones/recursos
    
    Args:
        db: Sesión de base de datos
        
    Returns:
        Tupla (grafo, diccionario_rutas)
    """
    routes = db.query(Route).filter(Route.operational == True).all()
    
    if not routes:
        return None, {}
    
    # Crear grafo de conflictos
    g = Graph(directed=False)
    route_dict = {}
    
    for route in routes:
        g.add_node(route.id)
        route_dict[route.id] = route
    
    # Detectar conflictos (rutas que comparten estaciones)
    for i, route1 in enumerate(routes):
        stations1 = set(s.id for s in route1.stations)
        
        for route2 in routes[i+1:]:
            stations2 = set(s.id for s in route2.stations)
            
            # Si comparten al menos una estación, hay conflicto
            if stations1 & stations2:
                g.add_edge(route1.id, route2.id, 1)
    
    return g, route_dict


def optimize_frequencies(db: Session) -> Dict:
    """
    Optimizar asignación de turnos/horarios usando coloreado de grafos.
    El algoritmo asigna automáticamente turnos minimizando el número total necesario.
    Dos rutas que comparten estaciones NO pueden operar en el mismo turno.
    
    Args:
        db: Sesión de base de datos
        
    Returns:
        Diccionario con plan de turnos optimizado
    """
    # Construir grafo de conflictos
    conflict_graph, route_dict = build_conflict_graph(db)
    
    if not conflict_graph:
        return {'error': 'No hay rutas operacionales'}
    
    # Aplicar algoritmos de coloreado
    coloring_dsatur = dsatur_coloring(conflict_graph)
    coloring_wp = welsh_powell_coloring(conflict_graph)
    
    # Usar el mejor resultado (menos colores = menos turnos)
    colors_dsatur = get_chromatic_number(coloring_dsatur)
    colors_wp = get_chromatic_number(coloring_wp)
    
    if colors_dsatur <= colors_wp:
        coloring = coloring_dsatur
        algorithm = "DSATUR"
        num_turns = colors_dsatur
    else:
        coloring = coloring_wp
        algorithm = "Welsh-Powell"
        num_turns = colors_wp
    
    # Agrupar rutas por turno (color)
    color_classes = get_color_classes(coloring)
    
    # Crear plan de turnos
    turn_schedule = {}
    
    for turn_id, route_ids in color_classes.items():
        routes_info = []
        
        for route_id in route_ids:
            route = route_dict[route_id]
            
            routes_info.append({
                'id': route.id,
                'name': route.name,
                'code': route.code,
                'type': route.transport_type.value,
                'frequency': route.frequency,
                'capacity': route.capacity,
                'stations': len(route.stations),
                'start_time': route.start_time,
                'end_time': route.end_time
            })
        
        turn_schedule[turn_id] = routes_info
    
    # Calcular conflictos evitados
    total_conflicts = conflict_graph.get_edge_count()
    
    # Calcular estaciones compartidas por cada conflicto
    conflict_details = []
    for route1_id in route_dict:
        stations1 = set(s.id for s in route_dict[route1_id].stations)
        for route2_id in route_dict:
            if route1_id < route2_id:  # Evitar duplicados
                stations2 = set(s.id for s in route_dict[route2_id].stations)
                shared = stations1 & stations2
                if shared:
                    conflict_details.append({
                        'route1': route_dict[route1_id].code,
                        'route2': route_dict[route2_id].code,
                        'shared_stations': len(shared)
                    })
    
    return {
        'algorithm': algorithm,
        'total_turns_needed': num_turns,
        'total_routes': len(route_dict),
        'total_conflicts': total_conflicts,
        'conflict_details': conflict_details,
        'turn_schedule': turn_schedule,
        'routes_per_turn': len(route_dict) / num_turns,
        'optimization_efficiency': (1 - (num_turns - 1) / len(route_dict)) * 100 if len(route_dict) > 1 else 100
    }


def create_time_schedule(turn_schedule: Dict, operation_hours: int = 16) -> Dict:
    """
    Crear horario operacional rotando turnos a lo largo del día
    
    Args:
        turn_schedule: Plan de turnos del optimizador
        operation_hours: Horas de operación total (ej: 6 AM a 10 PM = 16 horas)
        
    Returns:
        Horario con franjas horarias asignadas a cada turno
    """
    num_turns = len(turn_schedule)
    hours_per_turn = operation_hours / num_turns
    
    schedule = {}
    start_hour = 6  # Inicio de operaciones: 6 AM
    
    for turn_id in sorted(turn_schedule.keys()):
        turn_start = start_hour + (turn_id * hours_per_turn)
        turn_end = turn_start + hours_per_turn
        
        # Formatear rango horario
        start_h = int(turn_start)
        start_m = int((turn_start % 1) * 60)
        end_h = int(turn_end)
        end_m = int((turn_end % 1) * 60)
        
        time_range = f"{start_h:02d}:{start_m:02d}-{end_h:02d}:{end_m:02d}"
        
        schedule[time_range] = [
            {
                'route': r['name'],
                'code': r['code'],
                'type': r['type'],
                'frequency': r['frequency']
            }
            for r in turn_schedule[turn_id]
        ]
    
    return schedule


# Ejemplo de uso
if __name__ == "__main__":
    print("=" * 80)
    print("     OPTIMIZACIÓN DE TURNOS DE OPERACIÓN - COLOREADO DE GRAFOS")
    print("=" * 80)
    
    db = SessionLocal()
    
    try:
        print("\n🔍 Analizando conflictos entre rutas...")
        print("-" * 80)
        
        result = optimize_frequencies(db)
        
        if 'error' not in result:
            print(f"\n✅ OPTIMIZACIÓN COMPLETADA")
            print(f"\n📊 Resultados:")
            print(f"  • Algoritmo usado: {result['algorithm']}")
            print(f"  • Turnos necesarios: {result['total_turns_needed']}")
            print(f"  • Total de rutas: {result['total_routes']}")
            print(f"  • Conflictos detectados: {result['total_conflicts']}")
            print(f"  • Rutas por turno (promedio): {result['routes_per_turn']:.1f}")
            print(f"  • Eficiencia de optimización: {result['optimization_efficiency']:.1f}%")
            
            # Mostrar detalles de conflictos
            if result['conflict_details']:
                print(f"\n🚦 CONFLICTOS DETECTADOS:")
                print("-" * 80)
                for conflict in result['conflict_details']:
                    print(f"  • {conflict['route1']} ↔ {conflict['route2']}: "
                          f"{conflict['shared_stations']} estación(es) compartida(s)")
            
            # Mostrar asignación de turnos
            print(f"\n⏰ ASIGNACIÓN DE TURNOS:")
            print("-" * 80)
            print("  (Rutas en el mismo turno PUEDEN operar simultáneamente)")
            print("  (Rutas en diferentes turnos NO deben operar al mismo tiempo)\n")
            
            for turn_id in sorted(result['turn_schedule'].keys()):
                routes = result['turn_schedule'][turn_id]
                print(f"  TURNO {turn_id + 1}:")
                for route in routes:
                    print(f"    ✓ {route['code']}: {route['name']}")
                    print(f"      - Tipo: {route['type']}")
                    print(f"      - Frecuencia: cada {route['frequency']} min")
                    print(f"      - Capacidad: {route['capacity']} pasajeros")
                    print(f"      - Horario: {route['start_time']} - {route['end_time']}")
                print()
            
            # Crear horario ejemplo
            print("\n📅 EJEMPLO DE HORARIO ROTATIVO (6 AM - 10 PM):")
            print("-" * 80)
            
            schedule = create_time_schedule(result['turn_schedule'], operation_hours=16)
            
            for time_range in sorted(schedule.keys()):
                routes = schedule[time_range]
                print(f"\n  {time_range}")
                for route in routes:
                    print(f"    • {route['code']}: {route['route']}")
            
            # Recomendaciones
            print("\n\n💡 INTERPRETACIÓN:")
            print("-" * 80)
            print(f"\n  El sistema requiere {result['total_turns_needed']} turno(s) diferente(s) para evitar")
            print(f"  que rutas conflictivas operen simultáneamente en estaciones compartidas.")
            
            if result['total_turns_needed'] == 1:
                print("\n  ✅ ÓPTIMO: Todas las rutas pueden operar simultáneamente")
                print("     (No hay conflictos de recursos compartidos)")
            elif result['total_turns_needed'] == 2:
                print("\n  ✅ BUENO: Se requieren solo 2 turnos")
                print("     (Operación puede alternarse eficientemente)")
            elif result['total_turns_needed'] == 3:
                print("\n  ⚠️  MODERADO: Se requieren 3 turnos")
                print("     (Considerar mejorar infraestructura compartida)")
            else:
                print("\n  ⚠️  ALTO: Se requieren múltiples turnos")
                print("     (Alta congestión en estaciones compartidas)")
                print("     Considerar:")
                print("       - Agregar carriles/vías exclusivas")
                print("       - Construir estaciones adicionales")
                print("       - Revisar trazo de rutas")
            
            print("\n\n📋 RECOMENDACIONES DE IMPLEMENTACIÓN:")
            print("-" * 80)
            print("  1. Aplicar turnos rotativos en horas pico (6-9 AM, 5-8 PM)")
            print("  2. En horas valle, permitir operación simultánea")
            print("  3. Coordinar con operadores para respetar turnos asignados")
            print("  4. Monitorear demanda y ajustar distribución de turnos")
            print("  5. Evaluar inversión en infraestructura para reducir conflictos")
        else:
            print(f"\n❌ Error: {result['error']}")
        
    finally:
        db.close()
    
    print("\n" + "=" * 80)
    print("Optimización completada")
    print("=" * 80)
