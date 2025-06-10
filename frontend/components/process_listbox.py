#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Componente de interfaz gráfica para mostrar las colas de procesos.

Muestra los procesos en sus diferentes estados (ready, running, blocked)
y permite interactuar con ellos.
"""

import tkinter as tk
from tkinter import ttk
from typing import Dict, List

from backend.scheduler import Scheduler
from backend.process import Process, ProcessState

class ProcessListbox(ttk.Frame):
    """Widget que muestra las colas de procesos del sistema.
    
    Attributes:
        scheduler (Scheduler): Planificador de procesos
        ready_list (tk.Listbox): Lista de procesos ready
        running_list (tk.Listbox): Lista de procesos running
        blocked_list (tk.Listbox): Lista de procesos blocked
    """
    
    def __init__(self, parent: ttk.Frame, scheduler: Scheduler):
        """Inicializa el widget de listas de procesos.
        
        Args:
            parent: Widget padre en la jerarquía
            scheduler: Planificador de procesos
        """
        super().__init__(parent)
        self.scheduler = scheduler
        self.selected_pid = None
        self.selected_state = None
        
        # Crear las listas para cada estado
        self._create_lists()
        self._setup_layout()
        
        # Configurar eventos de selección
        self._setup_selection_events()
    
    def _create_lists(self) -> None:
        """Crea las listas para cada estado de proceso."""
        # Frame para Ready
        self.ready_frame = ttk.LabelFrame(self, text="Cola Ready")
        self.ready_list = tk.Listbox(
            self.ready_frame,
            height=10,
            selectmode=tk.SINGLE,
            font=("Consolas", 10),
            bg='#2E2E2E',
            fg='white',
            selectbackground='#4A4A4A',
            selectforeground='white'
        )
        self.ready_scroll = ttk.Scrollbar(self.ready_frame, orient=tk.VERTICAL)
        self.ready_list.config(yscrollcommand=self.ready_scroll.set)
        self.ready_scroll.config(command=self.ready_list.yview)
        
        # Frame para Running
        self.running_frame = ttk.LabelFrame(self, text="Procesos en Ejecución")
        self.running_list = tk.Listbox(
            self.running_frame,
            height=4,
            selectmode=tk.SINGLE,
            font=("Consolas", 10),
            bg='#2E2E2E',
            fg='white',
            selectbackground='#4A4A4A',
            selectforeground='white'
        )
        
        # Frame para Blocked
        self.blocked_frame = ttk.LabelFrame(self, text="Cola Blocked")
        self.blocked_list = tk.Listbox(
            self.blocked_frame,
            height=6,
            selectmode=tk.SINGLE,
            font=("Consolas", 10),
            bg='#2E2E2E',
            fg='white',
            selectbackground='#4A4A4A',
            selectforeground='white'
        )
        self.blocked_scroll = ttk.Scrollbar(self.blocked_frame, orient=tk.VERTICAL)
        self.blocked_list.config(yscrollcommand=self.blocked_scroll.set)
        self.blocked_scroll.config(command=self.blocked_list.yview)
    
    def _setup_selection_events(self) -> None:
        """Configura los eventos de selección para las listas."""
        def on_select(event, list_widget, state):
            # Deseleccionar en otras listas
            for lst in [self.ready_list, self.running_list, self.blocked_list]:
                if lst != list_widget:
                    lst.selection_clear(0, tk.END)
            
            # Actualizar selección actual
            selection = list_widget.curselection()
            if selection:
                self.selected_state = state
                if state == ProcessState.READY:
                    processes = list(self.scheduler.ready_queue)
                elif state == ProcessState.RUNNING:
                    processes = list(self.scheduler.running_processes.values())
                else:  # BLOCKED
                    processes = list(self.scheduler.blocked_queue)
                
                if selection[0] < len(processes):
                    self.selected_pid = processes[selection[0]].pid
            else:
                self.selected_pid = None
                self.selected_state = None
        
        # Configurar eventos de selección
        self.ready_list.bind('<<ListboxSelect>>', 
                           lambda e: on_select(e, self.ready_list, ProcessState.READY))
        self.running_list.bind('<<ListboxSelect>>', 
                              lambda e: on_select(e, self.running_list, ProcessState.RUNNING))
        self.blocked_list.bind('<<ListboxSelect>>', 
                              lambda e: on_select(e, self.blocked_list, ProcessState.BLOCKED))
    
    def _setup_layout(self) -> None:
        """Configura la disposición de los elementos en el widget."""
        # Ready list
        self.ready_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.ready_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.ready_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Running list
        self.running_frame.pack(fill=tk.BOTH, padx=5, pady=5)
        self.running_list.pack(fill=tk.BOTH, expand=True)
        
        # Blocked list
        self.blocked_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.blocked_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.blocked_scroll.pack(side=tk.RIGHT, fill=tk.Y)
    
    def get_selected_process(self) -> tuple:
        """Obtiene el proceso seleccionado.
        
        Returns:
            tuple: (pid, state) del proceso seleccionado, o (None, None) si no hay selección
        """
        return (self.selected_pid, self.selected_state)
    
    def _format_process_info(self, process: Process) -> str:
        """Formatea la información de un proceso para mostrar en la lista.
        
        Args:
            process: Proceso a formatear
            
        Returns:
            str: Información formateada del proceso
        """
        return f"PID={process.pid:<4} {process.name:<15} {process.process_type.value:<8} Mem={process.memory_required}MB"
    
    def update(self) -> None:
        """Actualiza el contenido de todas las listas de procesos."""
        # Limpiar listas
        self.ready_list.delete(0, tk.END)
        self.running_list.delete(0, tk.END)
        self.blocked_list.delete(0, tk.END)
        
        # Actualizar Ready
        for process in self.scheduler.ready_queue:
            self.ready_list.insert(tk.END, self._format_process_info(process))
        
        # Actualizar Running
        for process in self.scheduler.running_processes.values():
            self.running_list.insert(tk.END, self._format_process_info(process))
        
        # Actualizar Blocked
        for process in self.scheduler.blocked_queue:
            self.blocked_list.insert(tk.END, self._format_process_info(process))
    
    def get_state(self) -> Dict[str, List[str]]:
        """Obtiene el estado actual de las listas de procesos.
        
        Returns:
            Dict[str, List[str]]: Estado actual de cada lista
        """
        return {
            "ready": [self.ready_list.get(i) for i in range(self.ready_list.size())],
            "running": [self.running_list.get(i) for i in range(self.running_list.size())],
            "blocked": [self.blocked_list.get(i) for i in range(self.blocked_list.size())]
        }