#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Módulo que implementa el planificador de procesos del sistema operativo simulado.

Gestiona las colas de procesos en diferentes estados y la planificación de los mismos.
"""

from typing import Dict, Optional
from collections import deque
from .process import Process, ProcessState
from .logger import Logger

class Scheduler:
    """Planificador de procesos que gestiona las colas de estados y la ejecución.
    
    Attributes:
        ready_queue (deque): Cola de procesos listos para ejecutar
        running_processes (Dict): Diccionario de procesos en ejecución
        blocked_queue (deque): Cola de procesos bloqueados
        logger (Logger): Sistema de registro de eventos
        quantum (int): Tiempo de quantum para Round Robin
    """
    
    def __init__(self, logger: Logger, quantum: int = 4):
        """Inicializa el planificador.
        
        Args:
            logger: Sistema de registro de eventos
            quantum: Tiempo de quantum para Round Robin (en unidades de tiempo)
        """
        self.ready_queue: deque = deque()
        self.running_processes: Dict[int, Process] = {}
        self.blocked_queue: deque = deque()
        self.logger = logger
        self.quantum = quantum
        self.current_time = 0
    
    def add_process(self, process: Process) -> None:
        """Añade un nuevo proceso a la cola de listos.
        
        Args:
            process: Proceso a añadir
        """
        process.change_state(ProcessState.READY)
        self.ready_queue.append(process)
        self.logger.log(f"Proceso {process.pid} añadido a la cola de listos")
    
    def block_process(self, pid: int, reason: str = "") -> None:
        """Bloquea un proceso en ejecución.
        
        Args:
            pid: ID del proceso a bloquear
            reason: Razón del bloqueo
        """
        if pid in self.running_processes:
            process = self.running_processes.pop(pid)
            process.change_state(ProcessState.BLOCKED)
            self.blocked_queue.append(process)
            self.logger.log(f"Proceso {pid} bloqueado: {reason}")
    
    def unblock_process(self, pid: int) -> None:
        """Desbloquea un proceso y lo mueve a la cola de listos.
        
        Args:
            pid: ID del proceso a desbloquear
        """
        for process in self.blocked_queue:
            if process.pid == pid:
                self.blocked_queue.remove(process)
                process.change_state(ProcessState.READY)
                self.ready_queue.append(process)
                self.logger.log(f"Proceso {pid} desbloqueado")
                break
    
    def schedule(self) -> None:
        """Ejecuta el algoritmo de planificación Round Robin.
        
        Selecciona el siguiente proceso a ejecutar según prioridad y quantum.
        """
        self.current_time += 1
        
        # Verificar procesos que han consumido su quantum
        for pid, process in list(self.running_processes.items()):
            if self.current_time % self.quantum == 0:
                self.running_processes.pop(pid)
                process.change_state(ProcessState.READY)
                self.ready_queue.append(process)
                self.logger.log(f"Proceso {pid} ha consumido su quantum")
        
        # Asignar CPU a procesos en espera
        while len(self.running_processes) < self._get_max_concurrent_processes():
            if not self.ready_queue:
                break
                
            # Seleccionar proceso con mayor prioridad
            next_process = max(self.ready_queue, key=lambda p: p.priority)
            self.ready_queue.remove(next_process)
            
            next_process.change_state(ProcessState.RUNNING)
            self.running_processes[next_process.pid] = next_process
            self.logger.log(f"Proceso {next_process.pid} en ejecución")
    
    def _get_max_concurrent_processes(self) -> int:
        """Determina el número máximo de procesos que pueden ejecutarse concurrentemente.
        
        Returns:
            int: Número máximo de procesos concurrentes
        """
        # Por simplicidad, permitimos 2 procesos concurrentes
        return 2
    
    def get_process_state(self, pid: int) -> Optional[ProcessState]:
        """Obtiene el estado actual de un proceso.
        
        Args:
            pid: ID del proceso
            
        Returns:
            Optional[ProcessState]: Estado del proceso o None si no existe
        """
        # Buscar en todas las colas
        for process in list(self.running_processes.values()):
            if process.pid == pid:
                return process.state
                
        for process in self.ready_queue:
            if process.pid == pid:
                return process.state
                
        for process in self.blocked_queue:
            if process.pid == pid:
                return process.state
                
        return None
    
    def get_queue_lengths(self) -> Dict[str, int]:
        """Obtiene la longitud de cada cola de procesos.
        
        Returns:
            Dict[str, int]: Diccionario con la longitud de cada cola
        """
        return {
            "ready": len(self.ready_queue),
            "running": len(self.running_processes),
            "blocked": len(self.blocked_queue)
        }
        
    def terminate_process(self, process: Process) -> None:
        """Termina un proceso, eliminándolo de todas las colas.
        
        Args:
            process: Proceso a terminar
        """
        pid = process.pid
        
        # Buscar y eliminar el proceso de todas las colas
        if pid in self.running_processes:
            self.running_processes.pop(pid)
        else:
            # Buscar en ready_queue
            for p in list(self.ready_queue):
                if p.pid == pid:
                    self.ready_queue.remove(p)
                    break
            
            # Buscar en blocked_queue
            for p in list(self.blocked_queue):
                if p.pid == pid:
                    self.blocked_queue.remove(p)
                    break
        
        self.logger.log(f"Proceso {pid} terminado")