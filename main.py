"""
Sistema de Optimización del Transporte Público de Bogotá
Aplicación principal con menú interactivo
"""
import sys
from config.database import SessionLocal, init_db
from simulation.passenger_flow import simulate_passenger_routes, analyze_network_connectivity
from simulation.peak_hour_analysis import analyze_peak_hour_congestion
from optimization.connection_optimizer import optimize_connections, suggest_new_connections
from optimization.frequency_planner import optimize_frequencies
from data_structures.transport_cache import initialize_cache, get_cache


def print_header():
    """Imprimir encabezado del sistema"""
    print("\n" + "=" * 80)
    print(" " * 15 + "SISTEMA DE OPTIMIZACIÓN DE TRANSPORTE PÚBLICO")
    print(" " * 25 + "Bogotá - Metro, TransMilenio, SITP")
    print("=" * 80)


def print_menu():
    """Mostrar menú principal"""
    print("\n" + "─" * 80)
    print("MENÚ PRINCIPAL")
    print("─" * 80)
    print("1. 📊 Analizar conectividad de la red")
    print("2. 🚇 Simular ruta de pasajeros (camino más corto)")
    print("3. 🚦 Analizar congestión (flujo máximo)")
    print("4. 🔗 Optimizar conexiones (MST)")
    print("5. ⏰ Planificar frecuencias (coloreado de grafos)")
    print("6. 💡 Sugerir nuevas conexiones")
    print("7. 🗺️  Visualizar red de transporte")
    print("8. ❌ Salir")
    print("─" * 80)


def analyze_connectivity():
    """Opción 1: Analizar conectividad"""
    print("\n" + "=" * 80)
    print("ANÁLISIS DE CONECTIVIDAD DE LA RED")
    print("=" * 80)
    
    db = SessionLocal()
    try:
        result = analyze_network_connectivity(db)
        
        print(f"\n📊 Estadísticas generales:")
        print(f"  • Total de estaciones: {result['total_stations']}")
        print(f"  • Total de conexiones: {result['total_connections']}")
        print(f"  • Red conectada: {'✓ Sí' if result['is_connected'] else '✗ No'}")
        print(f"  • Componentes conexas: {result['num_components']}")
        
        print(f"\n🚉 Estaciones por tipo:")
        for stype, count in result['stations_by_type'].items():
            print(f"  • {stype.capitalize()}: {count}")
        
        print(f"\n🔗 Métricas de conectividad:")
        print(f"  • Grado promedio: {result['connectivity']['avg_degree']}")
        print(f"  • Grado máximo: {result['connectivity']['max_degree']}")
        print(f"  • Grado mínimo: {result['connectivity']['min_degree']}")
        
    finally:
        db.close()
    
    input("\nPresiona Enter para continuar...")


def simulate_route():
    """Opción 2: Simular ruta"""
    print("\n" + "=" * 80)
    print("SIMULACIÓN DE RUTA DE PASAJEROS")
    print("=" * 80)
    
    origin = input("\n🚩 Estación de origen (nombre parcial): ").strip()
    destination = input("🎯 Estación de destino (nombre parcial): ").strip()
    
    if not origin or not destination:
        print("\n❌ Debe ingresar origen y destino")
        input("Presiona Enter para continuar...")
        return
    
    db = SessionLocal()
    try:
        print("\n🔍 Buscando mejor ruta...")
        result = simulate_passenger_routes(db, origin, destination)
        
        if 'error' in result:
            print(f"\n❌ Error: {result['error']}")
        else:
            print(f"\n✓ Ruta encontrada:")
            print(f"\n  Origen: {result['origin']['name']} ({result['origin']['type']})")
            print(f"  Destino: {result['destination']['name']} ({result['destination']['type']})")
            
            print(f"\n🚇 Ruta óptima (Dijkstra):")
            print(f"  ⏱️  Tiempo: {result['dijkstra']['time_minutes']:.1f} minutos")
            print(f"  🔄 Transbordos: {result['dijkstra']['transfers']}")
            print(f"\n  📍 Recorrido:")
            for i, station in enumerate(result['dijkstra']['stations'], 1):
                prefix = "  🚩" if i == 1 else "  🎯" if i == len(result['dijkstra']['stations']) else "  🚉"
                print(f"  {prefix} {i}. {station}")
    
    finally:
        db.close()
    
    input("\nPresiona Enter para continuar...")


