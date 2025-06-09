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
        
        # Crear las listas para cada estado
        self._create_lists()
        self._setup_layout()
    
    def _create_lists(self) -> None:
        """Crea las listas para cada estado de proceso."""
        # Frame para Ready
        self.ready_frame = ttk.LabelFrame(self, text="Cola Ready")
        self.ready_list = tk.Listbox(
            self.ready_frame,
            height=10,
            selectmode=tk.SINGLE,
            font=("Consolas", 10),
            bg='white',
            fg='black',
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
            bg='white',
            fg='black',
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
            bg='white',
            fg='black',
            selectbackground='#4A4A4A',
            selectforeground='white'
        )
        self.blocked_scroll = ttk.Scrollbar(self.blocked_frame, orient=tk.VERTICAL)
        self.blocked_list.config(yscrollcommand=self.blocked_scroll.set)
        self.blocked_scroll.config(command=self.blocked_list.yview)
    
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
    
    def _format_process_info(self, process: Process) -> str:
        """Formatea la información de un proceso para mostrar en la lista.
        
        Args:
            process: Proceso a formatear
            
        Returns:
            str: Información formateada del proceso
        """
        return f"PID={process.pid:<4} {process.name:<15} {process.process_type.value:<8} Mem={process.memory_required}MB"
    
    def get_selected_process(self):
        """Obtiene el proceso seleccionado en cualquiera de las listas.
        
        Returns:
            tuple: (pid, queue_name) o None si no hay selección
        """
        # Verificar selección en cada lista
        selected = self.ready_list.curselection()
        if selected:
            # Obtener el texto del ítem seleccionado
            item_text = self.ready_list.get(selected[0])
            # Extraer el PID (asumiendo que es el primer número en el texto)
            try:
                pid = int(item_text.split()[0])
                return pid, 'ready'
            except (IndexError, ValueError):
                return None
                
        selected = self.running_list.curselection()
        if selected:
            item_text = self.running_list.get(selected[0])
            try:
                pid = int(item_text.split()[0])
                return pid, 'running'
            except (IndexError, ValueError):
                return None
                
        selected = self.blocked_list.curselection()
        if selected:
            item_text = self.blocked_list.get(selected[0])
            try:
                pid = int(item_text.split()[0])
                return pid, 'blocked'
            except (IndexError, ValueError):
                return None
                
        return None
    
    def update(self) -> None:
        """Actualiza las listas de procesos con el estado actual del planificador."""
        # Guardar selección actual
        selected_pid, _ = self.get_selected_process() or (None, None)
        
        # Limpiar listas
        self.ready_list.delete(0, tk.END)
        self.running_list.delete(0, tk.END)
        self.blocked_list.delete(0, tk.END)
        
        # Agregar procesos listos
        for process in self.scheduler.ready_queue:
            self.ready_list.insert(tk.END, self._format_process_info(process))
        
        # Agregar procesos en ejecución
        for process in self.scheduler.running_processes.values():
            self.running_list.insert(tk.END, self._format_process_info(process))
        
        # Agregar procesos bloqueados
        for process in self.scheduler.blocked_queue:
            self.blocked_list.insert(tk.END, self._format_process_info(process))
    
    def get_selected_process(self, state: ProcessState) -> Process:
        """Obtiene el proceso seleccionado en una lista específica.
        
        Args:
            state: Estado del proceso a buscar
            
        Returns:
            Process: Proceso seleccionado o None si no hay selección
        """
        if state == ProcessState.READY:
            selection = self.ready_list.curselection()
            if selection:
                index = selection[0]
                return list(self.scheduler.ready_queue)[index]
        elif state == ProcessState.RUNNING:
            selection = self.running_list.curselection()
            if selection:
                index = selection[0]
                return list(self.scheduler.running_processes.values())[index]
        elif state == ProcessState.BLOCKED:
            selection = self.blocked_list.curselection()
            if selection:
                index = selection[0]
                return list(self.scheduler.blocked_queue)[index]
        return None
    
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