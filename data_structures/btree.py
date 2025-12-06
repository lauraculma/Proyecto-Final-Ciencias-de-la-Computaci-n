"""
Implementación simplificada de índice B-tree
Nota: PostgreSQL ya proporciona índices B-tree nativos, pero incluimos
esta implementación educativa para completar los requerimientos del proyecto.
"""
from typing import Any, List, Optional, Tuple
from dataclasses import dataclass


@dataclass
class BTreeNode:
    """Nodo del árbol B"""
    keys: List[Any]
    values: List[Any]  # Valores asociados con las claves
    children: List['BTreeNode']
    is_leaf: bool
    
    def __init__(self, is_leaf: bool = True):
        self.keys = []
        self.values = []  # Inicializar lista de valores
        self.children = []
        self.is_leaf = is_leaf


class BTree:
    """
    Implementación de Árbol B
    Orden mínimo t (cada nodo tiene entre t-1 y 2t-1 claves)
    """
    
    def __init__(self, t: int = 3):
        """
        Inicializar B-tree
        
        Args:
            t: Orden mínimo del árbol (grado mínimo)
        """
        if t < 2:
            raise ValueError("El orden mínimo debe ser al menos 2")
        
        self.t = t  # Grado mínimo
        self.root = BTreeNode(is_leaf=True)
    
    def search(self, key: Any, node: Optional[BTreeNode] = None) -> Tuple[Optional[BTreeNode], int]:
        """
        Buscar una clave en el árbol
        
        Args:
            key: Clave a buscar
            node: Nodo desde donde iniciar la búsqueda (por defecto raíz)
            
        Returns:
            Tupla (nodo, índice) si se encuentra, (None, -1) si no
        """
        if node is None:
            node = self.root
        
        # Buscar en el nodo actual
        i = 0
        while i < len(node.keys) and key > node.keys[i]:
            i += 1
        
        # Si encontramos la clave
        if i < len(node.keys) and key == node.keys[i]:
            return node, i
        
        # Si es hoja y no encontramos, no existe
        if node.is_leaf:
            return None, -1
        
        # Buscar en hijo apropiado
        return self.search(key, node.children[i])
    
    def insert(self, key: Any, value: Any = None):
        """
        Insertar una clave (y opcionalmente un valor) en el árbol
        
        Args:
            key: Clave a insertar
            value: Valor asociado con la clave
        """
        root = self.root
        
        # Si la raíz está llena, dividir
        if len(root.keys) == 2 * self.t - 1:
            new_root = BTreeNode(is_leaf=False)
            new_root.children.append(self.root)
            self._split_child(new_root, 0)
            self.root = new_root
        
        self._insert_non_full(self.root, key, value)
    
    def _insert_non_full(self, node: BTreeNode, key: Any, value: Any = None):
        """Insertar en un nodo que no está lleno"""
        i = len(node.keys) - 1
        
        if node.is_leaf:
            # Insertar en hoja
            node.keys.append(None)
            node.values.append(None)
            while i >= 0 and key < node.keys[i]:
                node.keys[i + 1] = node.keys[i]
                node.values[i + 1] = node.values[i]
                i -= 1
            node.keys[i + 1] = key
            node.keys[i + 1] = key
            node.values[i + 1] = value
        else:
            # Insertar en nodo interno
            while i >= 0 and key < node.keys[i]:
                i -= 1
            i += 1
            
            # Si el hijo está lleno, dividir
            if len(node.children[i].keys) == 2 * self.t - 1:
                self._split_child(node, i)
                if key > node.keys[i]:
                    i += 1
            
            self._insert_non_full(node.children[i], key, value)
    
    def _split_child(self, parent: BTreeNode, index: int):
        """Dividir un hijo lleno"""
        t = self.t
        full_child = parent.children[index]
        new_child = BTreeNode(is_leaf=full_child.is_leaf)
        
        # Mover la mitad superior de claves y valores al nuevo nodo
        mid_key = full_child.keys[t - 1]
        mid_value = full_child.values[t - 1]
        new_child.keys = full_child.keys[t:]
        new_child.values = full_child.values[t:]
        full_child.keys = full_child.keys[:t - 1]
        full_child.values = full_child.values[:t - 1]
        
        # Si no es hoja, mover hijos también
        if not full_child.is_leaf:
            new_child.children = full_child.children[t:]
            full_child.children = full_child.children[:t]
        
        # Insertar clave media en el padre
        parent.keys.insert(index, mid_key)
        parent.values.insert(index, mid_value)
        parent.children.insert(index + 1, new_child)
    
    def traverse(self, node: Optional[BTreeNode] = None) -> List[Any]:
        """
        Recorrer el árbol en orden (retorna claves)
        
        Returns:
            Lista de claves en orden
        """
        if node is None:
            node = self.root
        
        result = []
        i = 0
        
        for i in range(len(node.keys)):
            if not node.is_leaf:
                result.extend(self.traverse(node.children[i]))
            result.append(node.keys[i])
        
        if not node.is_leaf:
            result.extend(self.traverse(node.children[i + 1]))
        
        return result
    
    def traverse_values(self, node: Optional[BTreeNode] = None) -> List[Any]:
        """
        Recorrer el árbol en orden (retorna valores)
        
        Returns:
            Lista de valores en orden
        """
        if node is None:
            node = self.root
        
        result = []
        i = 0
        
        for i in range(len(node.keys)):
            if not node.is_leaf:
                result.extend(self.traverse_values(node.children[i]))
            result.append(node.values[i])
        
        if not node.is_leaf:
            result.extend(self.traverse_values(node.children[i + 1]))
        
        return result
    
    def __contains__(self, key: Any) -> bool:
        """Verificar si una clave existe en el árbol"""
        node, _ = self.search(key)
        return node is not None
    
    def __repr__(self):
        return f"BTree(t={self.t}, keys={len(self.traverse())})"


class BTreeIndex:
    """
    Índice B-tree para mapear claves a valores
    Similar a un diccionario pero con orden mantenido
    """
    
    def __init__(self, t: int = 3):
        self.tree = BTree(t)
        self.key_value_map = {}  # Mapeo adicional para valores
    
    def insert(self, key: Any, value: Any):
        """Insertar par clave-valor"""
        self.tree.insert(key, value)
        self.key_value_map[key] = value
    
    def search(self, key: Any) -> Optional[Any]:
        """Buscar valor por clave"""
        node, _ = self.tree.search(key)
        if node is not None:
            return self.key_value_map.get(key)
        return None
    
    def get_all_sorted(self) -> List[Tuple[Any, Any]]:
        """Obtener todos los pares clave-valor ordenados"""
        sorted_keys = self.tree.traverse()
        return [(key, self.key_value_map[key]) for key in sorted_keys]
    
    def __getitem__(self, key: Any) -> Any:
        result = self.search(key)
        if result is None:
            raise KeyError(key)
        return result
    
    def __setitem__(self, key: Any, value: Any):
        self.insert(key, value)
    
    def __contains__(self, key: Any) -> bool:
        return key in self.tree
    
    def __repr__(self):
        return f"BTreeIndex(size={len(self.key_value_map)})"