def analyze_congestion_menu():
    """Opción 3: Analizar congestión"""
    print("\n" + "=" * 80)
    print("ANÁLISIS DE CONGESTIÓN EN HORA PICO")
    print("=" * 80)
    
    print("\n⏰ Seleccione hora pico:")
    print("1. 🌅 Mañana (7-9 AM) - Mayor congestión")
    print("2. ☀️  Mediodía (12-2 PM) - Congestión media")
    print("3. 🌆 Tarde (5-8 PM) - Alta congestión")
    print("4. 🌙 Noche (8 PM+) - Baja congestión")
    
    hour_choice = input("\nOpción: ").strip()
    
    peak_hours = {
        "1": "morning",
        "2": "afternoon",
        "3": "evening",
        "4": "night"
    }
    
    peak_hour = peak_hours.get(hour_choice, "morning")
    
    source = input("\n🚩 Estación origen (nombre parcial): ").strip()
    sink = input("🎯 Estación destino (nombre parcial): ").strip()
    
    if not source or not sink:
        print("\n❌ Debe ingresar origen y destino")
        input("Presiona Enter para continuar...")
        return
    
    db = SessionLocal()
    try:
        print("\n🔍 Analizando mejor ruta considerando congestión...")
        result = analyze_peak_hour_congestion(db, source, sink, peak_hour)
        
        if 'error' in result:
            print(f"\n❌ Error: {result['error']}")
        else:
            print(f"\n" + "=" * 80)
            print("📊 ANÁLISIS DE RUTA ÓPTIMA")
            print("=" * 80)
            
            print(f"\n🚩 Origen: {result['source']}")
            print(f"🎯 Destino: {result['destination']}")
            print(f"⏰ Hora: {result['peak_hour']}")
            
            print(f"\n🚦 ESTADO DE CONGESTIÓN: {result['congestion_status']}")
            print(f"   Reducción por congestión: {result['congestion_reduction']}")
            print(f"   Capacidad normal: {result['capacity_original']} pax/h")
            print(f"   Capacidad en hora pico: {result['capacity_available']} pax/h")
            
            print(f"\n💡 RECOMENDACIÓN:")
            print(f"   {result['recommendation']}")
            
            print(f"\n🛤️  MEJOR RUTA ({result['total_stations']} estaciones):")
            for i, station in enumerate(result['best_route'], 1):
                prefix = "  🚩" if i == 1 else "  🎯" if i == len(result['best_route']) else "  🚉"
                print(f"{prefix} {station['name']} ({station['type']})")
            
            print(f"\n⏱️  Tiempo estimado: {result['estimated_time_minutes']} minutos")
            print(f"🔄 Transbordos: {result['transfers']}")
    
    finally:
        db.close()
    
    input("\nPresiona Enter para continuar...")


