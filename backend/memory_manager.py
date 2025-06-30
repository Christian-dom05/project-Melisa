#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Módulo que implementa la gestión de memoria dinámica del sistema operativo simulado.

Utiliza el algoritmo First Fit para la asignación de memoria y mantiene un registro
de los bloques de memoria libres y ocupados.
"""

from typing import List, Tuple, Optional
from dataclasses import dataclass

@dataclass
class MemoryBlock:
    """Representa un bloque de memoria en el sistema.
    
    Attributes:
        start: Dirección de inicio del bloque
        size: Tamaño del bloque en MB
        is_free: Indica si el bloque está libre
        process_id: ID del proceso que ocupa el bloque (si está ocupado)
        was_used: Indica si el bloque ha sido ocupado alguna vez
    """
    start: int
    size: int
    is_free: bool = True
    process_id: Optional[int] = None
    was_used: bool = False

class MemoryManager:
    """Gestor de memoria que implementa el algoritmo First Fit.
    
    Attributes:
        total_memory: Tamaño total de la memoria en MB
        blocks: Lista de bloques de memoria
    """
    
    def __init__(self, total_memory: int):
        """Inicializa el gestor de memoria.
        
        Args:
            total_memory: Tamaño total de la memoria en MB
        """
        self.total_memory = total_memory
        self.blocks: List[MemoryBlock] = [MemoryBlock(0, total_memory)]
    
    def allocate(self, process_id: int, size: int) -> bool:
        """Asigna un bloque de memoria a un proceso usando First Fit.
        
        Args:
            process_id: ID del proceso que solicita memoria
            size: Cantidad de memoria solicitada en MB
            
        Returns:
            bool: True si se pudo asignar la memoria, False en caso contrario
        """
        # Buscar el primer bloque libre con suficiente espacio
        for i, block in enumerate(self.blocks):
            if block.is_free and block.size >= size:
                # Si el bloque es más grande de lo necesario, dividirlo
                if block.size > size:
                    # Crear un nuevo bloque con el espacio sobrante
                    new_block = MemoryBlock(
                        start=block.start + size,
                        size=block.size - size,
                        is_free=True,
                        was_used=block.was_used  # Mantener el estado de was_used del bloque original
                    )
                    self.blocks.insert(i + 1, new_block)
                
                # Asignar el bloque al proceso
                block.size = size
                block.is_free = False
                block.process_id = process_id
                block.was_used = True  # Marcar como usado
                
                return True
                
        return False  # No se encontró un bloque libre con suficiente espacio
    
    def deallocate(self, process_id: int) -> None:
        """Libera la memoria asignada a un proceso.
        
        Args:
            process_id: ID del proceso cuya memoria se liberará
        """
        for block in self.blocks:
            if not block.is_free and block.process_id == process_id:
                block.is_free = True
                block.process_id = None
                block.was_used = True  # Marcamos este bloque como usado (fragmentado)
                break  # Solo procesamos un bloque por llamada
        
        # Fusionar bloques libres adyacentes
        self._merge_adjacent_free_blocks()
    
    def _merge_adjacent_free_blocks(self) -> None:
        """Fusiona bloques libres adyacentes para evitar fragmentación."""
        i = 0
        while i < len(self.blocks) - 1:
            current_block = self.blocks[i]
            next_block = self.blocks[i + 1]
            
            if current_block.is_free and next_block.is_free:
                # Fusionar los bloques
                current_block.size += next_block.size
                self.blocks.pop(i + 1)
            else:
                i += 1
    
    def get_memory_map(self) -> List[Tuple[int, int, bool, Optional[int], bool]]:
        """Obtiene el mapa actual de la memoria.
        
        Returns:
            List[Tuple]: Lista de tuplas (inicio, tamaño, está_libre, id_proceso, es_fragmentado)
        """
        blocks = []
        
        # Para cada bloque, determinar si está fragmentado
        # Un bloque está fragmentado si está libre y ha sido usado anteriormente
        for block in self.blocks:
            is_fragmented = block.is_free and block.was_used
            blocks.append((block.start, block.size, block.is_free, block.process_id, is_fragmented))
        
        return blocks
        
    def defragment(self) -> None:
        """Desfragmenta la memoria moviendo todos los bloques ocupados al inicio."""
        # Separar bloques libres y ocupados
        free_blocks = []
        used_blocks = []
        
        for block in self.blocks:
            if block.is_free:
                # Al desfragmentar, marcamos todos los bloques libres como no usados (verde)
                block.was_used = False
                free_blocks.append(block)
            else:
                used_blocks.append(block)
        
        # Reconstruir la lista de bloques con los usados primero
        self.blocks = used_blocks + free_blocks
        
        # Recalcular las direcciones de inicio
        current_pos = 0
        for block in self.blocks:
            block.start = current_pos
            current_pos += block.size
            
        # Fusionar bloques libres adyacentes
        self._merge_adjacent_free_blocks()
    
    def get_memory_stats(self) -> dict:
        """Obtiene estadísticas del uso de memoria.
        
        Returns:
            dict: Diccionario con estadísticas de memoria
        """
        used_memory = sum(b.size for b in self.blocks if not b.is_free)
        free_memory = self.total_memory - used_memory
        num_blocks = len(self.blocks)
        num_free_blocks = sum(1 for b in self.blocks if b.is_free)
        
        return {
            "total_memory": self.total_memory,
            "used_memory": used_memory,
            "free_memory": free_memory,
            "num_blocks": num_blocks,
            "num_free_blocks": num_free_blocks,
            "fragmentation": num_free_blocks > 1
        }