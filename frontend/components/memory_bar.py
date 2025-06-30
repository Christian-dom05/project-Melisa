#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Componente de interfaz gráfica para visualizar el uso de memoria.

Muestra una barra gráfica que representa el estado actual de la memoria,
identificando bloques libres y ocupados.
"""

import tkinter as tk
from tkinter import ttk
from typing import List, Tuple, Dict

from backend.memory_manager import MemoryManager

class MemoryBar(ttk.Frame):
    """Widget que muestra gráficamente el uso de memoria del sistema.
    
    Attributes:
        memory_manager (MemoryManager): Gestor de memoria
        canvas (tk.Canvas): Lienzo para dibujar la barra de memoria
        info_label (ttk.Label): Etiqueta con información de memoria
    """
    
    # Colores modernos para los diferentes estados de memoria
    COLORS = {
        "free": "#4CAF50",      # Verde moderno para memoria libre
        "used": "#F44336",      # Rojo moderno para memoria usada
        "fragmented": "#FFC107"  # Amarillo moderno para fragmentación
    }
    
    def __init__(self, parent: ttk.Frame, memory_manager: MemoryManager):
        """Inicializa el widget de visualización de memoria.
        
        Args:
            parent: Widget padre en la jerarquía
            memory_manager: Gestor de memoria del sistema
        """
        super().__init__(parent)
        self.memory_manager = memory_manager
        
        self._create_widgets()
        self._setup_layout()
    
    def _create_widgets(self) -> None:
        """Crea los widgets necesarios para la visualización."""
        # Canvas para la barra de memoria con estilo moderno
        self.canvas = tk.Canvas(
            self,
            height=80,
            bg="#2E2E2E",
            highlightthickness=1,
            highlightbackground="#4A4A4A"
        )
        
        # Etiqueta de información
        self.info_label = ttk.Label(
            self,
            text="Memoria: 0% usado",
            anchor="center",
            style="Memory.TLabel"
        )
        
        # Leyenda
        self.legend_frame = ttk.Frame(self)
        self._create_legend()
    
    def _create_legend(self) -> None:
        """Crea la leyenda de colores."""
        legends = [
            ("Libre", self.COLORS["free"]),
            ("En uso", self.COLORS["used"]),
            ("Fragmentada", self.COLORS["fragmented"])
        ]
        
        for i, (text, color) in enumerate(legends):
            # Cuadrado de color
            color_canvas = tk.Canvas(
                self.legend_frame,
                width=15,
                height=15,
                bg=color,
                highlightthickness=1,
                highlightbackground="gray"
            )
            color_canvas.grid(row=0, column=i*2, padx=5)
            
            # Texto
            ttk.Label(self.legend_frame, text=text).grid(
                row=0, column=i*2+1, padx=(0, 10)
            )
    
    def _setup_layout(self) -> None:
        """Configura la disposición de los widgets."""
        # Barra de memoria
        self.canvas.pack(fill=tk.X, padx=5, pady=5)
        
        # Información de uso
        self.info_label.pack(fill=tk.X, padx=5)
        
        # Leyenda
        self.legend_frame.pack(fill=tk.X, padx=5, pady=5)
    
    def _draw_memory_blocks(self, blocks: List[Tuple[int, int, bool, int, bool]]) -> None:
        """Dibuja los bloques de memoria en el canvas.
        
        Args:
            blocks: Lista de tuplas (inicio, tamaño, libre, pid, es_fragmentado)
        """
        self.canvas.delete("all")
        canvas_width = self.canvas.winfo_width()
        
        # Si el canvas no tiene ancho aún, esperar
        if canvas_width <= 1:
            return
        
        total_memory = self.memory_manager.total_memory
        x_pos = 0
        
        for i, (start, size, is_free, pid, is_fragmented) in enumerate(blocks):
            # Calcular ancho proporcional del bloque
            width = (size / total_memory) * canvas_width
            
            # Determinar color según estado
            if is_fragmented:
                color = self.COLORS["fragmented"]
            elif is_free:
                color = self.COLORS["free"]
            else:
                color = self.COLORS["used"]
            
            # Dibujar bloque
            self.canvas.create_rectangle(
                x_pos, 0,
                x_pos + width, self.canvas.winfo_height(),
                fill=color,
                outline="gray"
            )
            
            # Agregar texto si el bloque es suficientemente grande
            if width > 50:
                text = f"{size}MB"
                if not is_free:
                    text += f"\nPID={pid if pid is not None else 'SYS'}"
                
                self.canvas.create_text(
                    x_pos + width/2,
                    self.canvas.winfo_height()/2,
                    text=text,
                    font=("Consolas", 8),
                    fill="white" if not is_free else "black"
                )
            
            x_pos += width
    
    def update(self) -> None:
        """Actualiza la visualización de la memoria."""
        # Obtener estado actual de la memoria
        stats = self.memory_manager.get_memory_stats()
        memory_map = self.memory_manager.get_memory_map()
        
        # Actualizar barra de memoria
        self._draw_memory_blocks(memory_map)
        
        # Actualizar información
        used_percent = (stats["used_memory"] / stats["total_memory"]) * 100
        info_text = f"Memoria: {used_percent:.1f}% usado ({stats['used_memory']}MB de {stats['total_memory']}MB)"
        if stats["fragmentation"]:
            info_text += " - Fragmentada"
        
        self.info_label.config(text=info_text)
    
    def get_state(self) -> Dict[str, float]:
        """Obtiene el estado actual de la memoria.
        
        Returns:
            Dict[str, float]: Estadísticas de uso de memoria
        """
        stats = self.memory_manager.get_memory_stats()
        return {
            "total": stats["total_memory"],
            "used": stats["used_memory"],
            "free": stats["free_memory"],
            "fragmentation": stats["fragmentation"]
        }