def optimize_connections_menu():
    """Opción 4: Optimizar conexiones"""
    print("\n" + "=" * 80)
    print("OPTIMIZACIÓN DE CONEXIONES (MST)")
    print("=" * 80)
    
    print("\nSeleccione sistema:")
    print("1. Todo el sistema")
    print("2. Metro")
    print("3. TransMilenio")
    print("4. SITP")
    
    choice = input("\nOpción: ").strip()
    
    transport_type = None
    if choice == "2":
        transport_type = "metro"
    elif choice == "3":
        transport_type = "transmilenio"
    elif choice == "4":
        transport_type = "sitp"
    
    db = SessionLocal()
    try:
        print("\n🔍 Optimizando conexiones...")
        result = optimize_connections(db, transport_type)
        
        if 'error' in result:
            print(f"\n❌ Error: {result['error']}")
        else:
            print(f"\n✓ Optimización completada:")
            print(f"\n  Sistema: {result['transport_type']}")
            print(f"  Estaciones: {result['total_stations']}")
            
            print(f"\n� Conexiones:")
            print(f"  • Totales: {result['connections']['total']}")
            print(f"  • Esenciales: {result['connections']['essential']}")
            print(f"  • Redundantes: {result['connections']['redundant']}")
            
            print(f"\n💰 Análisis económico:")
            print(f"  • Costo original: ${result['costs']['original']}")
            print(f"  • Costo optimizado: ${result['costs']['optimized']}")
            print(f"  • Ahorro: ${result['costs']['savings']} ({result['costs']['savings_percent']}%)")
            
            if result['redundant_connections']:
                print(f"\n📋 Conexiones redundantes (primeras 3):")
                for i, conn in enumerate(result['redundant_connections'][:3], 1):
                    print(f"  {i}. {conn['from']} ↔ {conn['to']}")
                    print(f"     Ahorro potencial: ${conn['savings_potential']}")
    
    finally:
        db.close()
    
    input("\nPresiona Enter para continuar...")


def plan_frequencies():
    """Opción 5: Planificar frecuencias"""
    print("\n" + "=" * 80)
    print("⏰ PLANIFICACIÓN DE TURNOS - COLOREADO DE GRAFOS")
    print("=" * 80)
    
    print("\n📋 Modelo de Optimización:")
    print("  • Nodos = Rutas completas (Metro, TransMilenio, SITP)")
    print("  • Aristas = Conflictos operativos entre rutas")
    print("  • Color = Turno asignado a cada ruta")
    print("\n💡 Conflictos cuando rutas comparten:")
    print("  - Estaciones comunes")
    print("  - Corredores o tramos de vía")
    print("  - Infraestructura operacional")
    print("\n🎯 Objetivo: Minimizar el número total de turnos necesarios")
    
    db = SessionLocal()
    try:
        print("\n🔍 Analizando conflictos entre rutas...")
        result = optimize_frequencies(db)
        
        if 'error' in result:
            print(f"\n❌ Error: {result['error']}")
        else:
            print(f"\n" + "=" * 80)
            print("✅ OPTIMIZACIÓN COMPLETADA")
            print("=" * 80)
            
            print(f"\n📊 RESULTADOS:")
            print(f"  • Algoritmo usado: {result['algorithm']}")
            print(f"  • Turnos necesarios: {result['total_turns_needed']}")
            print(f"  • Total de rutas: {result['total_routes']}")
            print(f"  • Conflictos detectados: {result['total_conflicts']}")
            print(f"  • Rutas por turno (promedio): {result['routes_per_turn']:.1f}")
            print(f"  • Eficiencia: {result['optimization_efficiency']:.1f}%")
            
            # Mostrar detalles de conflictos
            if result['conflict_details']:
                print(f"\n� CONFLICTOS DETECTADOS:")
                for conflict in result['conflict_details']:
                    print(f"  • {conflict['route1']} ↔ {conflict['route2']}: "
                          f"{conflict['shared_stations']} estación(es) compartida(s)")
            
            # Mostrar asignación de turnos
            print(f"\n⏰ ASIGNACIÓN DE TURNOS:")
            print(f"{'─' * 80}")
            print("  ℹ️  Rutas en el mismo turno PUEDEN operar simultáneamente")
            print("  ℹ️  Rutas en diferentes turnos evitan conflictos\n")
            
            for turn_id in sorted(result['turn_schedule'].keys()):
                routes = result['turn_schedule'][turn_id]
                print(f"  🎨 TURNO {turn_id + 1}:")
                for route in routes:
                    print(f"    ✓ {route['code']}: {route['name']} ({route['type']})")
                    print(f"      Frecuencia: cada {route['frequency']} min | "
                          f"Capacidad: {route['capacity']} pax")
                print()
            
            # Interpretación
            print(f"\n� INTERPRETACIÓN:")
            print(f"{'─' * 80}")
            if result['total_turns_needed'] == 1:
                print("  ✅ ÓPTIMO: Todas las rutas pueden operar simultáneamente")
                print("     No hay conflictos en estaciones compartidas.")
            elif result['total_turns_needed'] == 2:
                print("  ✅ BUENO: Se requieren solo 2 turnos")
                print("     Las rutas pueden alternarse eficientemente.")
            elif result['total_turns_needed'] == 3:
                print("  ⚠️  MODERADO: Se requieren 3 turnos")
                print("     Considerar mejorar infraestructura en estaciones compartidas.")
            else:
                print("  ⚠️  ALTO: Se requieren múltiples turnos")
                print("     Alta congestión. Considerar inversión en infraestructura.")
    
    finally:
        db.close()
    
    input("\nPresiona Enter para continuar...")


