"""
Implementación de Cola de Prioridad (Min-Heap)
Utilizada en algoritmos como Dijkstra y A*
"""
import heapq
from typing import Any, List, Tuple, Optional


class PriorityQueue:
    """
    Cola de prioridad basada en min-heap
    """
    
    def __init__(self):
        """Inicializar cola de prioridad vacía"""
        self._heap: List[Tuple[float, int, Any]] = []
        self._counter = 0  # Para desempate en caso de igual prioridad
        self._entry_finder = {}  # Mapeo de items a entradas
        
    def push(self, item: Any, priority: float):
        """
        Agregar un elemento a la cola
        
        Args:
            item: Elemento a agregar
            priority: Prioridad (menor valor = mayor prioridad)
        """
        if item in self._entry_finder:
            self.remove(item)
        
        entry = [priority, self._counter, item]
        self._entry_finder[item] = entry
        heapq.heappush(self._heap, entry)
        self._counter += 1
    
    def pop(self) -> Tuple[Any, float]:
        """
        Extraer el elemento con mayor prioridad (menor valor)
        
        Returns:
            Tupla (item, priority)
            
        Raises:
            IndexError: Si la cola está vacía
        """
        while self._heap:
            priority, count, item = heapq.heappop(self._heap)
            if item in self._entry_finder:
                del self._entry_finder[item]
                return item, priority
        raise IndexError("pop from empty priority queue")
    
    def remove(self, item: Any):
        """
        Eliminar un elemento de la cola
        
        Args:
            item: Elemento a eliminar
        """
        if item in self._entry_finder:
            entry = self._entry_finder.pop(item)
            entry[-1] = None  # Marcar como eliminado
    
    def update_priority(self, item: Any, new_priority: float):
        """
        Actualizar la prioridad de un elemento
        
        Args:
            item: Elemento a actualizar
            new_priority: Nueva prioridad
        """
        self.remove(item)
        self.push(item, new_priority)
    
    def peek(self) -> Optional[Tuple[Any, float]]:
        """
        Ver el elemento con mayor prioridad sin extraerlo
        
        Returns:
            Tupla (item, priority) o None si está vacía
        """
        while self._heap:
            priority, count, item = self._heap[0]
            if item in self._entry_finder:
                return item, priority
            heapq.heappop(self._heap)
        return None
    
    def is_empty(self) -> bool:
        """Verificar si la cola está vacía"""
        return len(self._entry_finder) == 0
    
    def __len__(self):
        """Obtener número de elementos en la cola"""
        return len(self._entry_finder)
    
    def __contains__(self, item: Any):
        """Verificar si un elemento está en la cola"""
        return item in self._entry_finder
    
    def __repr__(self):
        return f"PriorityQueue(size={len(self)})"


class MaxPriorityQueue(PriorityQueue):
    """
    Cola de prioridad basada en max-heap
    Mayor valor = mayor prioridad
    """
    
    def push(self, item: Any, priority: float):
        """Agregar elemento (invirtiendo prioridad para max-heap)"""
        super().push(item, -priority)
    
    def pop(self) -> Tuple[Any, float]:
        """Extraer elemento con mayor prioridad"""
        item, priority = super().pop()
        return item, -priority
    
    def peek(self) -> Optional[Tuple[Any, float]]:
        """Ver elemento con mayor prioridad"""
        result = super().peek()
        if result:
            item, priority = result
            return item, -priority
        return None
    
    def update_priority(self, item: Any, new_priority: float):
        """Actualizar prioridad"""
        super().update_priority(item, -new_priority)


# Alias para claridad
MinPriorityQueue = PriorityQueue
