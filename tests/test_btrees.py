"""
Script de prueba para verificar la implementación de Árboles B y B+
"""
from data_structures.transport_cache import initialize_cache, get_cache
from config.database import SessionLocal

def test_btree_implementation():
    print("\n" + "=" * 80)
    print("TEST: VERIFICACIÓN DE ÁRBOLES B Y B+")
    print("=" * 80)
    
    db = SessionLocal()
    
    try:
        # 1. Inicializar caché
        print("\n✅ Test 1: Inicializar caché")
        cache = initialize_cache(db)
        stats = cache.get_stats()
        print(f"   Estaciones cargadas: {stats['stations_loaded']}")
        print(f"   Rutas cargadas: {stats['routes_loaded']}")
        print(f"   Conexiones cargadas: {stats['connections_loaded']}")
        assert stats['stations_loaded'] > 0, "Debe haber estaciones"
        assert stats['routes_loaded'] > 0, "Debe haber rutas"
        assert stats['connections_loaded'] > 0, "Debe haber conexiones"
        print("   ✓ Caché inicializado correctamente")
        
        # 2. Probar búsqueda en Árbol B
        print("\n✅ Test 2: Búsqueda en Árbol B (por ID)")
        station = cache.search_station_by_id(1)
        assert station is not None, "Debe encontrar la estación ID=1"
        print(f"   Encontrada: {station['name']} - {station['type']}")
        print("   ✓ Búsqueda en B-tree funciona")
        
        # 3. Probar búsqueda en Árbol B+
        print("\n✅ Test 3: Búsqueda en Árbol B+ (por nombre)")
        all_stations = cache.get_all_stations_sorted()
        assert len(all_stations) > 0, "Debe haber estaciones ordenadas"
        first_station_name = all_stations[0][0]
        station = cache.search_station_by_name(first_station_name)
        assert station is not None, f"Debe encontrar '{first_station_name}'"
        print(f"   Encontrada: {station['name']} (ID={station['id']})")
        print("   ✓ Búsqueda en B+ tree funciona")
        
        # 4. Probar búsqueda por rango (característica única de B+)
        print("\n✅ Test 4: Búsqueda por rango en Árbol B+")
        connections = cache.search_connections_by_distance_range(0.5, 10.0)
        assert len(connections) > 0, "Debe encontrar conexiones en el rango"
        print(f"   Conexiones encontradas: {len(connections)}")
        print(f"   Primera: {connections[0]['distance']:.2f} km")
        print(f"   Última: {connections[-1]['distance']:.2f} km")
        print("   ✓ Búsqueda por rango en B+ tree funciona")
        
        # 5. Probar recorrido secuencial
        print("\n✅ Test 5: Recorrido secuencial en Árbol B+")
        all_routes = cache.get_all_routes_sorted()
        assert len(all_routes) > 0, "Debe haber rutas ordenadas"
        print(f"   Rutas ordenadas: {len(all_routes)}")
        for code, route_data in all_routes:
            print(f"   - {code}: {route_data['name']}")
        print("   ✓ Recorrido secuencial funciona")
        
        # 6. Verificar estadísticas
        print("\n✅ Test 6: Verificar estadísticas")
        stats = cache.get_stats()
        print(f"   Búsquedas en B-tree: {stats['btree_searches']}")
        print(f"   Búsquedas en B+ tree: {stats['bplus_searches']}")
        print(f"   Búsquedas por rango: {stats['range_searches']}")
        assert stats['btree_searches'] > 0, "Debe haber búsquedas en B-tree"
        assert stats['bplus_searches'] > 0, "Debe haber búsquedas en B+ tree"
        assert stats['range_searches'] > 0, "Debe haber búsquedas por rango"
        print("   ✓ Estadísticas actualizadas correctamente")
        
        # Resumen final
        print("\n" + "=" * 80)
        print("✅ TODOS LOS TESTS PASARON")
        print("=" * 80)
        print("\n📊 RESUMEN:")
        print(f"   • Árbol B (Estaciones): {stats['stations_loaded']} nodos")
        print(f"   • Árbol B+ (Estaciones): {stats['stations_loaded']} nodos")
        print(f"   • Árbol B (Rutas): {stats['routes_loaded']} nodos")
        print(f"   • Árbol B+ (Rutas): {stats['routes_loaded']} nodos")
        print(f"   • Árbol B+ (Conexiones): {stats['connections_loaded']} nodos")
        print(f"\n   • Total búsquedas B-tree: {stats['btree_searches']}")
        print(f"   • Total búsquedas B+ tree: {stats['bplus_searches']}")
        print(f"   • Total búsquedas por rango: {stats['range_searches']}")
        print("\n🎉 Implementación de Árboles B y B+ verificada exitosamente!")
        
        return True
        
    except AssertionError as e:
        print(f"\n❌ TEST FALLÓ: {str(e)}")
        return False
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()


if __name__ == "__main__":
    success = test_btree_implementation()
    exit(0 if success else 1)