def suggest_connections():
    """Opción 6: Sugerir nuevas conexiones"""
    print("\n" + "=" * 80)
    print("SUGERENCIAS DE NUEVAS CONEXIONES")
    print("=" * 80)
    
    max_dist = input("\n📏 Distancia máxima (km) [3.0]: ").strip()
    max_dist = float(max_dist) if max_dist else 3.0
    
    db = SessionLocal()
    try:
        print("\n🔍 Buscando oportunidades...")
        suggestions = suggest_new_connections(db, max_dist)
        
        if suggestions:
            high_priority = [s for s in suggestions if s['priority'] == 'high']
            print(f"\n✓ Se encontraron {len(suggestions)} oportunidades")
            print(f"\n🔥 Alta prioridad (transferencias): {len(high_priority)}")
            
            for i, sug in enumerate(high_priority[:5], 1):
                print(f"\n  {i}. {sug['from']} ({sug['from_type']})")
                print(f"     ↔ {sug['to']} ({sug['to_type']})")
                print(f"     📏 Distancia: {sug['distance_km']} km")
                print(f"     ⏱️  Tiempo estimado: {sug['estimated_time_min']} min")
        else:
            print("\n❌ No se encontraron oportunidades con esos criterios")
    
    finally:
        db.close()
    
    input("\nPresiona Enter para continuar...")


def visualize_network_menu():
    """Opción 7: Visualizar red de transporte"""
    print("\n" + "=" * 80)
    print("VISUALIZACIÓN DE LA RED DE TRANSPORTE")
    print("=" * 80)
    print("\n1. 🗺️  Ver red completa")
    print("2. 🚇 Visualizar ruta entre estaciones")
    print("3. 💡 Ver propuestas de optimización")
    print("4. ↩️  Volver")
    
    choice = input("\n👉 Selecciona una opción: ").strip()
    
    # Importar módulo de visualización solo cuando se necesite
    try:
        from visualization.network_visualizer import visualize_network, visualize_passenger_flow, visualize_optimization_suggestions
    except Exception as e:
        print(f"\n❌ Error al cargar módulo de visualización: {str(e)}")
        print("💡 Asegúrate de tener instalados: pip install networkx matplotlib")
        input("\nPresiona Enter para continuar...")
        return
    
    db = SessionLocal()
    try:
        if choice == "1":
            print("\n🎨 Generando visualización de la red...")
            show_flow = input("¿Mostrar grosor de conexiones según capacidad? (s/n) [n]: ").strip().lower() == 's'
            visualize_network(db, show_flow=show_flow)
            
        elif choice == "2":
            origin = input("\n🚩 Estación de origen: ").strip()
            destination = input("🎯 Estación de destino: ").strip()
            
            if origin and destination:
                print("\n🎨 Generando visualización de la ruta...")
                visualize_passenger_flow(db, origin, destination)
            else:
                print("\n❌ Debe ingresar origen y destino")
                
        elif choice == "3":
            max_dist = input("\n📏 Distancia máxima (km) [3.0]: ").strip()
            max_dist = float(max_dist) if max_dist else 3.0
            
            print("\n🎨 Generando visualización de propuestas...")
            visualize_optimization_suggestions(db, max_dist)
            
        elif choice == "4":
            return
        else:
            print("\n❌ Opción inválida")
    
    except Exception as e:
        print(f"\n❌ Error en visualización: {str(e)}")
        import traceback
        traceback.print_exc()
    
    finally:
        db.close()
    
    input("\nPresiona Enter para continuar...")


