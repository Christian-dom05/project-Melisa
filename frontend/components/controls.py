#!/usr/bin/env python
# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import ttk
from backend.scheduler import Scheduler
from backend.memory_manager import MemoryManager
from backend.logger import Logger
from backend.process import Process, ProcessType, ProcessState

class Controls(ttk.Frame):
    """Widget que proporciona controles para interactuar con el sistema.
    
    Attributes:
        scheduler (Scheduler): Planificador de procesos
        memory_manager (MemoryManager): Gestor de memoria
        logger (Logger): Sistema de registro de eventos
        process_listbox: Referencia al widget ProcessListbox
    """
    
    def __init__(self, parent: ttk.Frame, scheduler: Scheduler,
                 memory_manager: MemoryManager, logger: Logger, 
                 process_listbox):
        """Inicializa el widget de controles.
        
        Args:
            parent: Widget padre en la jerarquía
            scheduler: Planificador de procesos
            memory_manager: Gestor de memoria
            logger: Sistema de registro de eventos
            process_listbox: Referencia al widget ProcessListbox
        """
        super().__init__(parent)
        self.scheduler = scheduler
        self.memory_manager = memory_manager
        self.logger = logger
        self.process_listbox = process_listbox
        
        self._create_widgets()
        self._setup_layout()
        
        # Contador para PIDs
        self._next_pid = 1
    
    def _create_widgets(self) -> None:
        """Crea los widgets de control."""
        # Frame para creación de procesos
        self.create_frame = ttk.LabelFrame(self, text="Crear Proceso", padding="5")
        
        # Tipo de proceso
        ttk.Label(self.create_frame, text="Tipo:").grid(row=0, column=0, padx=5)
        self.type_var = tk.StringVar(value=ProcessType.PLAYER.value)
        self.type_combo = ttk.Combobox(
            self.create_frame,
            textvariable=self.type_var,
            values=[t.value for t in ProcessType],
            state="readonly",
            width=10,
            style='TCombobox'
        )
        self.type_combo.grid(row=0, column=1, padx=5)
        
        # Memoria requerida
        ttk.Label(self.create_frame, text="Memoria (MB):").grid(row=0, column=2, padx=5)
        self.memory_var = tk.StringVar(value="64")
        self.memory_entry = ttk.Entry(
            self.create_frame,
            textvariable=self.memory_var,
            width=8,
            style='Custom.TEntry'
        )
        self.memory_entry.grid(row=0, column=3, padx=5)
        
        # Prioridad
        ttk.Label(self.create_frame, text="Prioridad (1-10):").grid(row=0, column=4, padx=5)
        self.priority_var = tk.StringVar(value="5")
        self.priority_entry = ttk.Entry(
            self.create_frame,
            textvariable=self.priority_var,
            width=5,
            style='Custom.TEntry'
        )
        self.priority_entry.grid(row=0, column=5, padx=5)
        
        # Botón crear
        self.create_button = ttk.Button(
            self.create_frame,
            text="Crear Proceso",
            command=self._create_process
        )
        self.create_button.grid(row=0, column=6, padx=10)
        
        # Frame para acciones
        self.actions_frame = ttk.LabelFrame(self, text="Acciones", padding="5")
        
        # Botón para bloquear proceso
        self.block_button = ttk.Button(
            self.actions_frame,
            text="Bloquear Proceso",
            command=self._block_process
        )
        self.block_button.pack(side=tk.LEFT, padx=5)
        
        # Botón para desbloquear proceso
        self.unblock_button = ttk.Button(
            self.actions_frame,
            text="Desbloquear Proceso",
            command=self._unblock_process
        )
        self.unblock_button.pack(side=tk.LEFT, padx=5)
        
        # Botón para terminar proceso
        self.terminate_button = ttk.Button(
            self.actions_frame,
            text="Terminar Proceso",
            command=self._terminate_process
        )
        self.terminate_button.pack(side=tk.LEFT, padx=5)
        
        # Botón para desfragmentar memoria
        self.defrag_button = ttk.Button(
            self.actions_frame,
            text="Desfragmentar Memoria",
            command=self._defragment_memory,
            style='Accent.TButton'
        )
        self.defrag_button.pack(side=tk.LEFT, padx=5)
    
    def _setup_layout(self) -> None:
        """Configura la disposición de los widgets."""
        # Frame de creación
        self.create_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Frame de acciones
        self.actions_frame.pack(fill=tk.X, padx=5, pady=5)
    
    def _create_process(self) -> None:
        """Crea un nuevo proceso con los parámetros especificados."""
        try:
            # Obtener valores
            process_type = ProcessType(self.type_var.get())
            memory = int(self.memory_var.get())
            priority = int(self.priority_var.get())
            
            # Validar valores
            if memory <= 0:
                raise ValueError("La memoria debe ser positiva")
            if not (1 <= priority <= 10):
                raise ValueError("La prioridad debe estar entre 1 y 10")
            
            # Crear proceso
            process = Process(
                pid=self._next_pid,
                name=f"{process_type.value}_{self._next_pid}",
                process_type=process_type,
                memory_required=memory,
                priority=priority
            )
            
            # Intentar asignar memoria
            if self.memory_manager.allocate(process.pid, memory):
                self.scheduler.add_process(process)
                self._next_pid += 1
            else:
                self.logger.log(
                    f"No hay suficiente memoria para el proceso (requiere {memory}MB)",
                    level="ERROR"
                )
            
        except ValueError as e:
            self.logger.log(f"Error al crear proceso: {str(e)}", level="ERROR")
    
    def _block_process(self) -> None:
        """Bloquea el proceso seleccionado."""
        from backend.logger import LogLevel  # Importar LogLevel para los niveles de log
        
        # Obtener el proceso seleccionado
        pid, state = self.process_listbox.get_selected_process()
        
        if pid is None:
            self.logger.log("No se ha seleccionado ningún proceso", level=LogLevel.ERROR)
            return
            
        if state != ProcessState.RUNNING:
            self.logger.log("Solo se pueden bloquear procesos en ejecución", level=LogLevel.ERROR)
            return
            
        try:
            # Buscar el proceso en running_processes
            process = self.scheduler.running_processes.get(pid)
            if process:
                # Cambiar el estado a bloqueado
                self.scheduler.block_process(pid, "Bloqueado por el usuario")
                self.logger.log(f"Proceso {pid} bloqueado con éxito")
            else:
                self.logger.log(f"No se encontró el proceso {pid} en ejecución", level=LogLevel.ERROR)
        except Exception as e:
            self.logger.log(f"Error al bloquear el proceso: {str(e)}", level=LogLevel.ERROR)
    
    def _unblock_process(self) -> None:
        """Desbloquea el proceso seleccionado."""
        from backend.logger import LogLevel  # Importar LogLevel para los niveles de log
        
        # Obtener el proceso seleccionado
        pid, state = self.process_listbox.get_selected_process()
        
        if pid is None:
            self.logger.log("No se ha seleccionado ningún proceso", level=LogLevel.ERROR)
            return
            
        if state != ProcessState.BLOCKED:
            self.logger.log("Solo se pueden desbloquear procesos bloqueados", level=LogLevel.ERROR)
            return
            
        try:
            # Buscar el proceso en blocked_queue
            process = next((p for p in self.scheduler.blocked_queue if p.pid == pid), None)
            if process:
                # Cambiar el estado a listo
                self.scheduler.unblock_process(pid)  # Corregido: pasar pid en lugar de process
                self.logger.log(f"Proceso {pid} desbloqueado con éxito")
            else:
                self.logger.log(f"No se encontró el proceso {pid} bloqueado", level=LogLevel.ERROR)
        except Exception as e:
            self.logger.log(f"Error al desbloquear el proceso: {str(e)}", level=LogLevel.ERROR)
    
    def _terminate_process(self) -> None:
        """Termina el proceso seleccionado."""
        from backend.logger import LogLevel  # Importar LogLevel para los niveles de log
        
        # Obtener el proceso seleccionado
        pid, state = self.process_listbox.get_selected_process()
        
        if pid is None:
            self.logger.log("No se ha seleccionado ningún proceso", level=LogLevel.ERROR)
            return
            
        try:
            # Buscar el proceso en todas las colas
            process = None
            if state == ProcessState.READY:
                process = next((p for p in self.scheduler.ready_queue if p.pid == pid), None)
            elif state == ProcessState.RUNNING:
                process = self.scheduler.running_processes.get(pid)
            elif state == ProcessState.BLOCKED:
                process = next((p for p in self.scheduler.blocked_queue if p.pid == pid), None)
            
            if process:
                # Liberar memoria y terminar el proceso
                self.memory_manager.deallocate(pid)
                self.scheduler.terminate_process(process)
                self.logger.log(f"Proceso {pid} terminado con éxito")
            else:
                self.logger.log(f"No se pudo encontrar el proceso {pid}", level=LogLevel.ERROR) 
        except Exception as e:
            self.logger.log(f"Error al terminar el proceso: {str(e)}", level=LogLevel.ERROR)
    
    def _defragment_memory(self) -> None:
        """Desfragmenta la memoria moviendo todos los bloques ocupados al inicio."""
        from backend.logger import LogLevel
        
        try:
            # Obtener el estado de fragmentación antes
            stats_before = self.memory_manager.get_memory_stats()
            
            # Ejecutar la desfragmentación
            self.memory_manager.defragment()
            
            # Obtener el estado después
            stats_after = self.memory_manager.get_memory_stats()
            
            # Registrar el evento
            if stats_before["fragmentation"] and not stats_after["fragmentation"]:
                self.logger.log("Memoria desfragmentada exitosamente")
            elif not stats_before["fragmentation"]:
                self.logger.log("La memoria no estaba fragmentada")
                
        except Exception as e:
            self.logger.log(f"Error al desfragmentar la memoria: {str(e)}", level=LogLevel.ERROR)