"""
Algoritmos de Coloreado de Grafos para planificación de recursos
"""
from typing import Dict, List, Set, Optional, Tuple
from data_structures.graph import Graph


def greedy_coloring(graph: Graph) -> Dict[int, int]:
    """
    Coloreado greedy básico de grafo.
    Asigna el color más bajo disponible a cada nodo.
    
    Args:
        graph: Grafo a colorear
        
    Returns:
        Diccionario {nodo: color}
    """
    colors = {}
    
    # Procesar nodos en orden
    for node in sorted(graph.nodes):
        # Colores usados por vecinos
        neighbor_colors = set()
        for neighbor, _ in graph.get_neighbors(node):
            if neighbor in colors:
                neighbor_colors.add(colors[neighbor])
        
        # Asignar el color más bajo disponible
        color = 0
        while color in neighbor_colors:
            color += 1
        colors[node] = color
    
    return colors


def welsh_powell_coloring(graph: Graph) -> Dict[int, int]:
    """
    Algoritmo de Welsh-Powell para coloreado de grafos.
    Más eficiente que greedy básico - ordena nodos por grado descendente.
    
    Args:
        graph: Grafo a colorear
        
    Returns:
        Diccionario {nodo: color}
    """
    # Ordenar nodos por grado (descendente)
    nodes_by_degree = sorted(
        graph.nodes,
        key=lambda n: graph.get_degree(n),
        reverse=True
    )
    
    colors = {}
    
    for node in nodes_by_degree:
        # Colores usados por vecinos
        neighbor_colors = set()
        for neighbor, _ in graph.get_neighbors(node):
            if neighbor in colors:
                neighbor_colors.add(colors[neighbor])
        
        # Asignar el color más bajo disponible
        color = 0
        while color in neighbor_colors:
            color += 1
        colors[node] = color
    
    return colors


def dsatur_coloring(graph: Graph) -> Dict[int, int]:
    """
    Algoritmo DSATUR (Degree of Saturation) para coloreado de grafos.
    Generalmente produce mejores resultados que Welsh-Powell.
    
    En cada paso, colorea el nodo con mayor saturación
    (mayor número de colores diferentes en sus vecinos).
    
    Args:
        graph: Grafo a colorear
        
    Returns:
        Diccionario {nodo: color}
    """
    colors = {}
    uncolored = set(graph.nodes)
    
    # Comenzar con el nodo de mayor grado
    if not uncolored:
        return colors
    
    first_node = max(uncolored, key=lambda n: graph.get_degree(n))
    colors[first_node] = 0
    uncolored.remove(first_node)
    
    while uncolored:
        # Calcular saturación de cada nodo no coloreado
        saturation = {}
        for node in uncolored:
            neighbor_colors = set()
            for neighbor, _ in graph.get_neighbors(node):
                if neighbor in colors:
                    neighbor_colors.add(colors[neighbor])
            saturation[node] = len(neighbor_colors)
        
        # Seleccionar nodo con mayor saturación
        # (desempate por mayor grado)
        max_sat = max(saturation.values())
        candidates = [n for n in uncolored if saturation[n] == max_sat]
        next_node = max(candidates, key=lambda n: graph.get_degree(n))
        
        # Colorear el nodo
        neighbor_colors = set()
        for neighbor, _ in graph.get_neighbors(next_node):
            if neighbor in colors:
                neighbor_colors.add(colors[neighbor])
        
        color = 0
        while color in neighbor_colors:
            color += 1
        
        colors[next_node] = color
        uncolored.remove(next_node)
    
    return colors


def get_chromatic_number(coloring: Dict[int, int]) -> int:
    """
    Obtener número cromático (cantidad de colores usados)
    
    Args:
        coloring: Diccionario de coloreado
        
    Returns:
        Número de colores usados
    """
    if not coloring:
        return 0
    return max(coloring.values()) + 1


def get_color_classes(coloring: Dict[int, int]) -> Dict[int, List[int]]:
    """
    Agrupar nodos por color
    
    Args:
        coloring: Diccionario de coloreado
        
    Returns:
        Diccionario {color: [lista_de_nodos]}
    """
    color_classes = {}
    for node, color in coloring.items():
        if color not in color_classes:
            color_classes[color] = []
        color_classes[color].append(node)
    return color_classes


def is_valid_coloring(graph: Graph, coloring: Dict[int, int]) -> bool:
    """
    Verificar si un coloreado es válido
    (nodos adyacentes tienen colores diferentes)
    
    Args:
        graph: Grafo
        coloring: Diccionario de coloreado
        
    Returns:
        True si es válido, False si no
    """
    for node in graph.nodes:
        node_color = coloring.get(node)
        if node_color is None:
            return False  # Nodo no coloreado
        
        for neighbor, _ in graph.get_neighbors(node):
            neighbor_color = coloring.get(neighbor)
            if neighbor_color == node_color:
                return False  # Vecinos con mismo color
    
    return True


