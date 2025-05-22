# 🎮 Proyecto: Sistema Operativo Simulado – “Servidor de Videojuegos”

## 📝 Descripción general
Estoy desarrollando un proyecto académico en Python que simula un sistema operativo. La temática elegida es la de un **servidor de videojuegos** que gestiona múltiples procesos concurrentes (jugadores, partidas y administrador del servidor), recursos compartidos y memoria.

## 🎯 Objetivo del proyecto
Simular el comportamiento básico de un sistema operativo que:
- Administra **procesos** en colas de estado (`ready`, `running`, `blocked`)
- Asigna y libera **memoria dinámica** (First Fit o Best Fit)
- Controla el acceso a **recursos compartidos** (motor de juego, base de datos, red) usando semáforos
- Aplica un sistema básico de **permisos de seguridad**
- Visualiza en tiempo real el estado del sistema operativo mediante una **interfaz gráfica con Tkinter**

## 🧱 Arquitectura del proyecto

### 🔹 Estructura de carpetas
servidor_videojuegos_os/
├── backend/
│ ├── process.py
│ ├── scheduler.py
│ ├── memory_manager.py
│ ├── semaphore.py
│ ├── resource.py
│ └── logger.py
├── frontend/
│ ├── gui.py
│ └── components/
│ ├── process_listbox.py
│ ├── memory_bar.py
│ ├── logger_view.py
│ └── controls.py
├── main.py
├── requirements.txt
└── README.md


## ⚙️ Backend – Funciones principales
- `Process`: representa un proceso (jugador, partida o admin) con atributos como PID, estado, memoria requerida y permisos.
- `Scheduler`: gestiona colas de procesos (ready, running, blocked).
- `MemoryManager`: simula el uso dinámico de memoria.
- `Semaphore`: evita acceso concurrente indebido a los recursos.
- `Resource`: representa recursos compartidos (motor, BD, red).
- `Logger`: registra todos los eventos y cambios de estado.

## 🎨 Frontend – Interfaz gráfica con Tkinter
- `GUI`: ventana principal que contiene todos los componentes.
- `process_listbox`: muestra los procesos en cada estado.
- `memory_bar`: barra gráfica que refleja el uso de memoria.
- `logger_view`: área para mostrar los eventos del sistema.
- `controls`: botones para crear procesos, bloquearlos o liberar memoria.

## ✅ Características esperadas en la simulación
- Creación automática o manual de procesos.
- Transición de estados entre `ready`, `running`, `blocked`.
- Gestión de memoria visible en una barra.
- Acceso restringido según permisos (jugador vs admin).
- Logs visibles en tiempo real.
- Semáforos para evitar conflictos de acceso a recursos.

## 🛠️ Tecnologías utilizadas
- **Lenguaje:** Python 3.10+
- **Librería GUI:** Tkinter
- **Entorno virtual:** `venv`
- **Gestión de dependencias:** `requirements.txt`

## 🧪 Cumplimiento con la rúbrica del proyecto
- ✅ Procesos y planificación
- ✅ Memoria dinámica
- ✅ Concurrencia y exclusión mutua
- ✅ Seguridad por permisos
- ✅ Simulación con logs y GUI
- ✅ Código modular y documentado

## 🗣️ Prompt final para desarrollo asistido
> Estoy desarrollando un sistema operativo simulado con temática de servidor de videojuegos en Python, usando una arquitectura separada en backend y frontend.  
> El backend incluye gestión de procesos, memoria, recursos compartidos y logs.  
> El frontend está hecho en Tkinter y muestra en tiempo real colas de procesos, memoria, recursos y logs.  
> Quiero que el código esté modularizado, documentado y visualmente claro para fines educativos.  
> ¿Podrías ayudarme a generar [X módulo o componente] siguiendo esta estructura?
