#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Módulo que implementa la gestión de recursos compartidos del sistema.

Define los diferentes tipos de recursos (motor de juego, base de datos, red)
y gestiona su acceso mediante semáforos.
"""

from enum import Enum
from typing import Dict, Optional, Set
from .process import Process
from .semaphore import SemaphoreManager
from .logger import Logger

class ResourceType(Enum):
    """Tipos de recursos disponibles en el sistema."""
    GAME_ENGINE = "game_engine"  # Motor del juego
    DATABASE = "database"        # Base de datos
    NETWORK = "network"          # Recursos de red

class Resource:
    """Representa un recurso compartido del sistema.
    
    Attributes:
        name (str): Nombre identificativo del recurso
        resource_type (ResourceType): Tipo de recurso
        max_users (int): Número máximo de usuarios simultáneos
        current_users (Set[int]): Conjunto de PIDs usando el recurso
        is_available (bool): Indica si el recurso está disponible
    """
    
    def __init__(self, name: str, resource_type: ResourceType, max_users: int):
        """Inicializa un nuevo recurso.
        
        Args:
            name: Nombre identificativo del recurso
            resource_type: Tipo de recurso
            max_users: Número máximo de usuarios simultáneos
        """
        self.name = name
        self.resource_type = resource_type
        self.max_users = max_users
        self.current_users: Set[int] = set()
        self.is_available = True
    
    def can_access(self, process: Process) -> bool:
        """Verifica si un proceso puede acceder al recurso.
        
        Args:
            process: Proceso que solicita acceso
            
        Returns:
            bool: True si el proceso puede acceder al recurso
        """
        # Verificar permisos según el tipo de recurso
        if self.resource_type == ResourceType.GAME_ENGINE:
            return process.has_permission("read_game_state")
        elif self.resource_type == ResourceType.DATABASE:
            return process.has_permission("access_database")
        elif self.resource_type == ResourceType.NETWORK:
            return True  # Todos los procesos pueden usar la red
        return False
    
    def get_state(self) -> dict:
        """Obtiene el estado actual del recurso.
        
        Returns:
            dict: Estado actual del recurso
        """
        return {
            "name": self.name,
            "type": self.resource_type.value,
            "max_users": self.max_users,
            "current_users": list(self.current_users),
            "is_available": self.is_available
        }

class ResourceManager:
    """Gestor de recursos del sistema.
    
    Coordina el acceso a los recursos compartidos mediante semáforos.
    
    Attributes:
        resources (Dict[str, Resource]): Diccionario de recursos por nombre
        semaphore_manager (SemaphoreManager): Gestor de semáforos
        logger (Logger): Sistema de registro de eventos
    """
    
    def __init__(self, semaphore_manager: SemaphoreManager, logger: Logger):
        """Inicializa el gestor de recursos.
        
        Args:
            semaphore_manager: Gestor de semáforos del sistema
            logger: Sistema de registro de eventos
        """
        self.resources: Dict[str, Resource] = {}
        self.semaphore_manager = semaphore_manager
        self.logger = logger
        self._create_default_resources()
    
    def _create_default_resources(self) -> None:
        """Crea los recursos por defecto del sistema."""
        defaults = [
            ("game_engine", ResourceType.GAME_ENGINE, 1),
            ("main_database", ResourceType.DATABASE, 3),
            ("network_interface", ResourceType.NETWORK, 5)
        ]
        
        for name, res_type, max_users in defaults:
            self.create_resource(name, res_type, max_users)
    
    def create_resource(self, name: str, resource_type: ResourceType, max_users: int) -> None:
        """Crea un nuevo recurso en el sistema.
        
        Args:
            name: Nombre del recurso
            resource_type: Tipo de recurso
            max_users: Número máximo de usuarios simultáneos
        """
        if name not in self.resources:
            self.resources[name] = Resource(name, resource_type, max_users)
            self.logger.log(f"Recurso {name} creado con {max_users} usuarios máximos")
    
    def request_resource(self, process: Process, resource_name: str) -> bool:
        """Solicita acceso a un recurso.
        
        Args:
            process: Proceso que solicita el recurso
            resource_name: Nombre del recurso solicitado
            
        Returns:
            bool: True si se concedió el acceso, False en caso contrario
        """
        resource = self.resources.get(resource_name)
        if not resource:
            self.logger.log(f"Error: Recurso {resource_name} no existe")
            return False
            
        if not resource.can_access(process):
            self.logger.log(f"Error: Proceso {process.pid} no tiene permisos para {resource_name}")
            return False
            
        semaphore = self.semaphore_manager.get_semaphore(resource_name)
        if not semaphore:
            self.logger.log(f"Error: Semáforo para {resource_name} no encontrado")
            return False
            
        if semaphore.wait(process):
            resource.current_users.add(process.pid)
            self.logger.log(f"Proceso {process.pid} accedió a {resource_name}")
            return True
            
        return False
    
    def release_resource(self, process: Process, resource_name: str) -> Optional[int]:
        """Libera un recurso previamente solicitado.
        
        Args:
            process: Proceso que libera el recurso
            resource_name: Nombre del recurso a liberar
            
        Returns:
            Optional[int]: PID del siguiente proceso a despertar, si existe
        """
        resource = self.resources.get(resource_name)
        if not resource:
            self.logger.log(f"Error: Recurso {resource_name} no existe")
            return None
            
        if process.pid not in resource.current_users:
            self.logger.log(f"Error: Proceso {process.pid} no está usando {resource_name}")
            return None
            
        semaphore = self.semaphore_manager.get_semaphore(resource_name)
        if not semaphore:
            self.logger.log(f"Error: Semáforo para {resource_name} no encontrado")
            return None
            
        resource.current_users.remove(process.pid)
        next_pid = semaphore.signal(process)
        self.logger.log(f"Proceso {process.pid} liberó {resource_name}")
        return next_pid
    
    def get_all_states(self) -> dict:
        """Obtiene el estado de todos los recursos.
        
        Returns:
            dict: Estados de todos los recursos
        """
        return {name: res.get_state() for name, res in self.resources.items()}