def schedule_frequencies(
    routes: List[int],
    conflicts: List[Tuple[int, int]]
) -> Dict[int, int]:
    """
    Aplicar coloreado de grafos para planificar frecuencias de servicio.
    Rutas conflictivas (que comparten recursos) deben tener frecuencias diferentes.
    
    Args:
        routes: Lista de IDs de rutas
        conflicts: Lista de pares de rutas que tienen conflictos
        
    Returns:
        Diccionario {ruta_id: slot_de_frecuencia}
    """
    # Crear grafo de conflictos
    g = Graph(directed=False)
    
    for route in routes:
        g.add_node(route)
    
    for r1, r2 in conflicts:
        g.add_edge(r1, r2, 1)
    
    # Aplicar DSATUR (generalmente mejor resultado)
    coloring = dsatur_coloring(g)
    
    return coloring


def compare_coloring_algorithms(graph: Graph) -> Dict[str, Dict[int, int]]:
    """
    Comparar los tres algoritmos de coloreado
    
    Args:
        graph: Grafo a colorear
        
    Returns:
        Diccionario con resultados de cada algoritmo
    """
    results = {}
    
    # Greedy
    greedy = greedy_coloring(graph)
    results['Greedy'] = {
        'coloring': greedy,
        'colors_used': get_chromatic_number(greedy),
        'valid': is_valid_coloring(graph, greedy)
    }
    
    # Welsh-Powell
    wp = welsh_powell_coloring(graph)
    results['Welsh-Powell'] = {
        'coloring': wp,
        'colors_used': get_chromatic_number(wp),
        'valid': is_valid_coloring(graph, wp)
    }
    
    # DSATUR
    dsatur = dsatur_coloring(graph)
    results['DSATUR'] = {
        'coloring': dsatur,
        'colors_used': get_chromatic_number(dsatur),
        'valid': is_valid_coloring(graph, dsatur)
    }
    
    return results


# Ejemplo de uso
if __name__ == "__main__":
    print("=" * 70)
    print("ALGORITMOS DE COLOREADO DE GRAFOS")
    print("Aplicación: Planificación de Frecuencias de Transporte")
    print("=" * 70)
    
    # Crear grafo de ejemplo (conflictos entre rutas)
    g = Graph(directed=False)
    
    # Rutas
    routes = list(range(1, 8))
    for route in routes:
        g.add_node(route)
    
    # Conflictos (rutas que comparten recursos y no pueden operar simultáneamente)
    conflicts = [
        (1, 2), (1, 3), (1, 4),
        (2, 3), (2, 5),
        (3, 4), (3, 6),
        (4, 5), (4, 6),
        (5, 7),
        (6, 7),
    ]
    
    print(f"\nRutas: {routes}")
    print(f"Conflictos (rutas que comparten recursos):")
    for r1, r2 in conflicts:
        g.add_edge(r1, r2, 1)
        print(f"  Ruta {r1} ↔ Ruta {r2}")
    
    # Comparar algoritmos
    print("\n" + "=" * 70)
    print("COMPARACIÓN DE ALGORITMOS:")
    print("=" * 70)
    
    results = compare_coloring_algorithms(g)
    
    for algo_name, result in results.items():
        print(f"\n{algo_name}:")
        print(f"  Colores usados: {result['colors_used']}")
        print(f"  Válido: {'✓' if result['valid'] else '✗'}")
        
        color_classes = get_color_classes(result['coloring'])
        print(f"  Asignación por slot de frecuencia:")
        for color in sorted(color_classes.keys()):
            routes_in_slot = color_classes[color]
            print(f"    Slot {color}: Rutas {routes_in_slot}")
    
    # Mejor resultado
    best_algo = min(results.items(), key=lambda x: x[1]['colors_used'])
    print("\n" + "=" * 70)
    print(f"MEJOR RESULTADO: {best_algo[0]}")
    print(f"Slots de frecuencia necesarios: {best_algo[1]['colors_used']}")
    print("=" * 70)
    
    # Interpretación para transporte
    print("\nINTERPRETACIÓN PARA TRANSPORTE:")
    print(f"  • Se necesitan {best_algo[1]['colors_used']} slots de tiempo diferentes")
    print(f"  • Rutas en el mismo slot pueden operar simultáneamente")
    print(f"  • Rutas en slots diferentes deben operar en horarios separados")
    
    color_classes = get_color_classes(best_algo[1]['coloring'])
    print(f"\nEJEMPLO DE PROGRAMACIÓN:")
    time_slots = ["06:00-08:00", "08:00-10:00", "10:00-12:00", "12:00-14:00"]
    for color in sorted(color_classes.keys()):
        if color < len(time_slots):
            routes_list = color_classes[color]
            print(f"  {time_slots[color]}: Rutas {routes_list}")
