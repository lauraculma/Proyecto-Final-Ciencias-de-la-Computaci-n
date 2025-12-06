"""
Implementación de Árbol B+ para indexación de datos
Los árboles B+ son especialmente útiles para bases de datos y sistemas de archivos
"""
from typing import Any, List, Optional, Tuple
from dataclasses import dataclass


@dataclass
class BPlusNode:
    """Nodo del árbol B+"""
    keys: List[Any]
    children: List['BPlusNode']
    is_leaf: bool
    next_leaf: Optional['BPlusNode'] = None  # Enlace al siguiente nodo hoja
    values: List[Any] = None  # Solo para hojas
    
    def __init__(self, is_leaf: bool = True):
        self.keys = []
        self.children = []
        self.is_leaf = is_leaf
        self.next_leaf = None
        if is_leaf:
            self.values = []


class BPlusTree:
    """
    Implementación de Árbol B+
    Todas las claves y valores se almacenan en las hojas
    Los nodos internos solo contienen claves para navegación
    """
    
    def __init__(self, order: int = 4):
        """
        Inicializar B+ tree
        
        Args:
            order: Orden del árbol (número máximo de hijos por nodo)
        """
        if order < 3:
            raise ValueError("El orden debe ser al menos 3")
        
        self.order = order
        self.root = BPlusNode(is_leaf=True)
        self.first_leaf = self.root  # Referencia a la primera hoja para recorrido secuencial
    
    def search(self, key: Any) -> Optional[Any]:
        """
        Buscar un valor por clave
        
        Args:
            key: Clave a buscar
            
        Returns:
            Valor asociado o None si no existe
        """
        node = self._find_leaf(key)
        
        # Buscar en la hoja
        for i, k in enumerate(node.keys):
            if k == key:
                return node.values[i]
        
        return None
    
    def _find_leaf(self, key: Any) -> BPlusNode:
        """Encontrar la hoja que debería contener la clave"""
        node = self.root
        
        while not node.is_leaf:
            # Encontrar el hijo apropiado
            i = 0
            while i < len(node.keys) and key >= node.keys[i]:
                i += 1
            node = node.children[i]
        
        return node
    
    def insert(self, key: Any, value: Any):
        """
        Insertar un par clave-valor
        
        Args:
            key: Clave a insertar
            value: Valor asociado
        """
        leaf = self._find_leaf(key)
        
        # Insertar en la hoja en orden
        i = 0
        while i < len(leaf.keys) and key > leaf.keys[i]:
            i += 1
        
        # Si la clave ya existe, actualizar valor
        if i < len(leaf.keys) and leaf.keys[i] == key:
            leaf.values[i] = value
            return
        
        # Insertar nueva clave y valor
        leaf.keys.insert(i, key)
        leaf.values.insert(i, value)
        
        # Si la hoja se desborda, dividir
        if len(leaf.keys) >= self.order:
            self._split_leaf(leaf)
    
    def _split_leaf(self, leaf: BPlusNode):
        """Dividir una hoja que está llena"""
        mid = len(leaf.keys) // 2
        
        # Crear nueva hoja con la mitad superior
        new_leaf = BPlusNode(is_leaf=True)
        new_leaf.keys = leaf.keys[mid:]
        new_leaf.values = leaf.values[mid:]
        new_leaf.next_leaf = leaf.next_leaf
        
        # Actualizar hoja original
        leaf.keys = leaf.keys[:mid]
        leaf.values = leaf.values[:mid]
        leaf.next_leaf = new_leaf
        
        # Insertar clave en el padre
        key_to_promote = new_leaf.keys[0]
        self._insert_in_parent(leaf, key_to_promote, new_leaf)
    
    def _insert_in_parent(self, left: BPlusNode, key: Any, right: BPlusNode):
        """Insertar clave en el nodo padre"""
        # Si left es la raíz, crear nueva raíz
        if left == self.root:
            new_root = BPlusNode(is_leaf=False)
            new_root.keys = [key]
            new_root.children = [left, right]
            self.root = new_root
            return
        
        # Encontrar padre
        parent = self._find_parent(self.root, left)
        
        if parent is None:
            return
        
        # Insertar en el padre
        i = 0
        while i < len(parent.children) and parent.children[i] != left:
            i += 1
        
        parent.keys.insert(i, key)
        parent.children.insert(i + 1, right)
        
        # Si el padre se desborda, dividir
        if len(parent.keys) >= self.order:
            self._split_internal(parent)
    
    def _split_internal(self, node: BPlusNode):
        """Dividir un nodo interno que está lleno"""
        mid = len(node.keys) // 2
        key_to_promote = node.keys[mid]
        
        # Crear nuevo nodo con la mitad superior
        new_node = BPlusNode(is_leaf=False)
        new_node.keys = node.keys[mid + 1:]
        new_node.children = node.children[mid + 1:]
        
        # Actualizar nodo original
        node.keys = node.keys[:mid]
        node.children = node.children[:mid + 1]
        
        # Insertar en el padre
        self._insert_in_parent(node, key_to_promote, new_node)
    
    def _find_parent(self, current: BPlusNode, child: BPlusNode) -> Optional[BPlusNode]:
        """Encontrar el padre de un nodo"""
        if current.is_leaf or not current.children:
            return None
        
        for c in current.children:
            if c == child:
                return current
            
            if not c.is_leaf:
                parent = self._find_parent(c, child)
                if parent:
                    return parent
        
        return None
    
    def range_search(self, start_key: Any, end_key: Any) -> List[Tuple[Any, Any]]:
        """
        Búsqueda por rango (característica clave de B+ trees)
        
        Args:
            start_key: Clave inicial
            end_key: Clave final
            
        Returns:
            Lista de pares (clave, valor) en el rango
        """
        result = []
        leaf = self._find_leaf(start_key)
        
        # Recorrer hojas usando enlaces
        while leaf:
            for i, key in enumerate(leaf.keys):
                if start_key <= key <= end_key:
                    result.append((key, leaf.values[i]))
                elif key > end_key:
                    return result
            
            leaf = leaf.next_leaf
        
        return result
    
    def get_all_sorted(self) -> List[Tuple[Any, Any]]:
        """
        Obtener todos los pares clave-valor en orden
        Aprovecha los enlaces entre hojas para eficiencia O(n)
        """
        result = []
        leaf = self.first_leaf
        
        while leaf:
            for i in range(len(leaf.keys)):
                result.append((leaf.keys[i], leaf.values[i]))
            leaf = leaf.next_leaf
        
        return result
    
    def __contains__(self, key: Any) -> bool:
        """Verificar si una clave existe"""
        return self.search(key) is not None
    
    def __getitem__(self, key: Any) -> Any:
        result = self.search(key)
        if result is None:
            raise KeyError(key)
        return result
    
    def __setitem__(self, key: Any, value: Any):
        self.insert(key, value)
    
    def __repr__(self):
        return f"BPlusTree(order={self.order}, items={len(self.get_all_sorted())})"


class BPlusTreeIndex:
    """
    Índice B+ tree para acceso rápido y búsquedas por rango
    Ideal para sistemas de bases de datos
    """
    
    def __init__(self, order: int = 4):
        self.tree = BPlusTree(order)
    
    def insert(self, key: Any, value: Any):
        """Insertar par clave-valor"""
        self.tree.insert(key, value)
    
    def search(self, key: Any) -> Optional[Any]:
        """Buscar valor por clave"""
        return self.tree.search(key)
    
    def range_search(self, start_key: Any, end_key: Any) -> List[Tuple[Any, Any]]:
        """Búsqueda por rango"""
        return self.tree.range_search(start_key, end_key)
    
    def get_all_sorted(self) -> List[Tuple[Any, Any]]:
        """Obtener todos en orden"""
        return self.tree.get_all_sorted()
    
    def __getitem__(self, key: Any) -> Any:
        return self.tree[key]
    
    def __setitem__(self, key: Any, value: Any):
        self.tree[key] = value
    
    def __contains__(self, key: Any) -> bool:
        return key in self.tree
    
    def __repr__(self):
        return f"BPlusTreeIndex(items={len(self.tree.get_all_sorted())})"
