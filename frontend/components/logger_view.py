#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Componente de interfaz gráfica para mostrar los eventos del sistema.

Muestra en tiempo real los eventos y logs generados por el sistema operativo,
permitiendo filtrar por nivel de importancia y proceso.
"""

import tkinter as tk
from tkinter import ttk
from typing import List

from backend.logger import Logger, LogEntry, LogLevel

class LoggerView(ttk.Frame):
    """Widget que muestra los eventos del sistema en tiempo real.
    
    Attributes:
        logger (Logger): Sistema de registro de eventos
        text_widget (tk.Text): Widget de texto para mostrar logs
        filter_var (tk.StringVar): Variable para filtrar por nivel
    """
    
    # Colores para los diferentes niveles de log
    LEVEL_COLORS = {
        LogLevel.INFO: "#000000",    # Negro
        LogLevel.WARNING: "#FFA500", # Naranja
        LogLevel.ERROR: "#FF0000",   # Rojo
        LogLevel.DEBUG: "#808080"    # Gris
    }
    
    def __init__(self, parent: ttk.Frame, logger: Logger):
        """Inicializa el widget de visualización de logs.
        
        Args:
            parent: Widget padre en la jerarquía
            logger: Sistema de registro de eventos
        """
        super().__init__(parent)
        self.logger = logger
        
        self._create_widgets()
        self._setup_layout()
        self._setup_observers()
    
    def _create_widgets(self) -> None:
        """Crea los widgets necesarios para la visualización."""
        # Frame superior para controles
        self.controls_frame = ttk.Frame(self)
        
        # Filtro por nivel
        ttk.Label(self.controls_frame, text="Filtrar:").pack(side=tk.LEFT, padx=5)
        self.filter_var = tk.StringVar(value="ALL")
        self.filter_combo = ttk.Combobox(
            self.controls_frame,
            textvariable=self.filter_var,
            values=["ALL"] + [level.value for level in LogLevel],
            state="readonly",
            width=10
        )
        self.filter_combo.pack(side=tk.LEFT, padx=5)
        
        # Botón de limpieza
        self.clear_button = ttk.Button(
            self.controls_frame,
            text="Limpiar",
            command=self._clear_logs
        )
        self.clear_button.pack(side=tk.RIGHT, padx=5)
        
        # Widget de texto con scroll
        self.text_frame = ttk.Frame(self)
        self.text_widget = tk.Text(
            self.text_frame,
            wrap=tk.WORD,
            font=("Consolas", 9),
            height=10,
            bg='white',
            fg='black',
            insertbackground='black'
        )
        self.scrollbar = ttk.Scrollbar(
            self.text_frame,
            orient=tk.VERTICAL,
            command=self.text_widget.yview
        )
        self.text_widget.configure(yscrollcommand=self.scrollbar.set)
        
        # Configurar tags para colores
        for level, color in self.LEVEL_COLORS.items():
            self.text_widget.tag_configure(level.value, foreground=color)
    
    def _setup_layout(self) -> None:
        """Configura la disposición de los widgets."""
        # Frame de controles
        self.controls_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Frame de texto
        self.text_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def _setup_observers(self) -> None:
        """Configura los observadores para actualizaciones."""
        # Observar cambios en el filtro
        self.filter_var.trace("w", lambda *args: self.update())
        
        # Registrar observador en el logger
        self.logger.add_observer(self._on_new_log)
    
    def _on_new_log(self, entry: LogEntry) -> None:
        """Maneja la llegada de una nueva entrada de log.
        
        Args:
            entry: Nueva entrada de log
        """
        # Verificar filtro
        if self.filter_var.get() != "ALL" and entry.level.value != self.filter_var.get():
            return
        
        # Agregar entrada al widget
        self.text_widget.insert(tk.END, str(entry) + "\n", entry.level.value)
        
        # Mantener el scroll en la última línea
        self.text_widget.see(tk.END)
        
        # Limitar número de líneas (mantener últimas 1000)
        self._limit_lines(1000)
    
    def _limit_lines(self, max_lines: int) -> None:
        """Limita el número de líneas en el widget.
        
        Args:
            max_lines: Número máximo de líneas a mantener
        """
        lines = int(self.text_widget.index('end-1c').split('.')[0])
        if lines > max_lines:
            self.text_widget.delete('1.0', f'{lines-max_lines}.0')
    
    def _clear_logs(self) -> None:
        """Limpia todos los logs del widget."""
        self.text_widget.delete('1.0', tk.END)
    
    def update(self) -> None:
        """Actualiza la visualización de los logs según el filtro actual."""
        # Limpiar widget
        self.text_widget.delete('1.0', tk.END)
        
        # Obtener entradas según filtro
        entries = self.logger.get_recent_entries(1000)
        if self.filter_var.get() != "ALL":
            level = LogLevel(self.filter_var.get())
            entries = [e for e in entries if e.level == level]
        
        # Mostrar entradas filtradas
        for entry in entries:
            self.text_widget.insert(tk.END, str(entry) + "\n", entry.level.value)
    
    def get_state(self) -> List[str]:
        """Obtiene el estado actual de la vista de logs.
        
        Returns:
            List[str]: Lista de logs visibles actualmente
        """
        return self.text_widget.get('1.0', tk.END).splitlines()