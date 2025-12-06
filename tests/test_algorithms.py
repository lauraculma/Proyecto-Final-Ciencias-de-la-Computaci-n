"""
Tests básicos para el sistema de transporte
"""
import pytest
from data_structures.graph import Graph, TransportGraph
from data_structures.priority_queue import MinPriorityQueue
from algorithms.shortest_path import dijkstra, shortest_path
from algorithms.max_flow import FlowNetwork, edmonds_karp
from algorithms.mst import kruskal
from algorithms.graph_coloring import greedy_coloring


class TestDataStructures:
    """Tests para estructuras de datos"""
    
    def test_graph_creation(self):
        """Test creación de grafo"""
        g = Graph(directed=False)
        g.add_edge(1, 2, 5)
        g.add_edge(2, 3, 3)
        
        assert len(g.nodes) == 3
        assert g.get_edge_count() == 2
        assert g.get_degree(2) == 2
    
    def test_priority_queue(self):
        """Test cola de prioridad"""
        pq = MinPriorityQueue()
        pq.push('a', 3)
        pq.push('b', 1)
        pq.push('c', 2)
        
        assert pq.pop()[0] == 'b'  # Menor prioridad
        assert pq.pop()[0] == 'c'
        assert pq.pop()[0] == 'a'


class TestShortestPath:
    """Tests para algoritmos de caminos mínimos"""
    
    def test_dijkstra(self):
        """Test algoritmo de Dijkstra"""
        g = Graph(directed=False)
        g.add_edge(1, 2, 1)
        g.add_edge(2, 3, 2)
        g.add_edge(1, 3, 4)
        
        path, dist = shortest_path(g, 1, 3)
        
        assert path == [1, 2, 3]
        assert dist == 3


class TestMaxFlow:
    """Tests para flujo máximo"""
    
    def test_edmonds_karp(self):
        """Test algoritmo de Edmonds-Karp"""
        network = FlowNetwork()
        network.add_edge(1, 2, 10)
        network.add_edge(1, 3, 10)
        network.add_edge(2, 4, 10)
        network.add_edge(3, 4, 10)
        
        max_flow, _ = edmonds_karp(network, 1, 4)
        
        assert max_flow == 20


class TestMST:
    """Tests para árboles de recubrimiento mínimo"""
    
    def test_kruskal(self):
        """Test algoritmo de Kruskal"""
        g = Graph(directed=False)
        g.add_edge(1, 2, 1)
        g.add_edge(2, 3, 2)
        g.add_edge(1, 3, 3)
        
        mst_edges, total_weight = kruskal(g)
        
        assert len(mst_edges) == 2  # V-1 aristas
        assert total_weight == 3  # 1 + 2


class TestGraphColoring:
    """Tests para coloreado de grafos"""
    
    def test_greedy_coloring(self):
        """Test coloreado greedy"""
        g = Graph(directed=False)
        g.add_edge(1, 2, 1)
        g.add_edge(2, 3, 1)
        g.add_edge(3, 1, 1)  # Triángulo
        
        coloring = greedy_coloring(g)
        
        # Verificar que vecinos tienen colores diferentes
        assert coloring[1] != coloring[2]
        assert coloring[2] != coloring[3]
        assert coloring[3] != coloring[1]


if __name__ == "__main__":
    # Ejecutar tests
    print("=" * 70)
    print("EJECUTANDO TESTS DEL SISTEMA")
    print("=" * 70)
    
    # Tests manuales sin pytest
    print("\n1. Test Graph...")
    test_ds = TestDataStructures()
    test_ds.test_graph_creation()
    print("   ✓ Graph OK")
    
    test_ds.test_priority_queue()
    print("   ✓ PriorityQueue OK")
    
    print("\n2. Test Shortest Path...")
    test_sp = TestShortestPath()
    test_sp.test_dijkstra()
    print("   ✓ Dijkstra OK")
    
    print("\n3. Test Max Flow...")
    test_mf = TestMaxFlow()
    test_mf.test_edmonds_karp()
    print("   ✓ Edmonds-Karp OK")
    
    print("\n4. Test MST...")
    test_mst = TestMST()
    test_mst.test_kruskal()
    print("   ✓ Kruskal OK")
    
    print("\n5. Test Graph Coloring...")
    test_gc = TestGraphColoring()
    test_gc.test_greedy_coloring()
    print("   ✓ Coloring OK")
    
    print("\n" + "=" * 70)
    print("✅ TODOS LOS TESTS PASARON")
    print("=" * 70)
