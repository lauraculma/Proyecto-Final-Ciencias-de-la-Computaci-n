"""
Sistema de caché e indexación usando Árboles B y B+
Almacena datos de estaciones y rutas en memoria para acceso rápido
"""
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session

from data_structures.btree import BTree, BTreeIndex
from data_structures.bplus_tree import BPlusTree, BPlusTreeIndex
from database.models import Station, Route, Connection


class TransportDataCache:
    """
    Caché de datos del sistema de transporte usando árboles B y B+
    
    Árboles B: Para búsqueda e inserción eficiente
    Árboles B+: Para búsquedas por rango y acceso secuencial
    """
    
    def __init__(self):
        # Árbol B para estaciones (búsqueda por ID)
        self.stations_btree = BTreeIndex(t=3)
        
        # Árbol B+ para estaciones (búsqueda por nombre, acceso secuencial)
        self.stations_bplus = BPlusTreeIndex(order=4)
        
        # Árbol B para rutas (búsqueda por ID)
        self.routes_btree = BTreeIndex(t=3)
        
        # Árbol B+ para rutas (búsqueda por código, acceso secuencial)
        self.routes_bplus = BPlusTreeIndex(order=4)
        
        # Árbol B+ para conexiones (búsqueda por rango de distancias)
        self.connections_bplus = BPlusTreeIndex(order=4)
        
        # Contadores para estadísticas
        self.stats = {
            'stations_loaded': 0,
            'routes_loaded': 0,
            'connections_loaded': 0,
            'btree_searches': 0,
            'bplus_searches': 0,
            'range_searches': 0
        }
    
    def load_from_database(self, db: Session):
        """
        Cargar datos desde la base de datos a los árboles B y B+
        
        Args:
            db: Sesión de base de datos
        """
        print("\n🔄 Cargando datos en Árboles B y B+...")
        
        # Cargar estaciones
        stations = db.query(Station).all()
        for station in stations:
            station_data = {
                'id': station.id,
                'name': station.name,
                'code': station.code,
                'type': station.transport_type.value,
                'capacity': station.capacity,
                'lat': station.latitude,
                'lon': station.longitude
            }
            
            # Insertar en Árbol B (por ID)
            self.stations_btree.insert(station.id, station_data)
            
            # Insertar en Árbol B+ (por nombre para búsqueda secuencial)
            self.stations_bplus.insert(station.name, station_data)
            
            self.stats['stations_loaded'] += 1
        
        # Cargar rutas
        routes = db.query(Route).all()
        for route in routes:
            route_data = {
                'id': route.id,
                'name': route.name,
                'code': route.code,
                'type': route.transport_type.value,
                'capacity': route.capacity,
                'frequency': route.frequency,
                'stations': [s.id for s in route.stations]
            }
            
            # Insertar en Árbol B (por ID)
            self.routes_btree.insert(route.id, route_data)
            
            # Insertar en Árbol B+ (por código)
            self.routes_bplus.insert(route.code, route_data)
            
            self.stats['routes_loaded'] += 1
        
        # Cargar conexiones
        connections = db.query(Connection).all()
        for conn in connections:
            conn_data = {
                'id': conn.id,
                'from': conn.from_station_id,
                'to': conn.to_station_id,
                'distance': conn.distance,
                'time': conn.travel_time,
                'capacity': conn.capacity
            }
            
            # Insertar en Árbol B+ por distancia (útil para búsquedas por rango)
            # Clave compuesta: distancia + ID para unicidad
            key = (conn.distance, conn.id)
            self.connections_bplus.insert(key, conn_data)
            
            self.stats['connections_loaded'] += 1
        
        print(f"✅ Cargados: {self.stats['stations_loaded']} estaciones, "
              f"{self.stats['routes_loaded']} rutas, "
              f"{self.stats['connections_loaded']} conexiones")
    
    def search_station_by_id(self, station_id: int) -> Optional[Dict]:
        """
        Buscar estación por ID usando Árbol B
        Complejidad: O(log n)
        """
        self.stats['btree_searches'] += 1
        return self.stations_btree.search(station_id)
    
    def search_station_by_name(self, name: str) -> Optional[Dict]:
        """
        Buscar estación por nombre usando Árbol B+
        Complejidad: O(log n)
        """
        self.stats['bplus_searches'] += 1
        return self.stations_bplus.search(name)
    
    def search_route_by_code(self, code: str) -> Optional[Dict]:
        """
        Buscar ruta por código usando Árbol B+
        Complejidad: O(log n)
        """
        self.stats['bplus_searches'] += 1
        return self.routes_bplus.search(code)
    
    def get_all_stations_sorted(self) -> List[tuple]:
        """
        Obtener todas las estaciones ordenadas alfabéticamente
        Usa Árbol B+ para recorrido eficiente O(n)
        """
        return self.stations_bplus.get_all_sorted()
    
    def get_all_routes_sorted(self) -> List[tuple]:
        """
        Obtener todas las rutas ordenadas por código
        Usa Árbol B+ para recorrido eficiente O(n)
        """
        return self.routes_bplus.get_all_sorted()
    
    def search_connections_by_distance_range(self, min_dist: float, max_dist: float) -> List[Dict]:
        """
        Buscar conexiones en un rango de distancias usando Árbol B+
        Esta es una capacidad única de B+ trees
        Complejidad: O(log n + k) donde k es el número de resultados
        """
        self.stats['range_searches'] += 1
        
        # Buscar por rango en el B+ tree
        results = self.connections_bplus.range_search(
            (min_dist, 0),  # Límite inferior
            (max_dist, float('inf'))  # Límite superior
        )
        
        return [value for key, value in results]
    
    def get_stats(self) -> Dict[str, int]:
        """Obtener estadísticas de uso del caché"""
        return self.stats.copy()
    
    def print_tree_structure(self):
        """Imprimir información sobre los árboles"""
        print("\n" + "=" * 80)
        print("ESTRUCTURA DE ÁRBOLES B Y B+")
        print("=" * 80)
        
        print(f"\n📊 ESTADÍSTICAS:")
        print(f"  • Árbol B (Estaciones por ID): {self.stats['stations_loaded']} nodos")
        print(f"  • Árbol B+ (Estaciones por nombre): {self.stats['stations_loaded']} nodos")
        print(f"  • Árbol B (Rutas por ID): {self.stats['routes_loaded']} nodos")
        print(f"  • Árbol B+ (Rutas por código): {self.stats['routes_loaded']} nodos")
        print(f"  • Árbol B+ (Conexiones por distancia): {self.stats['connections_loaded']} nodos")
        
        print(f"\n🔍 BÚSQUEDAS REALIZADAS:")
        print(f"  • Búsquedas en Árbol B: {self.stats['btree_searches']}")
        print(f"  • Búsquedas en Árbol B+: {self.stats['bplus_searches']}")
        print(f"  • Búsquedas por rango (B+): {self.stats['range_searches']}")
        
        print(f"\n💡 VENTAJAS:")
        print(f"  • Árbol B: Búsqueda rápida O(log n)")
        print(f"  • Árbol B+: Búsqueda + recorrido secuencial eficiente")
        print(f"  • B+ permite búsquedas por rango sin recorrer todo el árbol")
        print("=" * 80)


