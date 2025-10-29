# Organizador de Diseños - Gestor de Clientes

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Tkinter](https://img.shields.io/badge/Tkinter-GUI-green)
![License](https://img.shields.io/badge/License-MIT-yellow)
![Status](https://img.shields.io/badge/Estado-En%20desarrollo-orange)

Un **gestor de clientes y proyectos** simple pero potente, desarrollado en **Python con Tkinter**. Ideal para freelancers, diseñadores o pequeñas empresas que necesitan organizar clientes, tareas y diseños en una sola interfaz.

---

## Funcionalidades

- **Gestión de Clientes**  
  - Agregar, editar y eliminar clientes  
  - Datos persistentes en `clientes.json`  
  - Búsqueda visual con `Treeview`

- **Interfaz Moderna**  
  - Diseño limpio con `ttk`  
  - Ventanas modales y validaciones  
  - Scroll y responsividad básica

- **Persistencia de Datos**  
  - Guarda automáticamente en archivo JSON  
  - Carga al iniciar  
  - Datos de ejemplo incluidos

- **Extensible**  
  - Fácil de agregar módulos: Proyectos, Tareas, Facturas, etc.

---

## Capturas de Pantalla

| Pantalla Principal | Gestor de Clientes |
|---------------------|---------------------|
| ![Inicio](screenshots/inicio.png) | ![Clientes](screenshots/clientes.png) |

> *Agrega capturas reales en la carpeta `/screenshots`*

---

## Requisitos

- Python 3.8 o superior
- Tkinter (incluido con Python)
- No requiere dependencias externas

---

## Instalación

```bash
# 1. Clona el repositorio
git clone https://github.com/tu-usuario/organi-disenos.git
cd organi-disenos

# 2. (Opcional) Crea un entorno virtual
python -m venv venv
source venv/Scripts/activate    # Windows
# source venv/bin/activate      # Linux/Mac

# 3. Ejecuta la aplicación
python organi.py
