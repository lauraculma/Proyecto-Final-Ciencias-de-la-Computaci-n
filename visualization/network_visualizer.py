"""
Visualizador de la red de transporte usando NetworkX y Matplotlib
"""
import networkx as nx
import matplotlib.pyplot as plt
from typing import Optional, Dict, List
from sqlalchemy.orm import Session
from database.models import Station, Connection


def visualize_network(db: Session, show_flow: bool = False, highlight_path: Optional[List[int]] = None):
    """
    Visualiza la red de transporte completa con colores por tipo de estación
    
    Args:
        db: Sesión de base de datos
        show_flow: Si es True, muestra el grosor de aristas según capacidad
        highlight_path: Lista de IDs de estaciones para resaltar un camino
    """
    # Obtener todas las estaciones y conexiones
    stations = db.query(Station).all()
    connections = db.query(Connection).all()
    
    if not stations:
        print("❌ No hay estaciones en la base de datos")
        return
    
    # Crear grafo
    G = nx.Graph()
    
    # Agregar nodos
    for station in stations:
        G.add_node(
            station.id,
            name=station.name,
            transport_type=station.transport_type.value,
            capacity=station.capacity or 0
        )
    
    # Agregar aristas
    for conn in connections:
        if conn.from_station_id in G.nodes and conn.to_station_id in G.nodes:
            G.add_edge(
                conn.from_station_id,
                conn.to_station_id,
                weight=conn.distance,
                time=conn.travel_time,
                capacity=conn.capacity or 1000
            )
    
    # Configurar figura
    plt.figure(figsize=(16, 12))
    plt.title('Red de Transporte Publico de Bogota', fontsize=20, fontweight='bold', pad=20)
    
    # Layout del grafo (spring layout para distribución automática)
    pos = nx.spring_layout(G, k=2, iterations=50, seed=42)
    
    # Definir colores por tipo de transporte
    color_map = {
        'metro': '#FF6B6B',        # Rojo
        'transmilenio': '#FF8C00', # Naranja oscuro
        'sitp': '#2ECC71'          # Verde fuerte
    }
    
    # Agrupar nodos por tipo
    node_colors = []
    node_sizes = []
    for node in G.nodes():
        transport_type = G.nodes[node]['transport_type']
        node_colors.append(color_map.get(transport_type, '#CCCCCC'))
        # Tamaño basado en capacidad
        capacity = G.nodes[node]['capacity']
        node_sizes.append(max(300, min(1000, capacity / 5)))
    
    # Dibujar aristas
    if show_flow:
        # Grosor de aristas según capacidad
        edge_widths = []
        for (u, v) in G.edges():
            capacity = G[u][v].get('capacity', 1000)
            edge_widths.append(max(0.5, min(5, capacity / 500)))
        
        nx.draw_networkx_edges(
            G, pos,
            width=edge_widths,
            alpha=0.5,
            edge_color='#999999'
        )
    else:
        nx.draw_networkx_edges(
            G, pos,
            width=1.5,
            alpha=0.5,
            edge_color='#999999'
        )
    
    # Si hay un camino resaltado, dibujarlo
    if highlight_path and len(highlight_path) > 1:
        path_edges = list(zip(highlight_path[:-1], highlight_path[1:]))
        nx.draw_networkx_edges(
            G, pos,
            edgelist=path_edges,
            width=4,
            edge_color='#FFD700',
            style='solid',
            alpha=0.9
        )
        
        # Resaltar nodos del camino
        nx.draw_networkx_nodes(
            G, pos,
            nodelist=highlight_path,
            node_color='#FFD700',
            node_size=800,
            node_shape='o',
            edgecolors='#FF6B00',
            linewidths=3
        )
    
    # Dibujar nodos
    nx.draw_networkx_nodes(
        G, pos,
        node_color=node_colors,
        node_size=node_sizes,
        alpha=0.9,
        edgecolors='black',
        linewidths=1.5
    )
    
    # Etiquetas de nodos (nombres de estaciones)
    labels = {node: G.nodes[node]['name'] for node in G.nodes()}
    nx.draw_networkx_labels(
        G, pos,
        labels,
        font_size=7,
        font_weight='bold',
        font_color='black'
    )
    
    # Leyenda
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor=color_map['metro'], edgecolor='black', label='Metro'),
        Patch(facecolor=color_map['transmilenio'], edgecolor='black', label='TransMilenio'),
        Patch(facecolor=color_map['sitp'], edgecolor='black', label='SITP')
    ]
    
    if highlight_path:
        legend_elements.append(
            Patch(facecolor='#FFD700', edgecolor='#FF6B00', label='Ruta Resaltada')
        )
    
    plt.legend(handles=legend_elements, loc='upper left', fontsize=12, framealpha=0.9)
    
    # Estadísticas en la figura
    stats_text = f"""Estadísticas de la Red:
    • Estaciones: {G.number_of_nodes()}
    • Conexiones: {G.number_of_edges()}
    • Componentes: {nx.number_connected_components(G)}
    • Densidad: {nx.density(G):.3f}
    """
    
    plt.text(0.02, 0.02, stats_text,
             transform=plt.gcf().transFigure,
             fontsize=10,
             verticalalignment='bottom',
             bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
    
    plt.axis('off')
    plt.tight_layout()
    plt.show()
    
    print(f"\n✓ Red visualizada: {G.number_of_nodes()} estaciones, {G.number_of_edges()} conexiones")


def visualize_passenger_flow(db: Session, origin_name: str, destination_name: str):
    """
    Visualiza el flujo de pasajeros entre dos estaciones
    
    Args:
        db: Sesión de base de datos
        origin_name: Nombre (parcial) de la estación de origen
        destination_name: Nombre (parcial) de la estación de destino
    """
    from simulation.passenger_flow import simulate_passenger_routes
    
    # Simular ruta
    result = simulate_passenger_routes(db, origin_name, destination_name)
    
    if 'error' in result:
        print(f"❌ Error: {result['error']}")
        return
    
    # Obtener IDs de estaciones en el camino
    station_names = result['dijkstra']['stations']
    
    # Mapear nombres a IDs
    stations = db.query(Station).filter(Station.name.in_(station_names)).all()
    station_map = {s.name: s.id for s in stations}
    path_ids = [station_map[name] for name in station_names if name in station_map]
    
    # Visualizar con el camino resaltado
    print(f"\n🚇 Visualizando ruta: {result['origin']['name']} → {result['destination']['name']}")
    print(f"⏱️  Tiempo estimado: {result['dijkstra']['time_minutes']:.1f} minutos")
    print(f"🔄 Transbordos: {result['dijkstra']['transfers']}")
    
    visualize_network(db, show_flow=True, highlight_path=path_ids)


def visualize_optimization_suggestions(db: Session, max_distance: float = 3.0):
    """
    Visualiza sugerencias de nuevas conexiones
    
    Args:
        db: Sesión de base de datos
        max_distance: Distancia máxima para sugerir conexiones (km)
    """
    from optimization.connection_optimizer import suggest_new_connections
    
    # Obtener sugerencias
    suggestions = suggest_new_connections(db, max_distance)
    
    if not suggestions:
        print("❌ No hay sugerencias de conexiones")
        return
    
    # Obtener todas las estaciones y conexiones existentes
    stations = db.query(Station).all()
    connections = db.query(Connection).all()
    
    # Crear mapeo de nombres a IDs
    station_name_to_id = {s.name: s.id for s in stations}
    
    # Crear grafo
    G = nx.Graph()
    
    # Agregar nodos
    for station in stations:
        G.add_node(
            station.id,
            name=station.name,
            transport_type=station.transport_type.value
        )
    
    # Agregar aristas existentes
    for conn in connections:
        if conn.from_station_id in G.nodes and conn.to_station_id in G.nodes:
            G.add_edge(
                conn.from_station_id,
                conn.to_station_id,
                existing=True
            )
    
    # Agregar sugerencias como aristas punteadas
    suggested_edges = []
    for sugg in suggestions:
        if sugg['priority'] == 'high':
            from_id = station_name_to_id.get(sugg['from'])
            to_id = station_name_to_id.get(sugg['to'])
            
            if from_id and to_id and from_id in G.nodes and to_id in G.nodes:
                G.add_edge(
                    from_id,
                    to_id,
                    existing=False,
                    distance=sugg['distance_km']
                )
                suggested_edges.append((from_id, to_id))
    
    # Configurar figura
    plt.figure(figsize=(16, 12))
    plt.title('Propuestas de Optimización - Nuevas Conexiones', fontsize=20, fontweight='bold', pad=20)
    
    # Layout
    pos = nx.spring_layout(G, k=2, iterations=50, seed=42)
    
    # Colores por tipo
    color_map = {
        'metro': '#FF6B6B',
        'transmilenio': '#4ECDC4',
        'sitp': '#95E1D3'
    }
    
    node_colors = [color_map.get(G.nodes[node]['transport_type'], '#CCCCCC') for node in G.nodes()]
    
    # Dibujar aristas existentes
    existing_edges = [(u, v) for u, v, d in G.edges(data=True) if d.get('existing', False)]
    nx.draw_networkx_edges(
        G, pos,
        edgelist=existing_edges,
        width=1,
        alpha=0.3,
        edge_color='#999999'
    )
    
    # Dibujar sugerencias (en verde y punteadas)
    nx.draw_networkx_edges(
        G, pos,
        edgelist=suggested_edges,
        width=3,
        alpha=0.8,
        edge_color='#00FF00',
        style='dashed'
    )
    
    # Dibujar nodos
    nx.draw_networkx_nodes(
        G, pos,
        node_color=node_colors,
        node_size=500,
        alpha=0.9,
        edgecolors='black',
        linewidths=1.5
    )
    
    # Etiquetas
    labels = {node: G.nodes[node]['name'] for node in G.nodes()}
    nx.draw_networkx_labels(
        G, pos,
        labels,
        font_size=7,
        font_weight='bold'
    )
    
    # Leyenda
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    
    legend_elements = [
        Patch(facecolor=color_map['metro'], edgecolor='black', label='Metro'),
        Patch(facecolor=color_map['transmilenio'], edgecolor='black', label='TransMilenio'),
        Patch(facecolor=color_map['sitp'], edgecolor='black', label='SITP'),
        Line2D([0], [0], color='#999999', linewidth=1, alpha=0.5, label='Conexión Existente'),
        Line2D([0], [0], color='#00FF00', linewidth=3, linestyle='--', label='Conexión Sugerida')
    ]
    
    plt.legend(handles=legend_elements, loc='upper left', fontsize=12, framealpha=0.9)
    
    # Estadísticas
    high_priority = len([s for s in suggestions if s['priority'] == 'high'])
    stats_text = f"""Sugerencias de Optimización:
    • Total sugerencias: {len(suggestions)}
    • Alta prioridad: {high_priority}
    • Conexiones actuales: {len(existing_edges)}
    """
    
    plt.text(0.02, 0.02, stats_text,
             transform=plt.gcf().transFigure,
             fontsize=10,
             verticalalignment='bottom',
             bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.8))
    
    plt.axis('off')
    plt.tight_layout()
    plt.show()
    
    print(f"\n✓ Visualización completa: {high_priority} conexiones de alta prioridad sugeridas")