# Instancia global del caché
_cache_instance = None


def get_cache() -> TransportDataCache:
    """Obtener instancia singleton del caché"""
    global _cache_instance
    if _cache_instance is None:
        _cache_instance = TransportDataCache()
    return _cache_instance


def initialize_cache(db: Session):
    """Inicializar caché con datos de la base de datos"""
    cache = get_cache()
    cache.load_from_database(db)
    return cache


# Ejemplo de uso
if __name__ == "__main__":
    from config.database import SessionLocal
    
    print("=" * 80)
    print("DEMOSTRACIÓN DE ÁRBOLES B Y B+ PARA SISTEMA DE TRANSPORTE")
    print("=" * 80)
    
    db = SessionLocal()
    
    try:
        # Inicializar caché
        cache = initialize_cache(db)
        
        # Demostrar búsquedas
        print("\n\n🔍 DEMOSTRACIONES DE BÚSQUEDA:")
        print("-" * 80)
        
        # Búsqueda en Árbol B por ID
        print("\n1. Búsqueda en Árbol B (Estación por ID=1):")
        station = cache.search_station_by_id(1)
        if station:
            print(f"   ✓ Encontrada: {station['name']} - {station['type']}")
        
        # Búsqueda en Árbol B+ por nombre
        print("\n2. Búsqueda en Árbol B+ (Estación por nombre='Calle 19'):")
        station = cache.search_station_by_name("Calle 19")
        if station:
            print(f"   ✓ Encontrada: ID={station['id']}, Tipo={station['type']}")
        
        # Búsqueda de ruta por código
        print("\n3. Búsqueda en Árbol B+ (Ruta por código='ML1'):")
        route = cache.search_route_by_code("ML1")
        if route:
            print(f"   ✓ Encontrada: {route['name']}")
            print(f"   Estaciones: {len(route['stations'])} estaciones")
        
        # Búsqueda por rango (característica de B+)
        print("\n4. Búsqueda por RANGO en Árbol B+ (Conexiones 1-5 km):")
        connections = cache.search_connections_by_distance_range(1.0, 5.0)
        print(f"   ✓ Encontradas: {len(connections)} conexiones en el rango")
        if connections:
            for i, conn in enumerate(connections[:3], 1):
                print(f"   {i}. Distancia: {conn['distance']:.2f} km, "
                      f"Tiempo: {conn['time']} min")
        
        # Obtener todos ordenados (eficiente con B+)
        print("\n5. Recorrido secuencial en Árbol B+ (Todas las estaciones ordenadas):")
        all_stations = cache.get_all_stations_sorted()
        print(f"   ✓ Total: {len(all_stations)} estaciones en orden alfabético")
        for name, data in all_stations[:5]:
            print(f"   - {name} ({data['type']})")
        if len(all_stations) > 5:
            print(f"   ... y {len(all_stations) - 5} más")
        
        # Mostrar estadísticas
        cache.print_tree_structure()
        
    finally:
        db.close()
    
    print("\n" + "=" * 80)
    print("Demostración completada")
    print("=" * 80)
