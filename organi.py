import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime, timedelta
import json
import os


class Proyecto:
    """Clase que representa un proyecto con ciclo de vida Diseño → Enviado a Impresión → Finalizado"""
    
    def __init__(self, id_proyecto, cliente, nombre_proyecto, tela, ancho, 
                 precio_por_metro=0, laser=False, notas="", es_reposicion=False, maquina_impresion=""):
        self.id = id_proyecto
        self.cliente = cliente
        self.proyecto = nombre_proyecto
        self.tela = tela
        self.ancho = ancho
        self.precio_por_metro = float(precio_por_metro) if precio_por_metro else 0.0
        self.laser = laser
        self.notas = notas
        self.es_reposicion = es_reposicion
        self.maquina_impresion = maquina_impresion
        
        self._estado = "Diseño"
        self.fecha_inicio_diseno = datetime.now()
        self.fecha_fin_diseno = None
        self.fecha_fin_produccion = None
        self.metraje_total = None
    
    @property
    def estado(self):
        return self._estado
    
    @estado.setter
    def estado(self, nuevo_estado):
        estados_validos = ["Diseño", "Enviado a Impresión", "Finalizado"]
        if nuevo_estado not in estados_validos:
            raise ValueError(f"Estado inválido. Solo se permite: {', '.join(estados_validos)}")
        self._estado = nuevo_estado
    
    def enviar_a_impresion(self):
        if self._estado != "Diseño":
            raise ValueError(f"Error: Solo se puede enviar a impresión desde estado 'Diseño'. Estado actual: {self._estado}")
        
        self.fecha_fin_diseno = datetime.now()
        self._estado = "Enviado a Impresión"
    
    def finalizar_produccion(self, metraje):
        if self._estado != "Enviado a Impresión":
            raise ValueError(f"Error: Solo se puede finalizar desde estado 'Enviado a Impresión'. Estado actual: {self._estado}")
        
        try:
            self.metraje_total = float(metraje)
        except (ValueError, TypeError):
            raise ValueError("El metraje debe ser un número válido")
        
        self.fecha_fin_produccion = datetime.now()
        self._estado = "Finalizado"
    
    def calcular_monto_total(self):
        if self.metraje_total and self.precio_por_metro:
            return self.metraje_total * self.precio_por_metro
        return 0.0
    
    def calcular_tiempo_diseno(self):
          
            if not self.fecha_inicio_diseno or not self.fecha_fin_diseno:
                return None

            inicio = self.fecha_inicio_diseno
            fin = self.fecha_fin_diseno
            if inicio >= fin:
                return 0.0

            total_minutos = 0
            current = inicio.replace(second=0, microsecond=0)

            while current < fin:
                dia_semana = current.weekday()  # 0=Lun, 5=Sab, 6=Dom

                if dia_semana == 6:  # Domingo: saltar al lunes
                    current = current.replace(hour=0, minute=0) + timedelta(days=1)
                    continue

                # Definir horario del día
                hora_inicio = 9
                hora_fin = 16 if dia_semana == 5 else 19  # Sábado: 16, resto: 19

                inicio_dia = current.replace(hour=hora_inicio, minute=0, second=0, microsecond=0)
                fin_dia = current.replace(hour=hora_fin, minute=0, second=0, microsecond=0)

                # Ajustar al rango real del día
                dia_start = max(current, inicio_dia)
                dia_end = min(fin, fin_dia)

                if dia_start < dia_end:
                    minutos = (dia_end - dia_start).total_seconds() // 60
                    total_minutos += int(minutos)

                # Avanzar al siguiente día
                current = current.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)

            horas = total_minutos / 60.0
            return round(horas, 2)  # Ej: 7.25 horas
    
    def mostrar_detalles(self, parent_window=None):
        ventana = tk.Toplevel(parent_window) if parent_window else tk.Tk()
        ventana.title(f"Detalles del Proyecto - {self.proyecto}")
        ventana.geometry("700x900")
        ventana.resizable(False, False)
        ventana.configure(bg='#1e1e1e')
        
        if parent_window:
            ventana.grab_set()
            ventana.transient(parent_window)
            ventana.update_idletasks()
            x = parent_window.winfo_x() + (parent_window.winfo_width() - 700) // 2
            y = parent_window.winfo_y() + (parent_window.winfo_height() - 900) // 2
            ventana.geometry(f"+{x}+{y}")
        
        main_frame = ttk.Frame(ventana, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        canvas = tk.Canvas(main_frame, highlightthickness=0, bg='#2d2d2d')
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        titulo_frame = ttk.Frame(scrollable_frame)
        titulo_frame.pack(fill=tk.X, pady=(0, 20))
        
        titulo = ttk.Label(titulo_frame, text="DETALLES DEL PROYECTO", 
                          font=("Arial", 18, "bold"))
        titulo.pack()
        
        subtitulo = ttk.Label(titulo_frame, text=f"ID: {self.id}", font=("Arial", 10))
        subtitulo.pack()
        
        def crear_seccion(parent, titulo, datos):
            frame_seccion = ttk.LabelFrame(parent, text=f"  {titulo}  ", padding="15")
            frame_seccion.pack(fill=tk.X, pady=8)
            
            for etiqueta, valor in datos:
                row_frame = ttk.Frame(frame_seccion)
                row_frame.pack(fill=tk.X, pady=4)
                
                ttk.Label(row_frame, text=f"{etiqueta}:", 
                         font=("Arial", 10, "bold"), width=28, anchor="w").pack(side=tk.LEFT)
                ttk.Label(row_frame, text=str(valor), font=("Arial", 10)).pack(side=tk.LEFT, padx=10)
        
        datos_generales = [
            ("Cliente", self.cliente),
            ("Nombre del Proyecto", self.proyecto),
            ("Estado Actual", self.estado),
            ("Es Reposición", "Sí" if self.es_reposicion else "No"),
            ("Fecha de Creación", self.fecha_inicio_diseno.strftime("%d/%m/%Y"))
        ]
        crear_seccion(scrollable_frame, "INFORMACION GENERAL", datos_generales)
        
        datos_tela = [
            ("Tipo de Tela", self.tela),
            ("Ancho de Tela", f"{self.ancho} metros"),
            ("Metraje Total", f"{self.metraje_total} metros" if self.metraje_total else "No registrado")
        ]
        crear_seccion(scrollable_frame, "ESPECIFICACIONES DE TELA", datos_tela)
        
        monto_calculado = self.calcular_monto_total()
        datos_comerciales = [
            ("Precio por Metro", f"S/ {self.precio_por_metro:.2f}/m"),
            ("Monto Calculado (m × S/m)", f"S/ {monto_calculado:.2f}"),
            ("Corte Laser", "Si" if self.laser else "No")
        ]
        crear_seccion(scrollable_frame, "INFORMACION COMERCIAL", datos_comerciales)
        
        datos_produccion = [
            ("Máquina de Impresión", self.maquina_impresion if self.maquina_impresion else "No especificada")
        ]
        crear_seccion(scrollable_frame, "DATOS DE PRODUCCION", datos_produccion)
        
        tiempo_diseno = self.calcular_tiempo_diseno()
        tiempo_diseno_str = f"{tiempo_diseno:.2f} horas" if tiempo_diseno else "En curso"
        
        datos_timestamps = [
            ("Inicio de Diseño", self.fecha_inicio_diseno.strftime("%d/%m/%Y %H:%M:%S")),
            ("Fin de Diseño", self.fecha_fin_diseno.strftime("%d/%m/%Y %H:%M:%S") if self.fecha_fin_diseno else "Pendiente"),
            ("Tiempo de Diseño", tiempo_diseno_str),
            ("Fin de Producción", self.fecha_fin_produccion.strftime("%d/%m/%Y %H:%M:%S") if self.fecha_fin_produccion else "Pendiente")
        ]
        crear_seccion(scrollable_frame, "REGISTRO DE FECHAS", datos_timestamps)
        
        if self.notas and self.notas.strip():
            frame_notas = ttk.LabelFrame(scrollable_frame, text="  NOTAS ADICIONALES  ", padding="15")
            frame_notas.pack(fill=tk.BOTH, pady=8, expand=True)
            
            texto_notas = tk.Text(frame_notas, height=6, wrap=tk.WORD, 
                                 font=("Arial", 10), bg='#2d2d2d', fg='#e0e0e0',
                                 relief=tk.FLAT, padx=10, pady=10, insertbackground='white')
            texto_notas.insert("1.0", self.notas)
            texto_notas.config(state="disabled")
            texto_notas.pack(fill=tk.BOTH, expand=True)
        
        btn_frame = ttk.Frame(scrollable_frame)
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="Cerrar", command=ventana.destroy, width=20).pack()
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def to_dict(self):
        return {
            'id': self.id,
            'cliente': self.cliente,
            'proyecto': self.proyecto,
            'tela': self.tela,
            'ancho': self.ancho,
            'laser': self.laser,
            'precio_por_metro': self.precio_por_metro,
            'estado': self._estado,
            'notas': self.notas,
            'es_reposicion': self.es_reposicion,
            'maquina_impresion': self.maquina_impresion,
            'fecha_inicio_diseno': self.fecha_inicio_diseno.isoformat(),
            'fecha_fin_diseno': self.fecha_fin_diseno.isoformat() if self.fecha_fin_diseno else None,
            'fecha_fin_produccion': self.fecha_fin_produccion.isoformat() if self.fecha_fin_produccion else None,
            'metraje_total': self.metraje_total
        }
    
    @classmethod
    def from_dict(cls, data):
        p = cls(
            id_proyecto=data.get('id'),
            cliente=data.get('cliente'),
            nombre_proyecto=data.get('proyecto'),
            tela=data.get('tela'),
            ancho=data.get('ancho'),
            precio_por_metro=data.get('precio_por_metro', 0),
            laser=data.get('laser', False),
            notas=data.get('notas', ''),
            es_reposicion=data.get('es_reposicion', False),
            maquina_impresion=data.get('maquina_impresion', '')
        )
        
        p.fecha_inicio_diseno = datetime.fromisoformat(data.get('fecha_inicio_diseno', datetime.now().isoformat()))
        if data.get('fecha_fin_diseno'):
            p.fecha_fin_diseno = datetime.fromisoformat(data['fecha_fin_diseno'])
        if data.get('fecha_fin_produccion'):
            p.fecha_fin_produccion = datetime.fromisoformat(data['fecha_fin_produccion'])
        
        p.metraje_total = data.get('metraje_total')
        p._estado = data.get('estado', 'Diseño')
        
        return p


