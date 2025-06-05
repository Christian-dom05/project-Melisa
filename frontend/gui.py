import tkinter as tk
from tkinter import ttk
from typing import Dict, Any

from backend.scheduler import Scheduler
from backend.memory_manager import MemoryManager
from backend.logger import Logger
from .components.process_listbox import ProcessListbox
from .components.memory_bar import MemoryBar
from .components.logger_view import LoggerView
from .components.controls import Controls

class GUI:
    """Ventana principal de la interfaz gráfica.
    
    Coordina todos los componentes visuales y actualiza la información
    en tiempo real según los cambios en el sistema.
    
    Attributes:
        root (tk.Tk): Ventana principal de Tkinter
        scheduler (Scheduler): Planificador de procesos
        memory_manager (MemoryManager): Gestor de memoria
        logger (Logger): Sistema de registro de eventos
    """
    
    def __init__(self, root: tk.Tk, scheduler: Scheduler,
                 memory_manager: MemoryManager, logger: Logger):
        """Inicializa la interfaz gráfica.
        
        Args:
            root: Ventana principal de Tkinter
            scheduler: Planificador de procesos
            memory_manager: Gestor de memoria
            logger: Sistema de registro de eventos
        """
        self.root = root
        self.scheduler = scheduler
        self.memory_manager = memory_manager
        self.logger = logger
        
        # Configurar tema oscuro moderno
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configuración general
        style.configure('.', background='#2E2E2E', foreground='white')
        
        # Configuración de frames
        style.configure('TFrame', background='#2E2E2E')
        
        # Configuración de LabelFrames
        style.configure('TLabelframe', background='#2E2E2E', foreground='white')
        style.configure('TLabelframe.Label', background='#2E2E2E', foreground='white')
        
        # Configuración de botones
        style.configure('TButton', background='#4A4A4A', foreground='white')
        
        # Configuración de Text y Listbox
        style.configure('TEntry', fieldbackground='white', foreground='black')
        style.configure('TCombobox', fieldbackground='white', foreground='black')
        style.map('TCombobox', fieldbackground=[('readonly', 'white')])
        
        # Configuración de Scrollbar
        style.configure('Vertical.TScrollbar', background='#4A4A4A', troughcolor='#2E2E2E',
                       arrowcolor='white', bordercolor='#2E2E2E', darkcolor='#2E2E2E',
                       lightcolor='#2E2E2E', troughrelief='flat')
        
        # Configurar el grid principal
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        # Crear frame principal con estilo moderno
        self.main_frame = ttk.Frame(self.root, padding="20")
        self.main_frame.grid(row=0, column=0, sticky="nsew")
        self.main_frame.configure(style='Modern.TFrame')
        
        # Configurar el fondo
        self.root.configure(bg='#1E1E1E')
        
        # Inicializar componentes
        self._init_components()
        self._setup_layout()
        
        # Configurar actualizaciones periódicas
        self._setup_updates()
        
        # Agregar botón para salir de pantalla completa
        self.exit_button = ttk.Button(
            self.main_frame,
            text="✕",
            command=self._exit_fullscreen,
            style='Exit.TButton',
            width=3
        )
        self.exit_button.grid(row=0, column=2, sticky="ne", padx=5, pady=5)
    
    def _init_components(self) -> None:
        """Inicializa todos los componentes de la interfaz."""
        # Panel de procesos
        self.process_panel = ttk.LabelFrame(self.main_frame, text="Procesos", padding="5")
        self.process_listbox = ProcessListbox(self.process_panel, self.scheduler)
        
        # Barra de memoria
        self.memory_frame = ttk.LabelFrame(self.main_frame, text="Memoria", padding="5")
        self.memory_bar = MemoryBar(self.memory_frame, self.memory_manager)
        
        # Vista de logs
        self.log_frame = ttk.LabelFrame(self.main_frame, text="Eventos del Sistema", padding="5")
        self.logger_view = LoggerView(self.log_frame, self.logger)
        
        # Controles
        self.controls_frame = ttk.LabelFrame(self.main_frame, text="Controles", padding="5")
        self.controls = Controls(
            self.controls_frame,
            self.scheduler,
            self.memory_manager,
            self.logger
        )
    
    def _setup_layout(self) -> None:
        """Configura la disposición de los componentes en la ventana."""
        # Panel de procesos (izquierda, 30% del ancho)
        self.process_panel.grid(row=1, column=0, rowspan=2, sticky="nsew", padx=10, pady=10)
        self.process_listbox.pack(expand=True, fill="both")
        
        # Barra de memoria (arriba derecha, 70% del ancho)
        self.memory_frame.grid(row=1, column=1, columnspan=2, sticky="nsew", padx=10, pady=10)
        self.memory_bar.pack(expand=True, fill="both")
        
        # Vista de logs (centro derecha)
        self.log_frame.grid(row=2, column=1, columnspan=2, sticky="nsew", padx=10, pady=10)
        self.logger_view.pack(expand=True, fill="both")
        
        # Controles (abajo)
        self.controls_frame.grid(row=3, column=0, columnspan=3, sticky="nsew", padx=10, pady=10)
        self.controls.pack(expand=True, fill="both")
        
        # Configurar pesos del grid para distribución proporcional
        self.main_frame.grid_rowconfigure(1, weight=1)  # Fila superior
        self.main_frame.grid_rowconfigure(2, weight=2)  # Fila central
        self.main_frame.grid_rowconfigure(3, weight=1)  # Fila inferior
        self.main_frame.grid_columnconfigure(0, weight=3)  # Columna izquierda 30%
        self.main_frame.grid_columnconfigure(1, weight=7)  # Columna derecha 70%
    
    def _setup_updates(self) -> None:
        """Configura las actualizaciones periódicas de la interfaz."""
        def update_gui() -> None:
            """Actualiza todos los componentes de la interfaz."""
            self.process_listbox.update()
            self.memory_bar.update()
            self.logger_view.update()
            
            # Programar siguiente actualización
            self.root.after(100, update_gui)
        
        # Iniciar actualizaciones
        self.root.after(100, update_gui)
    
    def show_error(self, message: str) -> None:
        """Muestra un mensaje de error en la interfaz.
        
        Args:
            message: Mensaje de error a mostrar
        """
        tk.messagebox.showerror("Error", message)
        self.logger.log(message, level="ERROR")
    
    def _exit_fullscreen(self) -> None:
        """Sale del modo pantalla completa."""
        self.root.attributes('-fullscreen', False)
        self.root.geometry('1024x768')
        self.root.minsize(1024, 768)
    
    def get_state(self) -> Dict[str, Any]:
        """Obtiene el estado actual de la interfaz.
        
        Returns:
            Dict[str, Any]: Estado actual de todos los componentes
        """
        return {
            "processes": self.process_listbox.get_state(),
            "memory": self.memory_bar.get_state(),
            "logs": self.logger_view.get_state()
        }