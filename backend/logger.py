#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Módulo que implementa el sistema de registro de eventos del sistema operativo simulado.

Registra y gestiona todos los eventos importantes que ocurren en el sistema,
como cambios de estado de procesos, asignación de memoria y acceso a recursos.
"""

from datetime import datetime
from typing import List, Optional
from enum import Enum
from queue import Queue
from threading import Lock

class LogLevel(Enum):
    """Niveles de importancia para los mensajes de log."""
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    DEBUG = "DEBUG"

class LogEntry:
    """Representa una entrada en el registro de eventos.
    
    Attributes:
        timestamp (datetime): Momento en que se generó el evento
        level (LogLevel): Nivel de importancia del mensaje
        message (str): Descripción del evento
        process_id (Optional[int]): ID del proceso relacionado, si aplica
    """
    
    def __init__(self, message: str, level: LogLevel = LogLevel.INFO, process_id: Optional[int] = None):
        """Inicializa una nueva entrada de log.
        
        Args:
            message: Descripción del evento
            level: Nivel de importancia del mensaje
            process_id: ID del proceso relacionado (opcional)
        """
        self.timestamp = datetime.now()
        self.level = level
        self.message = message
        self.process_id = process_id
    
    def __str__(self) -> str:
        """Convierte la entrada de log a string formateado.
        
        Returns:
            str: Representación formateada de la entrada de log
        """
        pid_info = f"[PID={self.process_id}]" if self.process_id is not None else ""
        return f"[{self.timestamp.strftime('%H:%M:%S.%f')[:-3]}] {self.level.value}: {pid_info} {self.message}"

class Logger:
    """Sistema de registro de eventos del sistema operativo simulado.
    
    Mantiene un historial de eventos y notifica a los observadores registrados.
    
    Attributes:
        max_entries (int): Número máximo de entradas a mantener en memoria
        entries (List[LogEntry]): Lista de entradas de log
        observers (List[callable]): Lista de funciones observadoras
        log_queue (Queue): Cola de mensajes de log pendientes
        lock (Lock): Cerrojo para sincronización
    """
    
    def __init__(self, max_entries: int = 1000):
        """Inicializa el sistema de registro.
        
        Args:
            max_entries: Número máximo de entradas a mantener
        """
        self.max_entries = max_entries
        self.entries: List[LogEntry] = []
        self.observers: List[callable] = []
        self.log_queue: Queue = Queue()
        self.lock = Lock()
    
    def log(self, message: str, level: LogLevel = LogLevel.INFO, process_id: Optional[int] = None) -> None:
        """Registra un nuevo evento en el sistema.
        
        Args:
            message: Descripción del evento
            level: Nivel de importancia del mensaje
            process_id: ID del proceso relacionado (opcional)
        """
        entry = LogEntry(message, level, process_id)
        
        with self.lock:
            # Agregar nueva entrada
            self.entries.append(entry)
            
            # Mantener límite de entradas
            if len(self.entries) > self.max_entries:
                self.entries.pop(0)
            
            # Notificar a observadores
            for observer in self.observers:
                observer(entry)
    
    def add_observer(self, observer: callable) -> None:
        """Registra una función observadora para notificaciones.
        
        Args:
            observer: Función que será llamada con cada nueva entrada
        """
        if observer not in self.observers:
            self.observers.append(observer)
    
    def remove_observer(self, observer: callable) -> None:
        """Elimina una función observadora.
        
        Args:
            observer: Función observadora a eliminar
        """
        if observer in self.observers:
            self.observers.remove(observer)
    
    def get_recent_entries(self, count: int = 10) -> List[LogEntry]:
        """Obtiene las entradas más recientes del registro.
        
        Args:
            count: Número de entradas a retornar
            
        Returns:
            List[LogEntry]: Lista de las últimas entradas de log
        """
        with self.lock:
            return self.entries[-count:]
    
    def get_entries_by_level(self, level: LogLevel) -> List[LogEntry]:
        """Obtiene todas las entradas de un nivel específico.
        
        Args:
            level: Nivel de importancia a filtrar
            
        Returns:
            List[LogEntry]: Lista de entradas del nivel especificado
        """
        with self.lock:
            return [entry for entry in self.entries if entry.level == level]
    
    def get_entries_by_process(self, process_id: int) -> List[LogEntry]:
        """Obtiene todas las entradas relacionadas con un proceso.
        
        Args:
            process_id: ID del proceso a filtrar
            
        Returns:
            List[LogEntry]: Lista de entradas del proceso especificado
        """
        with self.lock:
            return [entry for entry in self.entries if entry.process_id == process_id]
    
    def clear(self) -> None:
        """Limpia todas las entradas del registro."""
        with self.lock:
            self.entries.clear()