class GestorDisenos:
    """Gestor de Diseños con interfaz responsiva y mejorada"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Gestor de Diseños - Sistema de Produccion v5.0")
        self.root.geometry("1550x850")
        self.root.minsize(1400, 700)
        self.root.configure(bg='#1e1e1e')
        
        self.proyectos = []
        self.clientes = {}
        self.archivo_datos = "datos_disenos.json"
        self.cargar_datos()
        
        self.estados = ["Diseño", "Enviado a Impresión", "Finalizado"]
        self.estado_mensaje = ""
        self.maquinas_disponibles = ["Mimaki JV33", "Epson S40600", "Roland XR-640", "HP Latex 335", "Otra"]
        
        self.configurar_tema_oscuro()
        self.crear_interfaz()
        self.actualizar_tabla()
    
    def configurar_tema_oscuro(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        bg_color = '#1e1e1e'
        fg_color = '#e0e0e0'
        select_bg = '#404040'
        select_fg = '#ffffff'
        button_bg = '#2d2d2d'
        entry_bg = '#2d2d2d'
        
        style.configure('TFrame', background=bg_color)
        style.configure('TLabelframe', background=bg_color, foreground=fg_color)
        style.configure('TLabelframe.Label', background=bg_color, foreground=fg_color)
        style.configure('TLabel', background=bg_color, foreground=fg_color)
        style.configure('TButton', background=button_bg, foreground=fg_color, 
                       borderwidth=1, focuscolor='none', padding=6)
        style.map('TButton', background=[('active', '#404040')])
        style.configure('TEntry', fieldbackground=entry_bg, foreground=fg_color, 
                       bordercolor='#404040', lightcolor='#404040', darkcolor='#404040',
                       insertcolor='white')
        style.configure('TCombobox', fieldbackground=entry_bg, background=button_bg,
                       foreground=fg_color, bordercolor='#404040', 
                       arrowcolor=fg_color, selectbackground=select_bg,
                       insertcolor='white')
        style.map('TCombobox', fieldbackground=[('readonly', entry_bg)],
                 selectbackground=[('readonly', select_bg)])
        style.configure('Treeview', background=entry_bg, foreground=fg_color, 
                       fieldbackground=entry_bg, borderwidth=0, rowheight=25)
        style.configure('Treeview.Heading', background=button_bg, foreground=fg_color,
                       borderwidth=1, relief='flat')
        style.map('Treeview', background=[('selected', select_bg)],
                 foreground=[('selected', select_fg)])
        style.configure('TCheckbutton', background=bg_color, foreground=fg_color)
        style.configure('Vertical.TScrollbar', background=button_bg, 
                       troughcolor=bg_color, bordercolor=bg_color, arrowcolor=fg_color)
        style.configure('Status.TLabel', background='#2d2d2d', foreground='#4a9eff', 
                       font=("Arial", 9))
    
    def crear_interfaz(self):
        """Crea la interfaz responsiva con grid"""
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)
        
        # Header
        header_frame = ttk.Frame(self.root)
        header_frame.grid(row=0, column=0, sticky="ew", padx=15, pady=15)
        header_frame.columnconfigure(0, weight=1)
        
        titulo = ttk.Label(header_frame, text="GESTOR DE DISEÑOS - v5.0", 
                          font=("Arial", 20, "bold"), foreground="#4a9eff")
        titulo.grid(row=0, column=0, sticky="w")
        
        subtitulo = ttk.Label(header_frame, text="Sistema de Gestión: Diseño → Impresión → Finalizado", 
                             font=("Arial", 9), foreground="#a0a0a0")
        subtitulo.grid(row=1, column=0, sticky="w")
        
        # Content frame responsivo
        content_frame = ttk.Frame(self.root)
        content_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=(0, 15))
        content_frame.columnconfigure(0, weight=1)
        content_frame.rowconfigure(3, weight=1)
        
        # Búsqueda y filtros
        search_frame = ttk.LabelFrame(content_frame, text="  Búsqueda y Filtros  ", padding="10")
        search_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        search_frame.columnconfigure(1, weight=1)
        
        # Primera fila de filtros
        filter_row1 = ttk.Frame(search_frame)
        filter_row1.pack(fill=tk.X, pady=2)
        
        ttk.Label(filter_row1, text="Buscar:").pack(side=tk.LEFT, padx=5)
        self.busqueda_var = tk.StringVar()
        self.busqueda_var.trace('w', lambda *args: self.actualizar_tabla())
        busqueda_entry = ttk.Entry(filter_row1, textvariable=self.busqueda_var)
        busqueda_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        ttk.Label(filter_row1, text="Estado:").pack(side=tk.LEFT, padx=5)
        self.filtro_estado = ttk.Combobox(filter_row1, width=18, state="readonly")
        self.filtro_estado['values'] = ["Todos"] + self.estados
        self.filtro_estado.current(0)
        self.filtro_estado.pack(side=tk.LEFT, padx=5)
        self.filtro_estado.bind('<<ComboboxSelected>>', lambda e: self.actualizar_tabla())
        
        # Segunda fila de filtros - Fechas
        filter_row2 = ttk.Frame(search_frame)
        filter_row2.pack(fill=tk.X, pady=5)
        
        ttk.Label(filter_row2, text="Fecha Desde:", font=("Arial", 9, "bold")).pack(side=tk.LEFT, padx=5)
        self.fecha_desde_var = tk.StringVar(value="")
        fecha_desde_entry = ttk.Entry(filter_row2, textvariable=self.fecha_desde_var, width=12)
        fecha_desde_entry.pack(side=tk.LEFT, padx=5)
        ttk.Label(filter_row2, text="(DD/MM/AAAA)", font=("Arial", 8), foreground="#888").pack(side=tk.LEFT)
        
        ttk.Label(filter_row2, text="Fecha Hasta:", font=("Arial", 9, "bold")).pack(side=tk.LEFT, padx=(15, 5))
        self.fecha_hasta_var = tk.StringVar(value="")
        fecha_hasta_entry = ttk.Entry(filter_row2, textvariable=self.fecha_hasta_var, width=12)
        fecha_hasta_entry.pack(side=tk.LEFT, padx=5)
        ttk.Label(filter_row2, text="(DD/MM/AAAA)", font=("Arial", 8), foreground="#888").pack(side=tk.LEFT)
        
        ttk.Button(filter_row2, text="Aplicar Filtro", command=self.actualizar_tabla, width=15).pack(side=tk.LEFT, padx=10)
        ttk.Button(filter_row2, text="Limpiar", command=self.limpiar_filtros_fecha, width=10).pack(side=tk.LEFT, padx=5)
        
        # Panel de acciones
        acciones_frame = ttk.LabelFrame(content_frame, text="  Acciones de Proyecto  ", padding="10")
        acciones_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        acciones_frame.columnconfigure(0, weight=1)
        
        btn_frame_1 = ttk.Frame(acciones_frame)
        btn_frame_1.pack(fill=tk.X)
        
        ttk.Button(btn_frame_1, text="➕ Nuevo", command=self.nuevo_proyecto).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame_1, text="📄 Detalles", command=self.ver_detalles_gui).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame_1, text="✏️ Editar Proyecto", command=self.editar_proyecto_completo_gui).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame_1, text="💰 Precios", command=self.ver_precios).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame_1, text="📊 Reporte", command=self.abrir_ventana_reporte_fechas).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame_1, text="🗑️ Eliminar", command=self.eliminar_proyecto).pack(side=tk.LEFT, padx=2)
        
        btn_frame_2 = ttk.Frame(acciones_frame)
        btn_frame_2.pack(fill=tk.X, pady=(5, 0))
        
        ttk.Label(btn_frame_2, text="Flujo de Producción:", font=("Arial", 9, "bold")).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame_2, text="✉️ Enviar a Impresión", 
                  command=self.enviar_a_impresion_gui).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame_2, text="✅ Finalizar", 
                  command=self.finalizar_produccion_gui).pack(side=tk.LEFT, padx=2)
        
        # Estadísticas
        stats_frame = ttk.LabelFrame(content_frame, text="  Estadísticas  ", padding="10")
        stats_frame.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        stats_frame.columnconfigure(0, weight=1)
        
        stats_inner = ttk.Frame(stats_frame)
        stats_inner.pack(fill=tk.X)
        
        self.label_total = ttk.Label(stats_inner, text="Total: 0", font=("Arial", 10, "bold"), foreground="#4a9eff")
        self.label_total.pack(side=tk.LEFT, padx=15)
        
        self.label_diseno = ttk.Label(stats_inner, text="En Diseño: 0", font=("Arial", 10, "bold"), foreground="#ff9800")
        self.label_diseno.pack(side=tk.LEFT, padx=15)
        
        self.label_impresion = ttk.Label(stats_inner, text="En Impresión: 0", font=("Arial", 10, "bold"), foreground="#2196f3")
        self.label_impresion.pack(side=tk.LEFT, padx=15)
        
        self.label_finalizados = ttk.Label(stats_inner, text="Finalizados: 0", font=("Arial", 10, "bold"), foreground="#4caf50")
        self.label_finalizados.pack(side=tk.LEFT, padx=15)
        
        # Tabla con scrollbars
        tabla_frame = ttk.LabelFrame(content_frame, text="  Lista de Proyectos  ", padding="8")
        tabla_frame.grid(row=3, column=0, sticky="nsew")
        tabla_frame.columnconfigure(0, weight=1)
        tabla_frame.rowconfigure(0, weight=1)
        
        scroll_y = ttk.Scrollbar(tabla_frame, orient=tk.VERTICAL)
        scroll_y.grid(row=0, column=1, sticky="ns")
        
        scroll_x = ttk.Scrollbar(tabla_frame, orient=tk.HORIZONTAL)
        scroll_x.grid(row=1, column=0, sticky="ew")
        
        columnas = ("ID", "Fecha", "Cliente", "Proyecto", "Tela", "Ancho", "Metros", 
                   "Laser", "S//m", "Monto", "Estado", "Reposición", "Máquina")
        self.tabla = ttk.Treeview(tabla_frame, columns=columnas, show="headings",
                                 yscrollcommand=scroll_y.set, 
                                 xscrollcommand=scroll_x.set)
        
        self.tabla.bind("<Double-1>", lambda e: self.ver_detalles_gui())
        
        scroll_y.config(command=self.tabla.yview)
        scroll_x.config(command=self.tabla.xview)
        
        anchos = {
            "ID": 50, "Fecha": 90, "Cliente": 110, "Proyecto": 120, "Tela": 95, 
            "Ancho": 65, "Metros": 70, "Laser": 50, "S//m": 75,
            "Monto": 95, "Estado": 125, "Reposición": 85, "Máquina": 110
        }
        
        for col in columnas:
            self.tabla.heading(col, text=col)
            self.tabla.column(col, width=anchos.get(col, 100), anchor=tk.CENTER)
        
        self.tabla.grid(row=0, column=0, sticky="nsew")
        
        # Barra de estado
        status_frame = ttk.Frame(self.root)
        status_frame.grid(row=2, column=0, sticky="ew")
        
        self.status_label = ttk.Label(status_frame, text="Listo", style='Status.TLabel')
        self.status_label.pack(side=tk.LEFT, padx=15, pady=8)
    
    def limpiar_filtros_fecha(self):
        """Limpia los filtros de fecha"""
        self.fecha_desde_var.set("")
        self.fecha_hasta_var.set("")
        self.actualizar_tabla()
    
    def mostrar_mensaje_estado(self, mensaje, duracion=3000):
        """Muestra un mensaje en la barra de estado"""
        self.status_label.config(text=mensaje)
        self.root.after(duracion, lambda: self.status_label.config(text="Listo"))
    
    def ver_detalles_gui(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Selecciona un proyecto para ver sus detalles")
            return
        
        item = self.tabla.item(seleccion[0])
        proyecto_id = int(item['values'][0])
        proyecto = next((p for p in self.proyectos if p.id == proyecto_id), None)
        
        if proyecto:
            proyecto.mostrar_detalles(self.root)
    
    def abrir_precios_desde_modal(self, parent_window):
        """Abre la ventana de precios como modal desde otra ventana"""
        ventana = tk.Toplevel(parent_window)
        ventana.title("Lista de Precios por Cliente")
        ventana.geometry("750x550")
        ventana.minsize(700, 500)
        ventana.configure(bg='#1e1e1e')
        ventana.grab_set()
        ventana.transient(parent_window)
        
        ventana.update_idletasks()
        x = parent_window.winfo_x() + (parent_window.winfo_width() - 750) // 2
        y = parent_window.winfo_y() + (parent_window.winfo_height() - 550) // 2
        ventana.geometry(f"+{x}+{y}")
        
        ventana.columnconfigure(0, weight=1)
        ventana.rowconfigure(1, weight=1)
        
        header_frame = ttk.Frame(ventana)
        header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=15)
        header_frame.columnconfigure(0, weight=1)
        
        ttk.Label(header_frame, text="LISTA DE PRECIOS POR CLIENTE", 
                 font=("Arial", 14, "bold"), foreground="#4a9eff").pack(anchor="w")
        ttk.Label(header_frame, text="Consulta rápida de precios normal y con corte láser", 
                 font=("Arial", 9), foreground="#a0a0a0").pack(anchor="w")
        
        busqueda_frame = ttk.Frame(ventana)
        busqueda_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=10)
        busqueda_frame.columnconfigure(1, weight=1)
        
        ttk.Label(busqueda_frame, text="Buscar:", font=("Arial", 9, "bold")).pack(side=tk.LEFT, padx=5)
        busqueda_var = tk.StringVar()
        busqueda_entry = ttk.Entry(busqueda_frame, textvariable=busqueda_var)
        busqueda_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        if not self.clientes:
            ttk.Label(ventana, text="No hay precios registrados aún", foreground="#a0a0a0").grid(row=2, column=0, pady=20)
        else:
            tabla_frame = ttk.Frame(ventana)
            tabla_frame.grid(row=2, column=0, sticky="nsew", padx=20, pady=10)
            tabla_frame.columnconfigure(0, weight=1)
            tabla_frame.rowconfigure(0, weight=1)
            
            scrollbar = ttk.Scrollbar(tabla_frame, orient=tk.VERTICAL)
            scrollbar.grid(row=0, column=1, sticky="ns")
            
            tabla_precios = ttk.Treeview(tabla_frame, columns=("Cliente", "Precio Normal", "Precio Láser"), 
                                        show="headings", yscrollcommand=scrollbar.set)
            scrollbar.config(command=tabla_precios.yview)
            
            tabla_precios.heading("Cliente", text="Cliente")
            tabla_precios.heading("Precio Normal", text="Precio Normal (S//m)")
            tabla_precios.heading("Precio Láser", text="Precio con Láser (S//m)")
            tabla_precios.column("Cliente", width=300)
            tabla_precios.column("Precio Normal", width=200)
            tabla_precios.column("Precio Láser", width=200)
            
            def actualizar_lista_precios(event=None):
                for item in tabla_precios.get_children():
                    tabla_precios.delete(item)
                
                termino_busqueda = busqueda_var.get().lower()
                
                for cliente, precios in sorted(self.clientes.items()):
                    if termino_busqueda in cliente.lower():
                        if isinstance(precios, dict):
                            precio_normal = precios.get('normal', 'N/A')
                            precio_laser = precios.get('laser', 'N/A')
                        else:
                            precio_normal = precios
                            precio_laser = 'N/A'
                        tabla_precios.insert("", tk.END, values=(
                            cliente, 
                            f"S/ {precio_normal}/m" if precio_normal != 'N/A' else 'N/A',
                            f"S/ {precio_laser}/m" if precio_laser != 'N/A' else 'N/A'
                        ))
            
            actualizar_lista_precios()
            busqueda_var.trace('w', lambda *args: actualizar_lista_precios())
            
            tabla_precios.grid(row=0, column=0, sticky="nsew")
        
        btn_frame = ttk.Frame(ventana)
        btn_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=10)
        ttk.Button(btn_frame, text="Cerrar", command=ventana.destroy).pack()
    
    def editar_proyecto_completo_gui(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Selecciona un proyecto para editar")
            return
        
        item = self.tabla.item(seleccion[0])
        proyecto_id = int(item['values'][0])
        proyecto = next((p for p in self.proyectos if p.id == proyecto_id), None)
        
        if not proyecto:
            return
        
        ventana = tk.Toplevel(self.root)
        ventana.title("Editar Proyecto")
        ventana.geometry("600x800")
        ventana.minsize(550, 750)
        ventana.configure(bg='#1e1e1e')
        ventana.grab_set()
        
        ventana.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - 600) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 800) // 2
        ventana.geometry(f"+{x}+{y}")
        
        ventana.columnconfigure(0, weight=1)
        ventana.rowconfigure(1, weight=1)
        
        header_frame = ttk.Frame(ventana)
        header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=15)
        ttk.Label(header_frame, text=f"Editar Proyecto - ID: {proyecto.id}", 
                 font=("Arial", 14, "bold")).pack(anchor="w")
        
        # Botón Ver Precios en el header
        ttk.Button(header_frame, text="💰 Ver Precios", 
                  command=lambda: self.abrir_precios_desde_modal(ventana)).pack(anchor="e", pady=5)
        
        frame = ttk.Frame(ventana, padding="20")
        frame.grid(row=1, column=0, sticky="nsew")
        frame.columnconfigure(1, weight=1)
        
        # Cliente
                # === AUTOCOMPLETADO DE CLIENTES (EDICIÓN) ===
        ttk.Label(frame, text="Cliente *", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky=tk.W, pady=5)

        cliente_frame = ttk.Frame(frame)
        cliente_frame.grid(row=0, column=1, pady=5, sticky="ew")
        cliente_frame.columnconfigure(0, weight=1)

        cliente_var = tk.StringVar(value=proyecto.cliente)
        cliente_combo = ttk.Entry(cliente_frame, textvariable=cliente_var, width=40)  # <-- MISMO NOMBRE
        cliente_combo.grid(row=0, column=0, sticky="ew")

        # Listbox
        listbox = tk.Listbox(cliente_frame, height=6, bg='#2d2d2d', fg='white', selectbackground="#B43131")
        listbox.grid(row=1, column=0, sticky="ew")
        listbox.grid_remove()

        def actualizar_sugerencias(*args):
            typed = cliente_var.get().strip().lower()
            listbox.delete(0, tk.END)
            if not typed:
                listbox.grid_remove()
                return
            matches = [c for c in self.clientes.keys() if typed in c.lower()]
            for match in matches:
                listbox.insert(tk.END, match)
            if matches:
                listbox.grid()
            else:
                listbox.grid_remove()

        def seleccionar(event):
            if listbox.curselection():
                seleccionado = listbox.get(listbox.curselection())
                cliente_var.set(seleccionado)
                listbox.grid_remove()

        cliente_var.trace('w', actualizar_sugerencias)
        listbox.bind("<<ListboxSelect>>", seleccionar)
        listbox.bind("<FocusOut>", lambda e: listbox.grid_remove())
        cliente_combo.bind("<FocusOut>", lambda e: cliente_frame.after(100, lambda: listbox.grid_remove()))
        
        # Nombre Proyecto
        ttk.Label(frame, text="Nombre Proyecto *", font=("Arial", 10, "bold")).grid(row=1, column=0, sticky=tk.W, pady=5)
        proyecto_var = tk.StringVar(value=proyecto.proyecto)
        ttk.Entry(frame, textvariable=proyecto_var, width=40).grid(row=1, column=1, pady=5, sticky="ew")
        
        # Tela
        ttk.Label(frame, text="Nombre Tela *", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky=tk.W, pady=5)
        tela_var = tk.StringVar(value=proyecto.tela)
        ttk.Entry(frame, textvariable=tela_var, width=40).grid(row=2, column=1, pady=5, sticky="ew")
        
        # Ancho
        ttk.Label(frame, text="Ancho Tela", font=("Arial", 10, "bold")).grid(row=3, column=0, sticky=tk.W, pady=5)
        ancho_var = tk.StringVar(value=proyecto.ancho)
        ancho_combo = ttk.Combobox(frame, textvariable=ancho_var, width=40, state="readonly")
        ancho_combo['values'] = ["1.60", "1.80"]
        ancho_combo.grid(row=3, column=1, pady=5, sticky="ew")
        
        # Precio por Metro
        ttk.Label(frame, text="Precio por Metro (S//m) *", font=("Arial", 10, "bold")).grid(row=4, column=0, sticky=tk.W, pady=5)
        precio_metro_var = tk.StringVar(value=str(proyecto.precio_por_metro))
        ttk.Entry(frame, textvariable=precio_metro_var, width=40).grid(row=4, column=1, pady=5, sticky="ew")
        
        # Laser
        laser_var = tk.BooleanVar(value=proyecto.laser)
        ttk.Checkbutton(frame, text="Requiere Corte Laser", variable=laser_var).grid(row=5, column=0, columnspan=2, sticky=tk.W, pady=10)
        
        # Reposición
        reposicion_var = tk.BooleanVar(value=proyecto.es_reposicion)
        ttk.Checkbutton(frame, text="¿Es Reposición?", variable=reposicion_var).grid(row=6, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # Máquina de Impresión
        ttk.Label(frame, text="Máquina de Impresión", font=("Arial", 10, "bold")).grid(row=7, column=0, sticky=tk.W, pady=5)
        maquina_var = tk.StringVar(value=proyecto.maquina_impresion)
        maquina_combo = ttk.Combobox(frame, textvariable=maquina_var, width=40)
        maquina_combo['values'] = self.maquinas_disponibles
        maquina_combo.grid(row=7, column=1, pady=5, sticky="ew")
        
        # Notas
        ttk.Label(frame, text="Notas", font=("Arial", 10, "bold")).grid(row=8, column=0, sticky=tk.NW, pady=5)
        notas_text = tk.Text(frame, width=38, height=6, bg='#2d2d2d', fg='#e0e0e0', 
                            insertbackground='white', relief=tk.FLAT, padx=5, pady=5)
        notas_text.insert("1.0", proyecto.notas)
        notas_text.grid(row=8, column=1, pady=5, sticky="ew")
        
        def guardar_cambios():
            if not cliente_var.get() or not proyecto_var.get() or not tela_var.get() or not precio_metro_var.get():
                messagebox.showerror("Error", "Completa todos los campos obligatorios (*)")
                return
            
            try:
                precio_metro = float(precio_metro_var.get())
            except ValueError:
                messagebox.showerror("Error", "El precio por metro debe ser un número válido")
                return
            
            # Actualizar todos los campos del proyecto
            proyecto.cliente = cliente_var.get()
            proyecto.proyecto = proyecto_var.get()
            proyecto.tela = tela_var.get()
            proyecto.ancho = ancho_var.get()
            proyecto.precio_por_metro = precio_metro
            proyecto.laser = laser_var.get()
            proyecto.es_reposicion = reposicion_var.get()
            proyecto.maquina_impresion = maquina_var.get()
            proyecto.notas = notas_text.get("1.0", tk.END).strip()
            
            # Actualizar precio del cliente
            if cliente_var.get() in self.clientes:
                if isinstance(self.clientes[cliente_var.get()], dict):
                    if proyecto.laser:
                        self.clientes[cliente_var.get()]['laser'] = precio_metro
                    else:
                        self.clientes[cliente_var.get()]['normal'] = precio_metro
                else:
                    self.clientes[cliente_var.get()] = {'normal': precio_metro, 'laser': precio_metro}
            else:
                self.clientes[cliente_var.get()] = {'normal': precio_metro, 'laser': precio_metro}
            
            self.guardar_datos()
            self.actualizar_tabla()
            ventana.destroy()
            self.mostrar_mensaje_estado(f"✓ Proyecto '{proyecto.proyecto}' actualizado exitosamente")
        
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=9, column=0, columnspan=2, pady=20)
        ttk.Button(btn_frame, text="Guardar Cambios", command=guardar_cambios, width=18).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancelar", command=ventana.destroy, width=15).pack(side=tk.LEFT, padx=5)
    
    def enviar_a_impresion_gui(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Selecciona un proyecto")
            return
        
        item = self.tabla.item(seleccion[0])
        proyecto_id = int(item['values'][0])
        proyecto = next((p for p in self.proyectos if p.id == proyecto_id), None)
        
        if not proyecto:
            return
        
        try:
            proyecto.enviar_a_impresion()
            self.guardar_datos()
            self.actualizar_tabla()
            self.mostrar_mensaje_estado(f"✓ '{proyecto.proyecto}' enviado a impresión")
        except ValueError as e:
            messagebox.showerror("Error", str(e))
    
    def finalizar_produccion_gui(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Selecciona un proyecto")
            return
        
        item = self.tabla.item(seleccion[0])
        proyecto_id = int(item['values'][0])
        proyecto = next((p for p in self.proyectos if p.id == proyecto_id), None)
        
        if not proyecto:
            return
        
        ventana = tk.Toplevel(self.root)
        ventana.title("Finalizar Produccion")
        ventana.geometry("450x280")
        ventana.configure(bg='#1e1e1e')
        ventana.grab_set()
        ventana.resizable(False, False)
        
        ventana.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - 450) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 280) // 2
        ventana.geometry(f"+{x}+{y}")
        
        frame = ttk.Frame(ventana, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text=f"Proyecto: {proyecto.proyecto}", 
                 font=("Arial", 12, "bold")).pack(pady=10)
        ttk.Label(frame, text="Metraje total producido:", 
                 font=("Arial", 10)).pack(pady=5)
        
        metraje_var = tk.StringVar()
        metraje_entry = ttk.Entry(frame, textvariable=metraje_var, width=30, font=("Arial", 11))
        metraje_entry.pack(pady=10)
        metraje_entry.focus()
        
        def finalizar():
            if not metraje_var.get():
                messagebox.showerror("Error", "Ingresa el metraje")
                return
            
            try:
                proyecto.finalizar_produccion(float(metraje_var.get()))
                self.guardar_datos()
                self.actualizar_tabla()
                ventana.destroy()
                self.mostrar_mensaje_estado(f"✓ '{proyecto.proyecto}' finalizado")
            except ValueError as e:
                messagebox.showerror("Error", str(e))
        
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="Finalizar", command=finalizar, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancelar", command=ventana.destroy, width=15).pack(side=tk.LEFT, padx=5)
    
    def generar_reporte_por_fecha(self, fecha_inicio_str, fecha_fin_str, opciones=None, cliente_filtro=None, solo_reposiciones=False):
        if opciones is None:
            opciones = {'total_proyectos': True, 'total_metraje': True, 'monto_total': True, 'tiempo_promedio_diseno': False}
        
        try:
            fecha_inicio = datetime.strptime(fecha_inicio_str, "%d/%m/%Y")
            fecha_fin = datetime.strptime(fecha_fin_str, "%d/%m/%Y")
            fecha_fin = fecha_fin.replace(hour=23, minute=59, second=59)
            
            proyectos_filtrados = []
            
            for proyecto in self.proyectos:
                if proyecto.estado == "Finalizado" and proyecto.fecha_fin_produccion:
                    if fecha_inicio <= proyecto.fecha_fin_produccion <= fecha_fin:
                        # Filtro de cliente
                        if cliente_filtro and cliente_filtro != "Todos los Clientes":
                            if proyecto.cliente != cliente_filtro:
                                continue
                        
                        # Filtro de reposiciones
                        if solo_reposiciones and not proyecto.es_reposicion:
                            continue
                        
                        proyectos_filtrados.append(proyecto)
            
            datos_calculados = {}
            
            if opciones.get('total_proyectos', False):
                datos_calculados['total_proyectos'] = len(proyectos_filtrados)
            
            if opciones.get('total_metraje', False):
                total_metraje = sum(
                    float(p.metraje_total) if p.metraje_total else 0 
                    for p in proyectos_filtrados
                )
                datos_calculados['total_metraje'] = total_metraje
            
            if opciones.get('monto_total', False):
                monto_total = sum(p.calcular_monto_total() for p in proyectos_filtrados)
                datos_calculados['monto_total'] = monto_total
            
            if opciones.get('tiempo_promedio_diseno', False):
                tiempos_diseno = [
                    p.calcular_tiempo_diseno() for p in proyectos_filtrados 
                    if p.calcular_tiempo_diseno() is not None
                ]
                if tiempos_diseno:
                    datos_calculados['tiempo_promedio_diseno'] = sum(tiempos_diseno) / len(tiempos_diseno)
                else:
                    datos_calculados['tiempo_promedio_diseno'] = 0
            
            return proyectos_filtrados, datos_calculados
            
        except ValueError as e:
            raise ValueError(f"Error en formato de fecha. Use DD/MM/AAAA: {e}")
    
    def abrir_ventana_reporte_fechas(self):
        ventana = tk.Toplevel(self.root)
        ventana.title("Reporte Personalizado por Fechas")
        ventana.geometry("1200x750")
        ventana.minsize(1000, 600)
        ventana.configure(bg='#1e1e1e')
        ventana.grab_set()
        
        ventana.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - 1200) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 750) // 2
        ventana.geometry(f"+{x}+{y}")
        
        ventana.columnconfigure(0, weight=1)
        ventana.rowconfigure(1, weight=1)
        
        titulo_frame = ttk.Frame(ventana)
        titulo_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=15)
        titulo_frame.columnconfigure(0, weight=1)
        
        ttk.Label(titulo_frame, text="GENERADOR DE REPORTES", 
                 font=("Arial", 16, "bold"), foreground="#4a9eff").pack(anchor="w")
        ttk.Label(titulo_frame, text="Filtra proyectos y selecciona qué datos calcular", 
                 font=("Arial", 9), foreground="#a0a0a0").pack(anchor="w")
        
        content_frame = ttk.Frame(ventana)
        content_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        content_frame.columnconfigure(0, weight=1)
        content_frame.rowconfigure(2, weight=1)
        
        filtros_frame = ttk.LabelFrame(content_frame, text="  Filtros de Búsqueda  ", padding="12")
        filtros_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        filtros_frame.columnconfigure(1, weight=1)
        filtros_frame.columnconfigure(3, weight=1)
        
        ttk.Label(filtros_frame, text="Fecha Inicio:", font=("Arial", 9, "bold")).grid(row=0, column=0, padx=5, pady=5, sticky=tk.E)
        fecha_inicio_var = tk.StringVar(value=datetime.now().replace(day=1).strftime("%d/%m/%Y"))
        ttk.Entry(filtros_frame, textvariable=fecha_inicio_var, width=15, font=("Arial", 9)).grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)
        
        ttk.Label(filtros_frame, text="Fecha Fin:", font=("Arial", 9, "bold")).grid(row=0, column=2, padx=5, pady=5, sticky=tk.E)
        fecha_fin_var = tk.StringVar(value=datetime.now().strftime("%d/%m/%Y"))
        ttk.Entry(filtros_frame, textvariable=fecha_fin_var, width=15, font=("Arial", 9)).grid(row=0, column=3, padx=5, pady=5, sticky=tk.W)
        
        ttk.Label(filtros_frame, text="Cliente:", font=("Arial", 9, "bold")).grid(row=1, column=0, padx=5, pady=5, sticky=tk.E)
        cliente_filtro_var = tk.StringVar(value="Todos los Clientes")
        clientes_unicos = sorted(set(p.cliente for p in self.proyectos))
        cliente_combo = ttk.Combobox(filtros_frame, textvariable=cliente_filtro_var, width=30, state="readonly", font=("Arial", 9))
        cliente_combo['values'] = ["Todos los Clientes"] + clientes_unicos
        cliente_combo.grid(row=1, column=1, padx=5, pady=5, sticky="ew")
        
        # Checkbox para filtrar solo reposiciones
        solo_reposiciones_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(filtros_frame, text="Solo Reposiciones", variable=solo_reposiciones_var).grid(row=1, column=2, columnspan=2, padx=5, pady=5, sticky=tk.W)
        
        opciones_frame = ttk.LabelFrame(content_frame, text="  Selecciona Datos a Incluir  ", padding="12")
        opciones_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        opciones_frame.columnconfigure(0, weight=1)
        
        var_total_proyectos = tk.BooleanVar(value=True)
        var_total_metraje = tk.BooleanVar(value=True)
        var_monto_total = tk.BooleanVar(value=True)
        var_tiempo_diseno = tk.BooleanVar(value=False)
        
        opciones_inner = ttk.Frame(opciones_frame)
        opciones_inner.pack(fill=tk.X)
        
        ttk.Checkbutton(opciones_inner, text="Total de Proyectos", variable=var_total_proyectos).pack(side=tk.LEFT, padx=20)
        ttk.Checkbutton(opciones_inner, text="Total de Metraje (m)", variable=var_total_metraje).pack(side=tk.LEFT, padx=20)
        ttk.Checkbutton(opciones_inner, text="Monto Total (S/)", variable=var_monto_total).pack(side=tk.LEFT, padx=20)
        ttk.Checkbutton(opciones_inner, text="Tiempo Promedio Diseño (h)", variable=var_tiempo_diseno).pack(side=tk.LEFT, padx=20)
        
        resultado_frame = ttk.LabelFrame(content_frame, text="  Resultados del Reporte  ", padding="8")
        resultado_frame.grid(row=2, column=0, sticky="nsew", pady=(0, 10))
        resultado_frame.columnconfigure(0, weight=1)
        resultado_frame.rowconfigure(0, weight=1)
        
        tabla_scroll_y = ttk.Scrollbar(resultado_frame, orient=tk.VERTICAL)
        tabla_scroll_y.grid(row=0, column=1, sticky="ns")
        
        tabla_scroll_x = ttk.Scrollbar(resultado_frame, orient=tk.HORIZONTAL)
        tabla_scroll_x.grid(row=1, column=0, sticky="ew")
        
        columnas_reporte = ("ID", "Cliente", "Proyecto", "Tela", "Metros", "S//m", "Monto", "Reposición", "Máquina", "Tiempo Diseño (h)")
        tabla_reporte = ttk.Treeview(resultado_frame, columns=columnas_reporte, 
                                    show="headings", yscrollcommand=tabla_scroll_y.set,
                                    xscrollcommand=tabla_scroll_x.set)
        tabla_scroll_y.config(command=tabla_reporte.yview)
        tabla_scroll_x.config(command=tabla_reporte.xview)
        
        anchos_reporte = {"ID": 50, "Cliente": 120, "Proyecto": 130, "Tela": 100, 
                         "Metros": 80, "S//m": 80, "Monto": 100, "Reposición": 90, 
                         "Máquina": 110, "Tiempo Diseño (h)": 120}
        
        for col in columnas_reporte:
            tabla_reporte.heading(col, text=col)
            tabla_reporte.column(col, width=anchos_reporte.get(col, 100), anchor=tk.CENTER)
        
        tabla_reporte.grid(row=0, column=0, sticky="nsew")
        
        resumen_frame = ttk.LabelFrame(content_frame, text="  Resumen Calculado  ", padding="12")
        resumen_frame.grid(row=3, column=0, sticky="ew")
        resumen_frame.columnconfigure(0, weight=1)
        
        resumen_inner = ttk.Frame(resumen_frame)
        resumen_inner.pack(fill=tk.X)
        
        resumen_labels = {}
        resumen_labels['proyectos'] = ttk.Label(resumen_inner, text="", font=("Arial", 9, "bold"), foreground="#4a9eff")
        resumen_labels['proyectos'].pack(side=tk.LEFT, padx=15)
        
        resumen_labels['metraje'] = ttk.Label(resumen_inner, text="", font=("Arial", 9, "bold"), foreground="#ab47bc")
        resumen_labels['metraje'].pack(side=tk.LEFT, padx=15)
        
        resumen_labels['monto'] = ttk.Label(resumen_inner, text="", font=("Arial", 9, "bold"), foreground="#4caf50")
        resumen_labels['monto'].pack(side=tk.LEFT, padx=15)
        
        resumen_labels['tiempo'] = ttk.Label(resumen_inner, text="", font=("Arial", 9, "bold"), foreground="#ff9800")
        resumen_labels['tiempo'].pack(side=tk.LEFT, padx=15)
        
        def generar_reporte():
            for item in tabla_reporte.get_children():
                tabla_reporte.delete(item)
            
            for label in resumen_labels.values():
                label.config(text="")
            
            try:
                opciones = {
                    'total_proyectos': var_total_proyectos.get(),
                    'total_metraje': var_total_metraje.get(),
                    'monto_total': var_monto_total.get(),
                    'tiempo_promedio_diseno': var_tiempo_diseno.get()
                }
                
                proyectos, datos_calculados = self.generar_reporte_por_fecha(
                    fecha_inicio_var.get(), 
                    fecha_fin_var.get(),
                    opciones,
                    cliente_filtro_var.get(),
                    solo_reposiciones_var.get()
                )
                
                if not proyectos:
                    messagebox.showinfo("Sin Resultados", 
                                       "No se encontraron proyectos finalizados en el rango especificado.")
                    return
                
                for p in proyectos:
                    metros = float(p.metraje_total) if p.metraje_total else 0
                    precio_metro = float(p.precio_por_metro)
                    monto = p.calcular_monto_total()
                    tiempo_diseno = p.calcular_tiempo_diseno()
                    
                    tabla_reporte.insert("", tk.END, values=(
                        p.id,
                        p.cliente,
                        p.proyecto,
                        p.tela,
                        f"{metros:.2f}m" if metros else "N/A",
                        f"S/ {precio_metro:.2f}",
                        f"S/ {monto:.2f}",
                        "Sí" if p.es_reposicion else "No",
                        p.maquina_impresion if p.maquina_impresion else "N/A",
                        f"{tiempo_diseno:.2f}h" if tiempo_diseno else "N/A"
                    ))
                
                if datos_calculados.get('total_proyectos') is not None:
                    resumen_labels['proyectos'].config(
                        text=f"Proyectos: {datos_calculados['total_proyectos']}"
                    )
                
                if datos_calculados.get('total_metraje') is not None:
                    resumen_labels['metraje'].config(
                        text=f"Total Metraje: {datos_calculados['total_metraje']:.2f}m"
                    )
                
                if datos_calculados.get('monto_total') is not None:
                    resumen_labels['monto'].config(
                        text=f"Monto Total: S/ {datos_calculados['monto_total']:.2f}"
                    )
                
                if datos_calculados.get('tiempo_promedio_diseno') is not None:
                    resumen_labels['tiempo'].config(
                        text=f"Promedio Diseño: {datos_calculados['tiempo_promedio_diseno']:.2f}h"
                    )
                
            except ValueError as e:
                messagebox.showerror("Error", f"Error: {str(e)}")
        
        btn_frame = ttk.Frame(ventana)
        btn_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=10)
        btn_frame.columnconfigure(0, weight=1)
        
        btn_inner = ttk.Frame(btn_frame)
        btn_inner.pack()
        
        ttk.Button(btn_inner, text="Generar Reporte", command=generar_reporte, width=20).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_inner, text="Cerrar", command=ventana.destroy, width=15).pack(side=tk.LEFT, padx=5)
    
    def nuevo_proyecto(self):
        ventana = tk.Toplevel(self.root)
        ventana.title("Nuevo Proyecto")
        ventana.geometry("650x780")
        ventana.minsize(600, 750)
        ventana.configure(bg='#1e1e1e')
        ventana.grab_set()
        
        ventana.columnconfigure(0, weight=1)
        ventana.rowconfigure(1, weight=1)
        
        header_frame = ttk.Frame(ventana)
        header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=15)
        ttk.Label(header_frame, text="Crear Nuevo Proyecto", font=("Arial", 14, "bold")).pack(anchor="w")
        
        # Botón Ver Precios en el header
        ttk.Button(header_frame, text="💰 Ver Precios", 
                  command=lambda: self.abrir_precios_desde_modal(ventana)).pack(anchor="e", pady=5)
        
        frame = ttk.Frame(ventana, padding="20")
        frame.grid(row=1, column=0, sticky="nsew")
        frame.columnconfigure(1, weight=1)
        
                # === AUTOCOMPLETADO DE CLIENTES (SIN CAMBIAR NOMBRES) ===
        ttk.Label(frame, text="Cliente *", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky=tk.W, pady=5)

        cliente_frame = ttk.Frame(frame)
        cliente_frame.grid(row=0, column=1, pady=5, sticky="ew")
        cliente_frame.columnconfigure(0, weight=1)

        cliente_var = tk.StringVar()
        cliente_combo = ttk.Entry(cliente_frame, textvariable=cliente_var, width=40)  # <-- MISMO NOMBRE
        cliente_combo.grid(row=0, column=0, sticky="ew")

        # Listbox para sugerencias
        listbox = tk.Listbox(cliente_frame, height=6, bg='#2d2d2d', fg='white', selectbackground='#404040')
        listbox.grid(row=1, column=0, sticky="ew")
        listbox.grid_remove()

        def actualizar_sugerencias(*args):
            typed = cliente_var.get().strip().lower()
            listbox.delete(0, tk.END)
            if not typed:
                listbox.grid_remove()
                return
            matches = [c for c in self.clientes.keys() if typed in c.lower()]
            for match in matches:
                listbox.insert(tk.END, match)
            if matches:
                listbox.grid()
            else:
                listbox.grid_remove()

        def seleccionar(event):
            if listbox.curselection():
                seleccionado = listbox.get(listbox.curselection())
                cliente_var.set(seleccionado)
                listbox.grid_remove()

        cliente_var.trace('w', actualizar_sugerencias)
        listbox.bind("<<ListboxSelect>>", seleccionar)
        listbox.bind("<FocusOut>", lambda e: listbox.grid_remove())
        cliente_combo.bind("<FocusOut>", lambda e: cliente_frame.after(100, lambda: listbox.grid_remove()))

        ttk.Label(frame, text="Nombre Proyecto *", font=("Arial", 10, "bold")).grid(row=1, column=0, sticky=tk.W, pady=5)
        proyecto_var = tk.StringVar()
        ttk.Entry(frame, textvariable=proyecto_var, width=40).grid(row=1, column=1, pady=5, sticky="ew")
        
        ttk.Label(frame, text="Nombre Tela *", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky=tk.W, pady=5)
        tela_var = tk.StringVar()
        ttk.Entry(frame, textvariable=tela_var, width=40).grid(row=2, column=1, pady=5, sticky="ew")
        
        ttk.Label(frame, text="Ancho Tela", font=("Arial", 10, "bold")).grid(row=3, column=0, sticky=tk.W, pady=5)
        ancho_var = tk.StringVar(value="1.60")
        ancho_combo = ttk.Combobox(frame, textvariable=ancho_var, width=40, state="readonly")
        ancho_combo['values'] = ["1.60", "1.80"]
        ancho_combo.grid(row=3, column=1, pady=5, sticky="ew")
        
        # Laser checkbox primero para actualizar precio
        laser_var = tk.BooleanVar(value=False)
        
        ttk.Label(frame, text="Precio por Metro (S//m) *", font=("Arial", 10, "bold")).grid(row=4, column=0, sticky=tk.W, pady=5)
        precio_metro_var = tk.StringVar()
        precio_entry = ttk.Entry(frame, textvariable=precio_metro_var, width=40)
        precio_entry.grid(row=4, column=1, pady=5, sticky="ew")
        
        precio_label = ttk.Label(frame, text="", foreground="#a0a0a0", font=("Arial", 8))
        precio_label.grid(row=5, column=1, sticky=tk.W)
        
        def actualizar_precio_sugerido(event=None):
            cliente = cliente_var.get()
            if cliente in self.clientes:
                precios = self.clientes[cliente]
                if isinstance(precios, dict):
                    if laser_var.get():
                        precio_sugerido = precios.get('laser', precios.get('normal', 'N/A'))
                    else:
                        precio_sugerido = precios.get('normal', 'N/A')
                else:
                    precio_sugerido = precios
                
                if precio_sugerido != 'N/A':
                    tipo = "con láser" if laser_var.get() else "normal"
                    precio_label.config(text=f"Precio {tipo}: S/ {precio_sugerido}/m")
                else:
                    precio_label.config(text="")
            else:
                precio_label.config(text="")
        
        cliente_combo.bind('<<ComboboxSelected>>', actualizar_precio_sugerido)
        
        ttk.Checkbutton(frame, text="Requiere Corte Laser", variable=laser_var, 
                       command=actualizar_precio_sugerido).grid(row=6, column=0, columnspan=2, sticky=tk.W, pady=10)
        
        reposicion_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(frame, text="¿Es Reposición?", variable=reposicion_var).grid(row=7, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        ttk.Label(frame, text="Máquina de Impresión", font=("Arial", 10, "bold")).grid(row=8, column=0, sticky=tk.W, pady=5)
        maquina_var = tk.StringVar()
        maquina_combo = ttk.Combobox(frame, textvariable=maquina_var, width=40)
        maquina_combo['values'] = self.maquinas_disponibles
        maquina_combo.grid(row=8, column=1, pady=5, sticky="ew")
        
        ttk.Label(frame, text="Notas", font=("Arial", 10, "bold")).grid(row=9, column=0, sticky=tk.NW, pady=5)
        notas_text = tk.Text(frame, width=38, height=4, bg='#2d2d2d', fg='#e0e0e0', 
                            insertbackground='white', relief=tk.FLAT, padx=5, pady=5)
        notas_text.grid(row=9, column=1, pady=5, sticky="ew")
        
        def guardar():
            if not cliente_var.get() or not proyecto_var.get() or not tela_var.get() or not precio_metro_var.get():
                messagebox.showerror("Error", "Completa todos los campos obligatorios (*)")
                return
            
            try:
                precio_metro = float(precio_metro_var.get())
            except ValueError:
                messagebox.showerror("Error", "El precio por metro debe ser un número válido")
                return
            
            nuevo_id = max([p.id for p in self.proyectos], default=0) + 1
            nuevo_proyecto = Proyecto(
                id_proyecto=nuevo_id,
                cliente=cliente_var.get(),
                nombre_proyecto=proyecto_var.get(),
                tela=tela_var.get(),
                ancho=ancho_var.get(),
                precio_por_metro=precio_metro,
                laser=laser_var.get(),
                notas=notas_text.get("1.0", tk.END).strip(),
                es_reposicion=reposicion_var.get(),
                maquina_impresion=maquina_var.get()
            )
            self.proyectos.append(nuevo_proyecto)
            
            # Actualizar precios del cliente
            if cliente_var.get() in self.clientes:
                if isinstance(self.clientes[cliente_var.get()], dict):
                    if laser_var.get():
                        self.clientes[cliente_var.get()]['laser'] = precio_metro
                    else:
                        self.clientes[cliente_var.get()]['normal'] = precio_metro
                else:
                    self.clientes[cliente_var.get()] = {'normal': precio_metro, 'laser': precio_metro}
            else:
                self.clientes[cliente_var.get()] = {'normal': precio_metro, 'laser': precio_metro}
            
            self.guardar_datos()
            self.actualizar_tabla()
            ventana.destroy()
            self.mostrar_mensaje_estado(f"✓ Proyecto creado exitosamente")
        
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=10, column=0, columnspan=2, pady=20)
        ttk.Button(btn_frame, text="Crear", command=guardar).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancelar", command=ventana.destroy).pack(side=tk.LEFT, padx=5)
    
    def eliminar_proyecto(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Selecciona un proyecto para eliminar")
            return
        
        if messagebox.askyesno("Confirmar", "¿Estás seguro de eliminar este proyecto?"):
            item = self.tabla.item(seleccion[0])
            proyecto_id = int(item['values'][0])
            self.proyectos = [p for p in self.proyectos if p.id != proyecto_id]
            self.guardar_datos()
            self.actualizar_tabla()
            self.mostrar_mensaje_estado("✓ Proyecto eliminado")
    
    def ver_precios(self):
        #Editor completo de precios: agregar, editar, eliminar, auto +2
            ventana = tk.Toplevel(self.root)
            ventana.title("Lista de Precios por Cliente")
            ventana.geometry("850x600")
            ventana.minsize(750, 500)
            ventana.configure(bg='#1e1e1e')
            ventana.grab_set()

        # Centrado
            ventana.update_idletasks()
            x = self.root.winfo_x() + (self.root.winfo_width() - 850) // 2
            y = self.root.winfo_y() + (self.root.winfo_height() - 600) // 2
            ventana.geometry(f"+{x}+{y}")

        # Header
            ttk.Label(ventana, text="EDITOR DE PRECIOS POR CLIENTE", font=("Arial", 14, "bold"), foreground="#4a9eff").pack(pady=15)

        # Búsqueda
            search_frame = ttk.Frame(ventana)
            search_frame.pack(fill=tk.X, padx=20, pady=5)
            ttk.Label(search_frame, text="Buscar:").pack(side=tk.LEFT)
            search_var = tk.StringVar()
            search_entry = ttk.Entry(search_frame, textvariable=search_var)
            search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        # Tabla
            tabla_frame = ttk.Frame(ventana)
            tabla_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

            cols = ("Cliente", "Normal", "Láser", "Acciones")
            tabla = ttk.Treeview(tabla_frame, columns=cols, show="headings")
            for col, text, width in zip(cols, ["Cliente", "Normal (S//m)", "Láser (S//m)", "Acciones"], [280, 150, 150, 150]):
                tabla.heading(col, text=text)
                tabla.column(col, width=width, anchor="center" if col != "Cliente" else "w")
            tabla.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

            vsb = ttk.Scrollbar(tabla_frame, orient="vertical", command=tabla.yview)
            tabla.configure(yscrollcommand=vsb.set)
            vsb.pack(side=tk.RIGHT, fill=tk.Y)

        # Actualizar tabla
            def actualizar():
                for item in tabla.get_children():
                    tabla.delete(item)
                term = search_var.get().lower()
                for cliente in sorted(self.clientes.keys()):
                    if term in cliente.lower():
                        p = self.clientes[cliente]
                        normal = p.get('normal', 0.0) if isinstance(p, dict) else p
                        laser = p.get('laser', 0.0) if isinstance(p, dict) else 0.0
                        iid = tabla.insert("", tk.END, values=(
                            cliente,
                            f"S/ {normal:.2f}",
                            f"S/ {laser:.2f}",
                            ""
                        ))
                        # Botones
                        frame_btn = ttk.Frame(tabla)
                        ttk.Button(frame_btn, text="Editar", command=lambda c=cliente: editar_precio(c)).pack(side=tk.LEFT, padx=2)
                        ttk.Button(frame_btn, text="Eliminar", command=lambda c=cliente: eliminar_precio(c)).pack(side=tk.LEFT, padx=2)
                        tabla.window_create(iid, window=frame_btn, column=3)

            search_var.trace('w', lambda *a: actualizar())

            # === FUNCIONES INTERNAS ===
            def editar_precio(cliente_editar=None):
                es_edicion = cliente_editar is not None
                cliente_original = cliente_editar

                if es_edicion:
                    p = self.clientes.get(cliente_editar, {})
                    normal = p.get('normal', 0.0) if isinstance(p, dict) else p
                    laser = p.get('laser', 0.0) if isinstance(p, dict) else 0.0
                else:
                    normal = laser = 0.0

                modal = tk.Toplevel(ventana)
                modal.title("Editar Precio" if es_edicion else "Nuevo Precio")
                modal.geometry("450x300")
                modal.configure(bg='#1e1e1e')
                modal.grab_set()
                modal.resizable(False, False)

                modal.update_idletasks()
                x = ventana.winfo_x() + (ventana.winfo_width() - 450) // 2
                y = ventana.winfo_y() + (ventana.winfo_height() - 300) // 2
                modal.geometry(f"+{x}+{y}")

                frame = ttk.Frame(modal, padding=20)
                frame.pack(fill=tk.BOTH, expand=True)
                frame.columnconfigure(1, weight=1)

                # Cliente
                ttk.Label(frame, text="Cliente *").grid(row=0, column=0, sticky=tk.W, pady=8)
                cliente_var = tk.StringVar(value=cliente_original or "")
                ttk.Entry(frame, textvariable=cliente_var).grid(row=0, column=1, sticky="ew", pady=8)

                # Normal
                ttk.Label(frame, text="Precio Normal *").grid(row=1, column=0, sticky=tk.W, pady=8)
                normal_var = tk.StringVar(value=str(normal))
                normal_entry = ttk.Entry(frame, textvariable=normal_var)
                normal_entry.grid(row=1, column=1, sticky="ew", pady=8)

                # Láser
                ttk.Label(frame, text="Precio Láser *").grid(row=2, column=0, sticky=tk.W, pady=8)
                laser_var = tk.StringVar(value=str(laser))
                laser_entry = ttk.Entry(frame, textvariable=laser_var)
                laser_entry.grid(row=2, column=1, sticky="ew", pady=8)

                # Auto +2
                def auto_laser(*args):
                    try:
                        n = float(normal_var.get() or 0)
                        if not laser_var.get() or float(laser_var.get()) == n + 2:
                            laser_var.set(f"{n + 2:.2f}")
                    except:
                        pass
                normal_var.trace('w', auto_laser)

                def guardar():
                    cliente = cliente_var.get().strip()
                    if not cliente or not normal_var.get():
                        messagebox.showerror("Error", "Cliente y Precio Normal obligatorios")
                        return
                    try:
                        normal = float(normal_var.get())
                        laser = float(laser_var.get())
                    except:
                        messagebox.showerror("Error", "Precios deben ser números")
                        return

                    self.clientes[cliente] = {'normal': normal, 'laser': laser}
                    if es_edicion and cliente_original != cliente:
                        self.clientes.pop(cliente_original, None)
                    self.guardar_datos()
                    modal.destroy()
                    actualizar()

                btns = ttk.Frame(frame)
                btns.grid(row=3, column=0, columnspan=2, pady=20)
                ttk.Button(btns, text="Guardar", command=guardar).pack(side=tk.LEFT, padx=5)
                ttk.Button(btns, text="Cancelar", command=modal.destroy).pack(side=tk.LEFT, padx=5)

            def eliminar_precio(cliente):
                if messagebox.askyesno("Eliminar", f"¿Eliminar precio de '{cliente}'?"):
                    self.clientes.pop(cliente, None)
                    self.guardar_datos()
                    actualizar()

            # Botones principales
            btn_frame = ttk.Frame(ventana)
            btn_frame.pack(pady=10)
            ttk.Button(btn_frame, text="Nuevo Precio", command=editar_precio).pack(side=tk.LEFT, padx=5)
            ttk.Button(btn_frame, text="Cerrar", command=ventana.destroy).pack(side=tk.LEFT, padx=5)

            # Cargar datos
            actualizar()
    
    def actualizar_tabla(self):
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        
        filtro = self.filtro_estado.get()
        termino_busqueda = self.busqueda_var.get().lower()
        
        proyectos_filtrados = self.proyectos if filtro == "Todos" else [
            p for p in self.proyectos if p.estado == filtro
        ]
        
        # Filtro de búsqueda por texto
        proyectos_filtrados = [
            p for p in proyectos_filtrados
            if termino_busqueda in p.cliente.lower() or 
               termino_busqueda in p.proyecto.lower() or
               termino_busqueda == ""
        ]
        
        # Filtro por fechas
        fecha_desde_str = self.fecha_desde_var.get().strip()
        fecha_hasta_str = self.fecha_hasta_var.get().strip()
        
        if fecha_desde_str or fecha_hasta_str:
            try:
                if fecha_desde_str:
                    fecha_desde = datetime.strptime(fecha_desde_str, "%d/%m/%Y")
                else:
                    fecha_desde = datetime(2000, 1, 1)
                
                if fecha_hasta_str:
                    fecha_hasta = datetime.strptime(fecha_hasta_str, "%d/%m/%Y")
                    fecha_hasta = fecha_hasta.replace(hour=23, minute=59, second=59)
                else:
                    fecha_hasta = datetime(2100, 12, 31)
                
                proyectos_filtrados = [
                    p for p in proyectos_filtrados
                    if fecha_desde <= p.fecha_inicio_diseno <= fecha_hasta
                ]
            except ValueError:
                self.mostrar_mensaje_estado("⚠️ Formato de fecha inválido. Use DD/MM/AAAA")
        
        for p in proyectos_filtrados:
            monto = p.calcular_monto_total()
            
            self.tabla.insert("", tk.END, values=(
                p.id,
                p.fecha_inicio_diseno.strftime("%d/%m/%Y"),
                p.cliente, 
                p.proyecto, 
                p.tela, 
                f"{p.ancho}m", 
                f"{p.metraje_total}m" if p.metraje_total else "N/A",
                "Si" if p.laser else "No",
                f"S/ {p.precio_por_metro:.2f}",
                f"S/ {monto:.2f}",
                p.estado,
                "Sí" if p.es_reposicion else "No",
                p.maquina_impresion if p.maquina_impresion else "N/A"
            ), tags=(p.estado,))
        
        self.tabla.tag_configure("Diseño", background="#1a3a52")
        self.tabla.tag_configure("Enviado a Impresión", background="#4a3520")
        self.tabla.tag_configure("Finalizado", background="#1a3a1a")
        
        total = len(self.proyectos)
        diseno = len([p for p in self.proyectos if p.estado == "Diseño"])
        impresion = len([p for p in self.proyectos if p.estado == "Enviado a Impresión"])
        finalizados = len([p for p in self.proyectos if p.estado == "Finalizado"])
        
        self.label_total.config(text=f"Total: {total}")
        self.label_diseno.config(text=f"En Diseño: {diseno}")
        self.label_impresion.config(text=f"En Impresión: {impresion}")
        self.label_finalizados.config(text=f"Finalizados: {finalizados}")
    
    def guardar_datos(self):
        datos = {
            'proyectos': [p.to_dict() for p in self.proyectos],
            'clientes': self.clientes
        }
        with open(self.archivo_datos, 'w', encoding='utf-8') as f:
            json.dump(datos, f, ensure_ascii=False, indent=2)
    
    def cargar_datos(self):
        if os.path.exists(self.archivo_datos):
            try:
                with open(self.archivo_datos, 'r', encoding='utf-8') as f:
                    datos = json.load(f)
                    self.proyectos = [Proyecto.from_dict(p) for p in datos.get('proyectos', [])]
                    self.clientes = datos.get('clientes', {})
            except Exception as e:
                print(f"Error al cargar datos: {e}")
                self.proyectos = []
                self.clientes = {}


if __name__ == "__main__":
    root = tk.Tk()
    app = GestorDisenos(root)
    root.mainloop()
     