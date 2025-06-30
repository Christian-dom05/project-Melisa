# Simulador de Sistema Operativo para Servidor de Videojuegos

![Python](https://img.shields.io/badge/python-3.7+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

Un simulador de sistema operativo diseñado para gestionar procesos en un entorno de servidor de videojuegos, implementando mecanismos de planificación, gestión de memoria y sincronización con semáforos.

## 🚀 Características

- **Planificación de Procesos**: Algoritmo Round Robin con quantum configurable
- **Gestión de Memoria**: Asignación y liberación de memoria para procesos
- **Tipos de Procesos**: Diferentes tipos de procesos de videojuego (jugador, enemigo, física, IA, etc.)
- **Interfaz Gráfica**: Visualización en tiempo real del estado del sistema
- **Sistema de Logs**: Registro detallado de eventos del sistema
- **Semaforos**: Sincronización de recursos compartidos

## 🛠️ Requisitos

- Python 3.7 o superior
- Bibliotecas de Python:
  - tkinter
  - typing
  - dataclasses
  - enum

## 📦 Instalación

1. Clona el repositorio:
   ```bash
   git clone https://github.com/tu-usuario/videogame-server-semaphore.git
   cd videogame-server-semaphore
   ```

2. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```

## 🚦 Uso

1. Inicia la aplicación:
   ```bash
   python main.py
   ```

2. Interfaz de Usuario:
   - **Panel de Procesos**: Muestra las colas de procesos (Ready, Running, Blocked)
   - **Controles**: Permite crear, bloquear, desbloquear y terminar procesos
   - **Memoria**: Visualización del uso de memoria
   - **Logs**: Registro de eventos del sistema

3. Crear un nuevo proceso:
   - Selecciona el tipo de proceso
   - Especifica la memoria requerida (en MB)
   - Establece la prioridad (1-10)
   - Haz clic en "Crear Proceso"

## 🏗️ Estructura del Proyecto

```
.
├── backend/
│   ├── logger.py         # Sistema de registro de eventos
│   ├── memory_manager.py  # Gestión de memoria
│   ├── process.py        # Definición de la clase Proceso
│   ├── resource.py       # Recursos del sistema
│   ├── scheduler.py      # Planificador de procesos
│   └── semaphore.py      # Implementación de semáforos
├── frontend/
│   ├── components/      # Componentes de la interfaz
│   │   ├── controls.py    # Controles de usuario
│   │   ├── logger_view.py # Vista de logs
│   │   ├── memory_bar.py  # Barra de memoria
│   │   └── process_listbox.py # Lista de procesos
│   └── gui.py            # Interfaz gráfica principal
└── main.py               # Punto de entrada de la aplicación
```

## 🎮 Tipos de Procesos

- **Jugador (PLAYER)**: Procesos que manejan la interacción del jugador
- **Enemigo (ENEMY)**: Procesos que controlan el comportamiento de los enemigos
- **Física (PHYSICS)**: Procesos que manejan las simulaciones físicas
- **IA (AI)**: Procesos de inteligencia artificial
- **Red (NETWORK)**: Procesos de manejo de red
- **Audio (AUDIO)**: Procesos de reproducción de sonido
- **Sistema (SYSTEM)**: Procesos del sistema

## 📝 Licencia

Este proyecto está bajo la Licencia MIT. Consulta el archivo [LICENSE](LICENSE) para más información.

## ✨ Contribuciones

Las contribuciones son bienvenidas. Por favor, abre un issue primero para discutir los cambios que te gustaría realizar.

## 📧 Contacto

Danny Marcelo Dávila Barrancos - [@mdavila2001](https://github.com/mdavila-2001)
Alejandra Melissa Rocha Villegas - [@Alemel31](https://github.com/Alemel31)

---