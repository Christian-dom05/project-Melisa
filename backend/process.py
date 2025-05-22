#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Módulo que define la clase Process para representar procesos en el sistema.

Implementa la funcionalidad básica de un proceso incluyendo su estado,
requerimientos de memoria y permisos de seguridad.
"""

from enum import Enum
from typing import Optional, Dict, Any

class ProcessState(Enum):
    """Estados posibles de un proceso."""
    READY = "ready"
    RUNNING = "running"
    BLOCKED = "blocked"

class ProcessType(Enum):
    """Tipos de procesos en el servidor de juegos."""
    PLAYER = "player"      # Proceso de jugador
    GAME = "game"         # Proceso de partida
    ADMIN = "admin"       # Proceso administrativo

class Process:
    """Clase que representa un proceso en el sistema.
    
    Attributes:
        pid (int): Identificador único del proceso
        name (str): Nombre descriptivo del proceso
        process_type (ProcessType): Tipo de proceso (jugador/partida/admin)
        state (ProcessState): Estado actual del proceso
        memory_required (int): Cantidad de memoria requerida en MB
        permissions (Dict[str, bool]): Permisos de acceso a recursos
        priority (int): Prioridad del proceso (1-10, siendo 10 la más alta)
    """
    
    def __init__(self, 
                 pid: int,
                 name: str,
                 process_type: ProcessType,
                 memory_required: int,
                 priority: int = 5):
        """Inicializa un nuevo proceso.
        
        Args:
            pid: Identificador único del proceso
            name: Nombre descriptivo del proceso
            process_type: Tipo de proceso (PLAYER/GAME/ADMIN)
            memory_required: Memoria requerida en MB
            priority: Prioridad del proceso (1-10)
        """
        self.pid = pid
        self.name = name
        self.process_type = process_type
        self.state = ProcessState.READY
        self.memory_required = memory_required
        self.priority = max(1, min(10, priority))  # Limitar entre 1-10
        
        # Configurar permisos según el tipo de proceso
        self.permissions = self._set_default_permissions()
        
        # Recursos asignados al proceso
        self.allocated_memory: Optional[int] = None
        self.resources_held: Dict[str, Any] = {}
    
    def _set_default_permissions(self) -> Dict[str, bool]:
        """Configura los permisos por defecto según el tipo de proceso.
        
        Returns:
            Dict[str, bool]: Diccionario de permisos
        """
        base_permissions = {
            "read_game_state": True,
            "write_game_state": False,
            "access_database": False,
            "modify_server_config": False
        }
        
        if self.process_type == ProcessType.ADMIN:
            # Administradores tienen todos los permisos
            return {k: True for k in base_permissions}
        
        elif self.process_type == ProcessType.GAME:
            # Procesos de partida pueden modificar su estado
            base_permissions["write_game_state"] = True
            base_permissions["access_database"] = True
        
        return base_permissions
    
    def change_state(self, new_state: ProcessState) -> None:
        """Cambia el estado del proceso.
        
        Args:
            new_state: Nuevo estado para el proceso
        """
        self.state = new_state
    
    def has_permission(self, permission: str) -> bool:
        """Verifica si el proceso tiene un permiso específico.
        
        Args:
            permission: Nombre del permiso a verificar
            
        Returns:
            bool: True si tiene el permiso, False en caso contrario
        """
        return self.permissions.get(permission, False)
    
    def __str__(self) -> str:
        """Representación en string del proceso.
        
        Returns:
            str: Descripción del proceso
        """
        return f"Process(PID={self.pid}, Name={self.name}, Type={self.process_type.value}, State={self.state.value})"