#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Punto de entrada principal del simulador de sistema operativo para servidor de videojuegos.

Este módulo inicializa los componentes del backend y frontend, y arranca la simulación.
"""

import tkinter as tk
from tkinter import ttk
from frontend.gui import GUI
from backend.scheduler import Scheduler
from backend.memory_manager import MemoryManager
from backend.logger import Logger

def main():
    """Función principal que inicializa y ejecuta el simulador."""
    # Crear la ventana principal
    root = tk.Tk()
    root.title("Simulador SO - Servidor de Videojuegos")
    
    # Configurar tema oscuro moderno
    style = ttk.Style()
    style.theme_use('clam')
    style.configure('.', background='#2E2E2E', foreground='white')
    style.configure('TFrame', background='#2E2E2E')
    style.configure('TLabelframe', background='#2E2E2E', foreground='white')
    style.configure('TLabelframe.Label', background='#2E2E2E', foreground='white')
    style.configure('TButton', background='#4A4A4A', foreground='white')
    
    # Inicializar componentes del backend
    logger = Logger()
    memory_manager = MemoryManager(total_memory=1024)  # 1024 MB de memoria total
    scheduler = Scheduler(logger=logger)
    
    # Inicializar la interfaz gráfica
    GUI(root, scheduler=scheduler, memory_manager=memory_manager, logger=logger)
    
    # Configurar la ventana en modo pantalla completa
    root.attributes('-fullscreen', True)
    root.minsize(1024, 768)
    
    # Iniciar el bucle principal de la aplicación
    root.mainloop()

if __name__ == "__main__":
    main()