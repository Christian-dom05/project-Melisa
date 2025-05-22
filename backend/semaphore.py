#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Módulo que implementa semáforos para control de concurrencia.

Provee mecanismos de sincronización para el acceso a recursos compartidos
entre múltiples procesos.
"""

from typing import Set, Optional
from .process import Process
from .logger import Logger

class Semaphore:
    """Implementación de un semáforo para control de concurrencia.
    
    Attributes:
        name (str): Nombre identificativo del semáforo
        value (int): Valor actual del semáforo
        max_value (int): Valor máximo permitido
        waiting_processes (Set[int]): Conjunto de PIDs de procesos esperando
        logger (Logger): Sistema de registro de eventos
    """
    
    def __init__(self, name: str, initial_value: int, max_value: int, logger: Logger):
        """Inicializa un nuevo semáforo.
        
        Args:
            name: Nombre identificativo del semáforo
            initial_value: Valor inicial del semáforo
            max_value: Valor máximo permitido
            logger: Sistema de registro de eventos
        """
        self.name = name
        self.value = initial_value
        self.max_value = max_value
        self.waiting_processes: Set[int] = set()
        self.logger = logger
        self.current_process: Optional[int] = None
    
    def wait(self, process: Process) -> bool:
        """Operación wait (P) del semáforo.
        
        Args:
            process: Proceso que solicita el recurso
            
        Returns:
            bool: True si el proceso obtiene el recurso, False si debe esperar
        """
        if self.value > 0:
            self.value -= 1
            self.current_process = process.pid
            self.logger.log(f"Proceso {process.pid} adquirió el semáforo {self.name}")
            return True
        else:
            self.waiting_processes.add(process.pid)
            self.logger.log(f"Proceso {process.pid} esperando por el semáforo {self.name}")
            return False
    
    def signal(self, process: Process) -> Optional[int]:
        """Operación signal (V) del semáforo.
        
        Args:
            process: Proceso que libera el recurso
            
        Returns:
            Optional[int]: PID del siguiente proceso a despertar, si existe
        """
        if process.pid != self.current_process:
            self.logger.log(f"Error: Proceso {process.pid} intentó liberar semáforo {self.name} sin poseerlo")
            return None
            
        self.value += 1
        if self.value > self.max_value:
            self.value = self.max_value
            
        self.current_process = None
        self.logger.log(f"Proceso {process.pid} liberó el semáforo {self.name}")
        
        # Despertar siguiente proceso en espera
        if self.waiting_processes:
            next_pid = self.waiting_processes.pop()
            self.logger.log(f"Despertando proceso {next_pid} en semáforo {self.name}")
            return next_pid
            
        return None
    
    def get_state(self) -> dict:
        """Obtiene el estado actual del semáforo.
        
        Returns:
            dict: Estado actual del semáforo
        """
        return {
            "name": self.name,
            "value": self.value,
            "max_value": self.max_value,
            "current_process": self.current_process,
            "waiting_processes": list(self.waiting_processes)
        }

class SemaphoreManager:
    """Gestor de semáforos del sistema.
    
    Mantiene y coordina todos los semáforos creados para los diferentes recursos.
    
    Attributes:
        semaphores (dict): Diccionario de semáforos por nombre
        logger (Logger): Sistema de registro de eventos
    """
    
    def __init__(self, logger: Logger):
        """Inicializa el gestor de semáforos.
        
        Args:
            logger: Sistema de registro de eventos
        """
        self.semaphores = {}
        self.logger = logger
        self._create_default_semaphores()
    
    def _create_default_semaphores(self) -> None:
        """Crea los semáforos por defecto para los recursos del sistema."""
        defaults = {
            "game_engine": (1, 1),  # Semáforo binario para el motor de juego
            "database": (3, 3),    # Permite 3 conexiones simultáneas a la BD
            "network": (5, 5)      # Permite 5 conexiones de red simultáneas
        }
        
        for name, (initial, max_value) in defaults.items():
            self.create_semaphore(name, initial, max_value)
    
    def create_semaphore(self, name: str, initial_value: int, max_value: int) -> None:
        """Crea un nuevo semáforo.
        
        Args:
            name: Nombre del semáforo
            initial_value: Valor inicial
            max_value: Valor máximo permitido
        """
        if name not in self.semaphores:
            self.semaphores[name] = Semaphore(name, initial_value, max_value, self.logger)
            self.logger.log(f"Semáforo {name} creado con valor inicial {initial_value}")
    
    def get_semaphore(self, name: str) -> Optional[Semaphore]:
        """Obtiene un semáforo por su nombre.
        
        Args:
            name: Nombre del semáforo
            
        Returns:
            Optional[Semaphore]: Semáforo solicitado o None si no existe
        """
        return self.semaphores.get(name)
    
    def get_all_states(self) -> dict:
        """Obtiene el estado de todos los semáforos.
        
        Returns:
            dict: Estados de todos los semáforos
        """
        return {name: sem.get_state() for name, sem in self.semaphores.items()}