def full_analysis():
    """Opción 7: Análisis completo"""
    print("\n" + "=" * 80)
    print("ANÁLISIS COMPLETO DEL SISTEMA")
    print("=" * 80)
    
    db = SessionLocal()
    try:
        # 1. Conectividad
        print("\n1️⃣  Analizando conectividad...")
        conn = analyze_network_connectivity(db)
        print(f"   ✓ {conn['total_stations']} estaciones, {conn['total_connections']} conexiones")
        
        # 2. Optimización de conexiones
        print("\n2️⃣  Optimizando conexiones...")
        opt = optimize_connections(db)
        if 'error' not in opt:
            print(f"   ✓ Ahorro potencial: ${opt['costs']['savings']} ({opt['costs']['savings_percent']}%)")
        
        # 3. Planificación de frecuencias
        print("\n3️⃣  Optimizando frecuencias...")
        freq = optimize_frequencies(db, 8)
        if 'error' not in freq:
            print(f"   ✓ {freq['time_slots_needed']} slots necesarios, {freq['efficiency']}")
        
        # 4. Sugerencias
        print("\n4️⃣  Buscando oportunidades de conexión...")
        sugg = suggest_new_connections(db, 3.0)
        high_priority = [s for s in sugg if s['priority'] == 'high']
        print(f"   ✓ {len(high_priority)} oportunidades de alta prioridad")
        
        print("\n" + "=" * 80)
        print("✅ ANÁLISIS COMPLETO FINALIZADO")
        print("=" * 80)
        print("\nResumen:")
        print(f"  • Red: {'Conectada ✓' if conn['is_connected'] else 'Desconectada ✗'}")
        print(f"  • Optimización: ${opt.get('costs', {}).get('savings', 0)} de ahorro")
        print(f"  • Frecuencias: {freq.get('time_slots_needed', 'N/A')} slots óptimos")
        print(f"  • Oportunidades: {len(high_priority)} nuevas conexiones sugeridas")
        
    finally:
        db.close()
    
    input("\nPresiona Enter para continuar...")


def main():
    """Función principal"""
    print_header()
    
    # Verificar base de datos
    print("\n🔍 Verificando base de datos...")
    try:
        db = SessionLocal()
        from database.models import Station
        count = db.query(Station).count()
        print(f"✓ Base de datos conectada ({count} estaciones)")
        
        # Inicializar caché con Árboles B y B+ para acceso rápido
        print("🌳 Inicializando índices (Árboles B y B+)...")
        initialize_cache(db)
        cache = get_cache()
        stats = cache.get_stats()
        print(f"✓ Índices cargados: {stats['stations_loaded']} estaciones, {stats['routes_loaded']} rutas")
        
        db.close()
    except Exception as e:
        print(f"\n❌ Error de conexión a la base de datos:")
        print(f"   {str(e)}")
        print("\n💡 Asegúrate de:")
        print("   1. PostgreSQL esté corriendo")
        print("   2. El archivo .env tenga las credenciales correctas")
        print("   3. La base de datos esté poblada (python database/seed_data.py)")
        return
    
    # Menú principal
    while True:
        print_menu()
        choice = input("\n👉 Selecciona una opción: ").strip()
        
        if choice == "1":
            analyze_connectivity()
        elif choice == "2":
            simulate_route()
        elif choice == "3":
            analyze_congestion_menu()
        elif choice == "4":
            optimize_connections_menu()
        elif choice == "5":
            plan_frequencies()
        elif choice == "6":
            suggest_connections()
        elif choice == "7":
            visualize_network_menu()
        elif choice == "8":
            print("\n👋 Gracias por usar el Sistema de Optimización")
            print("=" * 80)
            break
        else:
            print("\n❌ Opción inválida. Intenta de nuevo.")
            input("Presiona Enter para continuar...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Programa interrumpido por el usuario")
    except Exception as e:
        print(f"\n❌ Error inesperado: {str(e)}")
        import traceback
        traceback.print_exc()
