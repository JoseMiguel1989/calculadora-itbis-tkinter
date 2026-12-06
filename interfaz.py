import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from decimal import Decimal, InvalidOperation
from pathlib import Path

from calculos import calcular_producto
from exportacion_pdf import exportar_factura_pdf
from validaciones import validar_nombre_producto
from configuracion import (
    cargar_configuracion,
    guardar_configuracion,
    restaurar_configuracion,
    validar_datos_negocio,
    validar_preferencias_pdf,
    validar_preferencias_exportacion,
    validar_preferencias_generales
)
from archivos import (
    generar_texto_factura,
    guardar_factura,
    guardar_factura_editada,
    obtener_nombre_factura,
    listar_facturas,
    leer_factura,
    leer_productos_factura,
    obtener_detalles_factura,
    buscar_factura,
    eliminar_factura,
    exportar_factura_csv,
    exportar_reporte_csv
)

# ==============================
# CONFIGURACIÓN DE LA APLICACIÓN
# ==============================

COLOR_FONDO = "#F3F5F8"
COLOR_LATERAL = "#172B4D"
COLOR_LATERAL_HOVER = "#263F61"
COLOR_PRIMARIO = "#2563EB"
COLOR_TEXTO = "#1E293B"
COLOR_SECUNDARIO = "#64748B"
COLOR_BLANCO = "#FFFFFF"


class CalculadoraITBIS:

    def __init__(self, root):
        self.root = root

        self.productos = []

        # ESTADO DE LA PANTALLA DE CONFIGURACION
        self.configuracion_activa = False
        self.campos_configuracion = {}

        self.root.title("Calculadora de ITBIS - V4.4")
        self.root.geometry("1100x700")
        self.root.minsize(900, 600)
        self.root.configure(bg=COLOR_FONDO)

        # CARGA DE CONFIGURACION
        self.configuracion, advertencia = cargar_configuracion()

        self.configurar_estilos()
        self.crear_interfaz()
        self.mostrar_inicio()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.cerrar_aplicacion
        )

        if advertencia:
            messagebox.showwarning(
                "Configuración",
                advertencia,
                parent=self.root
            )
    def configurar_estilos(self):
        estilo = ttk.Style()

        estilo.theme_use("clam")

        estilo.configure(
            "Tarjeta.TFrame",
            background=COLOR_BLANCO
        )

        estilo.configure(
            "Titulo.TLabel",
            background=COLOR_FONDO,
            foreground=COLOR_TEXTO,
            font=("Segoe UI", 22, "bold")
        )

        estilo.configure(
            "Descripcion.TLabel",
            background=COLOR_FONDO,
            foreground=COLOR_SECUNDARIO,
            font=("Segoe UI", 10)
        )

        estilo.configure(
            "TarjetaTitulo.TLabel",
            background=COLOR_BLANCO,
            foreground=COLOR_TEXTO,
            font=("Segoe UI", 13, "bold")
        )

        estilo.configure(
            "TarjetaTexto.TLabel",
            background=COLOR_BLANCO,
            foreground=COLOR_SECUNDARIO,
            font=("Segoe UI", 9)
        )


        # BOTÓN PRINCIPAL
        estilo.configure(
            "Primario.TButton",
            background=COLOR_PRIMARIO,
            foreground=COLOR_BLANCO,
            font=("Segoe UI", 10, "bold"),
            padding=(14, 8),
            borderwidth=0,
            relief="flat"
        )

        estilo.map(
            "Primario.TButton",
            background=[
                ("active", "#1D4ED8"),
                ("pressed", "#1E40AF"),
                ("disabled", "#CBD5E1")
            ],
            foreground=[
                ("disabled", "#FFFFFF")
            ]
        )

        # BOTÓN SECUNDARIO
        estilo.configure(
            "Secundario.TButton",
            background="#E2E8F0",
            foreground=COLOR_TEXTO,
            font=("Segoe UI", 10),
            padding=(14, 8),
            borderwidth=0,
            relief="flat"
        )

        estilo.map(
            "Secundario.TButton",
            background=[
                ("active", "#CBD5E1"),
                ("pressed", "#94A3B8")
            ]
        )

        # BOTÓN DE PELIGRO
        estilo.configure(
            "Peligro.TButton",
            background="#DC2626",
            foreground=COLOR_BLANCO,
            font=("Segoe UI", 10, "bold"),
            padding=(14, 8),
            borderwidth=0,
            relief="flat"
        )

        estilo.map(
            "Peligro.TButton",
            background=[
                ("active", "#B91C1C"),
                ("pressed", "#991B1B")
            ]
        )

        # ESTILO DE TABLAS
        estilo.configure(
            "Treeview",
            background=COLOR_BLANCO,
            foreground=COLOR_TEXTO,
            rowheight=32,
            font=("Segoe UI", 10),
            fieldbackground=COLOR_BLANCO
        )

        estilo.configure(
            "Treeview.Heading",
            background=COLOR_LATERAL,
            foreground=COLOR_BLANCO,
            font=("Segoe UI", 10, "bold"),
            padding=(8, 10),
            relief="flat"
        )

        estilo.map(
            "Treeview",
            background=[
                ("selected", COLOR_PRIMARIO)
            ],
            foreground=[
                ("selected", COLOR_BLANCO)
            ]
        )

                # ESTILO DE CAMPOS DE ENTRADA
        estilo.configure(
            "TEntry",
            fieldbackground=COLOR_BLANCO,
            foreground=COLOR_TEXTO,
            padding=8,
            font=("Segoe UI", 10)
        )

        estilo.map(
            "TEntry",
            bordercolor=[
                ("focus", COLOR_PRIMARIO)
            ],
            lightcolor=[
                ("focus", COLOR_PRIMARIO)
            ],
            darkcolor=[
                ("focus", COLOR_PRIMARIO)
            ]
        )

        # ESTILO DE LISTA DESPLEGABLE
        estilo.configure(
            "TCombobox",
            fieldbackground=COLOR_BLANCO,
            background=COLOR_BLANCO,
            foreground=COLOR_TEXTO,
            padding=8,
            font=("Segoe UI", 10)
        )

        estilo.map(
            "TCombobox",
            fieldbackground=[
                ("readonly", COLOR_BLANCO)
            ],
            foreground=[
                ("readonly", COLOR_TEXTO)
            ]
        )

        # ESTILO DE ETIQUETAS DEL FORMULARIO
        estilo.configure(
            "Formulario.TLabel",
            background=COLOR_BLANCO,
            foreground=COLOR_TEXTO,
            font=("Segoe UI", 10, "bold")
        )

        # ESTILO DE CASILLAS DE CONFIGURACION
        estilo.configure(
            "Configuracion.TCheckbutton",
            background=COLOR_BLANCO,
            foreground=COLOR_TEXTO,
            font=("Segoe UI", 10),
            padding=4
        )

        estilo.map(
            "Configuracion.TCheckbutton",
            background=[
                ("active", COLOR_BLANCO),
                ("!active", COLOR_BLANCO)
            ]
        )


    def crear_interfaz(self):

        # CONTENEDOR PRINCIPAL
        self.contenedor = tk.Frame(
            self.root,
            bg=COLOR_FONDO
        )

        self.contenedor.pack(
            fill="both",
            expand=True
        )

        # PANEL LATERAL
        self.panel_lateral = tk.Frame(
            self.contenedor,
            bg=COLOR_LATERAL,
            width=230
        )

        self.panel_lateral.pack(
            side="left",
            fill="y"
        )

        self.panel_lateral.pack_propagate(False)

        self.crear_panel_lateral()

        # ÁREA PRINCIPAL
        self.area_principal = tk.Frame(
            self.contenedor,
            bg=COLOR_FONDO
        )

        self.area_principal.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.crear_encabezado()

        self.area_contenido = tk.Frame(
            self.area_principal,
            bg=COLOR_FONDO
        )

        self.area_contenido.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=25
        )

    def crear_panel_lateral(self):

        # IDENTIDAD DE LA APLICACIÓN
        encabezado = tk.Frame(
            self.panel_lateral,
            bg=COLOR_LATERAL
        )

        encabezado.pack(
            fill="x",
            padx=20,
            pady=(30, 35)
        )

        tk.Label(
            encabezado,
            text="▦",
            bg=COLOR_LATERAL,
            fg=COLOR_BLANCO,
            font=("Segoe UI", 28, "bold")
        ).pack(anchor="w")

        tk.Label(
            encabezado,
            text="CALCULADORA",
            bg=COLOR_LATERAL,
            fg=COLOR_BLANCO,
            font=("Segoe UI", 13, "bold")
        ).pack(anchor="w")

        tk.Label(
            encabezado,
            text="Sistema de gestión de ITBIS",
            bg=COLOR_LATERAL,
            fg="#B8C7DA",
            font=("Segoe UI", 8)
        ).pack(anchor="w", pady=(4, 0))

        # NAVEGACIÓN
        tk.Label(
            self.panel_lateral,
            text="MENÚ PRINCIPAL",
            bg=COLOR_LATERAL,
            fg="#9FB2CC",
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w", padx=20, pady=(0, 12))

        opciones = [
            ("⌂", "Inicio", self.mostrar_inicio),
            ("＋", "Nueva factura", self.mostrar_nueva_factura),
            ("▤", "Facturas guardadas", self.mostrar_facturas),
            ("⌕", "Buscar factura", self.mostrar_busqueda),
            ("▧", "Exportar CSV", self.mostrar_exportacion),
            ("⚙", "Configuración", self.mostrar_configuracion)
        ]

        for icono, texto, comando in opciones:
            self.crear_boton_menu(icono, texto, comando)

        # PIE DEL PANEL
        tk.Frame(
            self.panel_lateral,
            bg="#40536D",
            height=1
        ).pack(fill="x", padx=20, pady=(20, 12))

        tk.Label(
            self.panel_lateral,
            text="VERSIÓN 4.4",
            bg=COLOR_LATERAL,
            fg="#9FB2CC",
            font=("Segoe UI", 8)
        ).pack(anchor="w", padx=20)

    def navegar_seccion(self, comando):

        if not self.confirmar_salida_configuracion():
            return

        comando()

    def cerrar_aplicacion(self):

        if not self.confirmar_salida_configuracion():
            return

        self.root.destroy()

    def crear_boton_menu(self, icono, texto, comando):

        boton = tk.Button(
            self.panel_lateral,
            text=f"  {icono}    {texto}",
            command=lambda: self.navegar_seccion(comando),
            bg=COLOR_LATERAL,
            fg=COLOR_BLANCO,
            activebackground=COLOR_LATERAL_HOVER,
            activeforeground=COLOR_BLANCO,
            font=("Segoe UI", 10),
            anchor="w",
            relief="flat",
            bd=0,
            padx=15,
            pady=12,
            cursor="hand2"
        )

        boton.pack(
            fill="x",
            padx=10,
            pady=2
        )

        boton.bind(
            "<Enter>",
            lambda evento: boton.configure(
                bg=COLOR_LATERAL_HOVER
            )
        )

        boton.bind(
            "<Leave>",
            lambda evento: boton.configure(
                bg=COLOR_LATERAL
            )
        )

    def crear_encabezado(self):

        encabezado = tk.Frame(
            self.area_principal,
            bg=COLOR_BLANCO,
            height=65
        )

        encabezado.pack(fill="x")
        encabezado.pack_propagate(False)

        tk.Label(
            encabezado,
            text="Sistema de facturación",
            bg=COLOR_BLANCO,
            fg=COLOR_TEXTO,
            font=("Segoe UI", 11, "bold")
        ).pack(
            side="left",
            padx=30
        )

        tk.Label(
            encabezado,
            text="ITBIS 18%",
            bg=COLOR_BLANCO,
            fg=COLOR_PRIMARIO,
            font=("Segoe UI", 10, "bold")
        ).pack(
            side="right",
            padx=30
        )

    def limpiar_contenido(self):

        self.configuracion_activa = False
        self.campos_configuracion = {}

        for widget in self.area_contenido.winfo_children():
            widget.destroy()

    def mostrar_inicio(self):

        self.limpiar_contenido()

        # CONTENEDOR DESPLAZABLE
        ttk.Label(
            self.area_contenido,
            text="Bienvenido",
            style="Titulo.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            self.area_contenido,
            text="Administra tus facturas y cálculos de ITBIS.",
            style="Descripcion.TLabel"
        ).pack(anchor="w", pady=(5, 25))

        self.crear_tarjeta(
            "Nueva factura",
            "Registra productos, cantidades y descuentos.",
            "Crear una nueva factura"
        )

        self.crear_tarjeta(
            "Facturas guardadas",
            "Consulta y administra tus facturas.",
            "Gestionar facturas"
        )

        self.crear_tarjeta(
            "Exportación de datos",
            "Genera archivos CSV de tus facturas.",
            "Consultar exportaciones"
        )

    def crear_tarjeta(self, titulo, descripcion, accion):

        tarjeta = ttk.Frame(
            self.area_contenido,
            style="Tarjeta.TFrame",
            padding=20
        )

        tarjeta.pack(
            fill="x",
            pady=8
        )

        ttk.Label(
            tarjeta,
            text=titulo,
            style="TarjetaTitulo.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            tarjeta,
            text=descripcion,
            style="TarjetaTexto.TLabel"
        ).pack(anchor="w", pady=(7, 12))

        ttk.Button(
            tarjeta,
            text=accion,
            command=lambda: self.mostrar_mensaje(titulo)
        ).pack(anchor="w")

    def mostrar_mensaje(self, seccion):
        self.mostrar_seccion(
            seccion,
            "Esta funcionalidad se incorporará en una próxima etapa."
        )

    def mostrar_seccion(self, titulo, descripcion):

        self.limpiar_contenido()

        ttk.Label(
            self.area_contenido,
            text=titulo,
            style="Titulo.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            self.area_contenido,
            text=descripcion,
            style="Descripcion.TLabel"
        ).pack(anchor="w", pady=(8, 20))

    
    def mostrar_nueva_factura(self):

        self.limpiar_contenido()

        # CONTENEDOR DESPLAZABLE
        contenedor_scroll = tk.Canvas(
            self.area_contenido,
            bg=COLOR_FONDO,
            highlightthickness=0
        )
        contenedor_scroll.pack(
            side="left",
            fill="both",
            expand=True
        )

        barra_scroll = ttk.Scrollbar(
            self.area_contenido,
            orient="vertical",
            command=contenedor_scroll.yview
        )
        barra_scroll.pack(side="right", fill="y")

        contenedor_scroll.configure(
            yscrollcommand=barra_scroll.set
        )

        contenido_factura = ttk.Frame(contenedor_scroll)

        ventana_scroll = contenedor_scroll.create_window(
            (0, 0),
            window=contenido_factura,
            anchor="nw"
        )

        contenido_factura.bind(
            "<Configure>",
            lambda evento: contenedor_scroll.configure(
                scrollregion=contenedor_scroll.bbox("all")
            )
        )

        contenedor_scroll.bind(
            "<Configure>",
            lambda evento: contenedor_scroll.itemconfigure(
                ventana_scroll,
                width=evento.width
            )
        )

        ttk.Label(
            contenido_factura,
            text="Nueva factura",
            style="Titulo.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            contenido_factura,
            text="Registra los productos y calcula los importes de la factura.",
            style="Descripcion.TLabel"
        ).pack(anchor="w", pady=(5, 10))

        self.productos = []

        # FORMULARIO DE PRODUCTOS
        formulario = ttk.Frame(
            contenido_factura,
            style="Tarjeta.TFrame",
            padding=12
        )
        formulario.pack(fill="x", pady=(0, 10))

        campos = [
            ("Nombre del producto", "nombre"),
            ("Precio unitario (RD$)", "precio"),
            ("Cantidad", "cantidad"),
            ("Descuento (%)", "descuento")
        ]

        self.campos_producto = {}

        for columna, (titulo, clave) in enumerate(campos):
            contenedor = ttk.Frame(
                formulario,
                style="Tarjeta.TFrame"
            )
            contenedor.grid(
                row=0,
                column=columna,
                padx=5,
                sticky="ew"
            )

            ttk.Label(
                contenedor,
                text=titulo,
                style="Formulario.TLabel"
            ).pack(anchor="w", pady=(0, 5))

            entrada = ttk.Entry(contenedor, width=10)
            entrada.pack(fill="x")

            entrada.bind(
                "<Return>",
                lambda evento: self.agregar_producto()
            )

            self.campos_producto[clave] = entrada

        self.campos_producto["cantidad"].insert(0, "1")
        self.campos_producto["descuento"].insert(0, "0")
        self.campos_producto["nombre"].focus_set()

        # DISTRIBUCIÓN PROPORCIONAL DEL FORMULARIO
        formulario.columnconfigure(0, weight=4)
        formulario.columnconfigure(1, weight=2)
        formulario.columnconfigure(2, weight=1)
        formulario.columnconfigure(3, weight=1)

        ttk.Button(
            formulario,
            text="＋ Agregar producto",
            command=self.agregar_producto,
            style="Primario.TButton"
        ).grid(
            row=1,
            column=0,
            columnspan=4,
            sticky="e",
            padx=5,
            pady=(15, 0)
        )

        # TABLA DE PRODUCTOS
        tabla_frame = ttk.Frame(
            contenido_factura,
            style="Tarjeta.TFrame",
            padding=12
        )
        tabla_frame.pack(fill="x", expand=False, pady=(0, 8))

        ttk.Label(
            tabla_frame,
            text="Productos registrados",
            style="TarjetaTitulo.TLabel"
        ).pack(anchor="w", pady=(0, 10))

        columnas = (
            "nombre",
            "precio",
            "cantidad",
            "descuento",
            "subtotal",
            "itbis",
            "total"
        )

        # CONTENEDOR DE LA TABLA DE PRODUCTOS
        contenedor_tabla = ttk.Frame(
            tabla_frame,
            style="Tarjeta.TFrame"
        )

        contenedor_tabla.pack(fill="both", expand=True)

        self.tabla_productos = ttk.Treeview(
            contenedor_tabla,
            columns=columnas,
            show="headings",
            height=3
        )

        encabezados = {
            "nombre": "Producto",
            "precio": "Precio",
            "cantidad": "Cantidad",
            "descuento": "Desc. %",
            "subtotal": "Subtotal",
            "itbis": "ITBIS",
            "total": "Total"
        }

        anchos = {
            "nombre": 150,
            "precio": 95,
            "cantidad": 70,
            "descuento": 75,
            "subtotal": 100,
            "itbis": 90,
            "total": 100
        }

        for columna in columnas:
            self.tabla_productos.heading(
                columna,
                text=encabezados[columna]
            )

            self.tabla_productos.column(
                columna,
                width=anchos[columna],
                anchor="w" if columna == "nombre" else "e",
                stretch=True
            )

        self.tabla_productos.pack(
            side="left",
            fill="both",
            expand=True
        )

        # BARRA DE DESPLAZAMIENTO DE PRODUCTOS
        barra_productos = ttk.Scrollbar(
            contenedor_tabla,
            orient="vertical",
            command=self.tabla_productos.yview
        )

        barra_productos.pack(
            side="right",
            fill="y"
        )

        self.tabla_productos.configure(
            yscrollcommand=barra_productos.set
        )

        ttk.Button(
            tabla_frame,
            text="Quitar producto seleccionado",
            command=self.quitar_producto,
            style="Peligro.TButton"
        ).pack(anchor="e", pady=(10, 0))

        # RESUMEN DE FACTURA
        resumen = ttk.Frame(
            contenido_factura,
            style="Tarjeta.TFrame",
            padding=10
        )
        resumen.pack(fill="x")

        ttk.Label(
            resumen,
            text="Resumen de factura",
            style="TarjetaTitulo.TLabel"
        ).pack(anchor="w", pady=(0, 10))

        self.resumen_vars = {}

        conceptos = [
            ("subtotal", "Subtotal"),
            ("descuento", "Descuentos"),
            ("base", "Base imponible"),
            ("itbis", "ITBIS (18 %)"),
            ("total", "TOTAL A PAGAR")
        ]

        for clave, titulo in conceptos:

            if clave == "total":
                fila = tk.Frame(
                    resumen,
                    bg="#DBEAFE",
                    padx=12,
                    pady=10
                )
                fila.pack(fill="x", pady=(5, 2))

                color_texto = "#1E40AF"
                fuente = ("Segoe UI", 12, "bold")

            else:
                fila = ttk.Frame(
                    resumen,
                    style="Tarjeta.TFrame"
                )
                fila.pack(fill="x", pady=4)

                color_texto = COLOR_TEXTO
                fuente = ("Segoe UI", 10, "bold")

            tk.Label(
                fila,
                text=titulo,
                background="#DBEAFE" if clave == "total" else COLOR_BLANCO,
                foreground=color_texto,
                font=fuente
            ).pack(side="left")

            variable = tk.StringVar(value="RD$ 0.00")
            self.resumen_vars[clave] = variable

            tk.Label(
                fila,
                textvariable=variable,
                background="#DBEAFE" if clave == "total" else COLOR_BLANCO,
                foreground=color_texto,
                font=fuente
            ).pack(side="right")

        ttk.Button(
            resumen,
            text="Guardar factura",
            command=self.guardar_factura,
            style="Primario.TButton"
        ).pack(
            anchor="e",
            pady=(15, 0)
        )

    def agregar_producto(self):

        datos = {
            clave: entrada.get().strip()
            for clave, entrada in self.campos_producto.items()
        }

        nombre = datos["nombre"]

        if not validar_nombre_producto(nombre):
            messagebox.showerror(
                "Error",
                "Introduce un nombre de producto válido, "
                "sin saltos de línea ni encabezados reservados."
            )
            return

        try:
            precio = Decimal(
                datos["precio"].replace(",", ".")
            )

            cantidad = int(datos["cantidad"])

            descuento = Decimal(
                datos["descuento"].replace(",", ".")
            )

        except (InvalidOperation, ValueError):
            messagebox.showerror(
                "Validación",
                "Revisa el precio, la cantidad y el descuento."
            )
            return

        if not precio.is_finite() or precio <= 0:
            messagebox.showerror(
                "Validación",
                "El precio debe ser mayor que cero."
            )
            return

        if cantidad < 1:
            messagebox.showerror(
                "Validación",
                "La cantidad debe ser como mínimo 1."
            )
            return

        if not descuento.is_finite() or not Decimal("0") <= descuento <= Decimal("100"):
            messagebox.showerror(
                "Validación",
                "El descuento debe estar entre 0 y 100."
            )
            return

        producto = {
            "nombre": nombre,
            "precio": precio,
            "cantidad": cantidad,
            "descuento": descuento
        }

        self.productos.append(producto)

        self.actualizar_tabla_productos()

        for entrada in self.campos_producto.values():
            entrada.delete(0, tk.END)

        self.campos_producto["cantidad"].insert(0, "1")
        self.campos_producto["descuento"].insert(0, "0")

        self.campos_producto["nombre"].focus()

    def actualizar_tabla_productos(self):

        for elemento in self.tabla_productos.get_children():
            self.tabla_productos.delete(elemento)

        # COLORES ALTERNOS DE LAS FILAS
        self.tabla_productos.tag_configure(
            "fila_impar",
            background="#FFFFFF"
        )

        self.tabla_productos.tag_configure(
            "fila_par",
            background="#F1F5F9"
        )    

        subtotal_general = Decimal("0.00")
        descuento_general = Decimal("0.00")
        base_general = Decimal("0.00")
        itbis_general = Decimal("0.00")
        total_general = Decimal("0.00")

        for indice, producto in enumerate(self.productos):

            resultado = calcular_producto(producto)

            self.tabla_productos.insert(
                "",
                "end",
                iid=str(indice),
                values=(
                    resultado["nombre"],
                    f'{producto["precio"]:,.2f}',
                    producto["cantidad"],
                    f'{producto["descuento"]:,.2f}',
                    f'{resultado["subtotal"]:,.2f}',
                    f'{resultado["itbis"]:,.2f}',
                    f'{resultado["total"]:,.2f}'
                ),
                tags=(
                    "fila_impar" if indice % 2 == 0 else "fila_par",
                )
            )

            subtotal_general += resultado["subtotal"]
            descuento_general += resultado["descuento"]
            base_general += resultado["base_imponible"]
            itbis_general += resultado["itbis"]
            total_general += resultado["total"]

        totales = {
            "subtotal": subtotal_general,
            "descuento": descuento_general,
            "base": base_general,
            "itbis": itbis_general,
            "total": total_general
        }

        for clave, importe in totales.items():
            self.resumen_vars[clave].set(
                f"RD$ {importe:,.2f}"
            )

    def quitar_producto(self):

        seleccion = self.tabla_productos.selection()

        if not seleccion:
            messagebox.showwarning(
                "Productos",
                "Selecciona un producto de la tabla."
            )
            return

        indice = int(seleccion[0])

        self.productos.pop(indice)

        self.actualizar_tabla_productos()

    def guardar_factura(self):

        if not self.productos:
            messagebox.showwarning(
                "Factura",
                "Agrega al menos un producto antes de guardar."
            )
            return

        subtotal = Decimal("0.00")
        descuento = Decimal("0.00")
        base_imponible = Decimal("0.00")
        itbis = Decimal("0.00")
        total = Decimal("0.00")

        for producto in self.productos:
            resultado = calcular_producto(producto)

            subtotal += resultado["subtotal"]
            descuento += resultado["descuento"]
            base_imponible += resultado["base_imponible"]
            itbis += resultado["itbis"]
            total += resultado["total"]

        factura = {
            "nombre": "Factura de productos",
            "productos": self.productos,
            "subtotal": subtotal,
            "descuento": descuento,
            "base_imponible": base_imponible,
            "itbis": itbis,
            "total": total
        }

        texto = generar_texto_factura(factura)
        nombre_archivo = obtener_nombre_factura()

        if guardar_factura(texto, nombre_archivo):
            messagebox.showinfo(
                "Factura guardada",
                f"La factura se guardó correctamente como:\n{nombre_archivo}"
            )
        else:
            messagebox.showerror(
                "Error",
                "No fue posible guardar la factura."
            )    

    def ver_factura(self):

        seleccion = self.tabla_facturas.selection()

        if not seleccion:
            messagebox.showwarning(
                "Facturas",
                "Selecciona una factura de la tabla."
            )
            return

        valores = self.tabla_facturas.item(
            seleccion[0],
            "values"
        )

        nombre_archivo = valores[0]

        contenido = leer_factura(nombre_archivo)

        if contenido is None:
            messagebox.showerror(
                "Error",
                "No fue posible leer la factura."
            )
            return

        ventana = tk.Toplevel()
        ventana.title(f"Consultar factura - {nombre_archivo}")
        ventana.geometry("650x550")
        ventana.minsize(500, 400)

        texto = tk.Text(
            ventana,
            wrap="word",
            font=("Consolas", 10),
            padx=15,
            pady=15
        )

        texto.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        texto.insert("1.0", contenido)
        texto.config(state="disabled")

    def eliminar_factura_seleccionada(self):

        seleccion = self.tabla_facturas.selection()

        if not seleccion:
            messagebox.showwarning(
                "Facturas",
                "Selecciona una factura de la tabla."
            )
            return

        valores = self.tabla_facturas.item(
            seleccion[0],
            "values"
        )

        nombre_archivo = valores[0]

        confirmar = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Estás seguro de que deseas eliminar {nombre_archivo}?"
        )

        if not confirmar:
            return

        if eliminar_factura(nombre_archivo):

            messagebox.showinfo(
                "Factura eliminada",
                f"La factura {nombre_archivo} se eliminó correctamente."
            )

            self.actualizar_lista_facturas()

        else:

            messagebox.showerror(
                "Error",
                "No fue posible eliminar la factura."
            )    

    def mostrar_facturas(self):
        self.limpiar_contenido()

        titulo = ttk.Label(
            self.area_contenido,
            text="Facturas guardadas",
            style="Titulo.TLabel"
        )
        titulo.pack(anchor="w", pady=(0, 20))

        descripcion = ttk.Label(
            self.area_contenido,
            text="Consulta las facturas que has guardado."
        )
        descripcion.pack(anchor="w", pady=(0, 15))

        tabla_frame = ttk.Frame(self.area_contenido)
        tabla_frame.pack(fill="both", expand=True)

        self.tabla_facturas = ttk.Treeview(
            tabla_frame,
            columns=("factura", "fecha", "tamano"),
            show="headings",
            height=12
        )

        self.tabla_facturas.heading(
            "factura",
            text="Factura"
        )
        self.tabla_facturas.heading(
            "fecha",
            text="Fecha de modificación"
        )
        self.tabla_facturas.heading(
            "tamano",
            text="Tamaño"
        )

        self.tabla_facturas.column(
            "factura",
            width=180,
            anchor="w"
        )
        self.tabla_facturas.column(
            "fecha",
            width=200,
            anchor="center"
        )
        self.tabla_facturas.column(
            "tamano",
            width=120,
            anchor="center"
        )

        self.tabla_facturas.pack(fill="both", expand=True)
        self.actualizar_lista_facturas()

        botones_frame = ttk.Frame(self.area_contenido)
        botones_frame.pack(
            side="bottom",
            fill="x",
            pady=(10, 5),
            before=tabla_frame
        )

        ttk.Button(
            botones_frame,
            text="Ver factura",
            command=self.ver_factura,
            style="Secundario.TButton"
        ).pack(
            side="left",
            expand=True,
            fill="x",
            padx=3
        )

        ttk.Button(
            botones_frame,
            text="Editar factura",
            command=self.editar_factura_seleccionada,
            style="Primario.TButton"
        ).pack(
            side="left",
            expand=True,
            fill="x",
            padx=3
        )

        ttk.Button(
            botones_frame,
            text="Exportar PDF",
            command=self.exportar_factura_pdf_seleccionada,
            style="Primario.TButton"
        ).pack(
            side="left",
            expand=True,
            fill="x",
            padx=3
        )

        ttk.Button(
            botones_frame,
            text="Eliminar factura",
            command=self.eliminar_factura_seleccionada,
            style="Peligro.TButton"
        ).pack(
            side="left",
            expand=True,
            fill="x",
            padx=3
        )


    def exportar_factura_pdf_seleccionada(self):

        seleccion = self.tabla_facturas.selection()

        if not seleccion:
            messagebox.showwarning(
                "Exportar PDF",
                "Selecciona una factura para exportar."
            )
            return

        valores = self.tabla_facturas.item(
            seleccion[0],
            "values"
        )

        nombre_archivo = valores[0]

        ruta_destino = filedialog.asksaveasfilename(
            parent=self.root,
            title="Guardar factura en PDF",
            initialfile=f"{Path(nombre_archivo).stem}.pdf",
            defaultextension=".pdf",
            confirmoverwrite=False,
            filetypes=[
                ("Documentos PDF", "*.pdf")
            ]
        )

        if not ruta_destino:
            return

        if Path(ruta_destino).exists():
            messagebox.showwarning(
                "Archivo existente",
                "Ya existe un archivo con ese nombre.\n"
                "Selecciona un nombre diferente para evitar sobrescribirlo.",
                parent=self.root
            )
            return

        resultado = exportar_factura_pdf(
            nombre_archivo,
            ruta_destino,
            configuracion=self.configuracion
        )

        if not resultado:
            messagebox.showerror(
                "Error de exportación",
                "No fue posible generar el documento PDF.",
                parent=self.root
            )
            return

        messagebox.showinfo(
            "Exportación completada",
            f"El PDF se generó correctamente:\n{ruta_destino}",
            parent=self.root
        )

    def editar_factura_seleccionada(self):

        seleccion = self.tabla_facturas.selection()

        if not seleccion:
            messagebox.showwarning(
                "Editar factura",
                "Selecciona una factura para editar."
            )
            return

        valores = self.tabla_facturas.item(
            seleccion[0],
            "values"
        )

        nombre_archivo = valores[0]

        productos = leer_productos_factura(nombre_archivo)

        if productos is None:
            messagebox.showerror(
                "Editar factura",
                "No fue posible recuperar los productos de la factura."
            )
            return

        self.abrir_ventana_edicion(nombre_archivo, productos)

    def abrir_ventana_edicion(self, nombre_archivo, productos):

        productos_originales = [
            producto.copy() for producto in productos
        ]

        ventana = tk.Toplevel(self.root)
        ventana.title(f"Editar factura - {nombre_archivo}")
        ventana.geometry("950x650")
        ventana.minsize(800, 550)
        ventana.configure(bg=COLOR_FONDO)

        ventana.transient(self.root)
        ventana.grab_set()

        ttk.Label(
            ventana,
            text=f"Editar factura: {nombre_archivo}",
            style="Titulo.TLabel"
        ).pack(anchor="w", padx=25, pady=(20, 10))

        contador_productos = tk.StringVar(
            value=f"Productos en la factura: {len(productos)}"
        )

        subtotal_edicion = tk.StringVar(value="RD$ 0.00")
        descuento_edicion = tk.StringVar(value="RD$ 0.00")
        base_imponible_edicion = tk.StringVar(value="RD$ 0.00")
        itbis_edicion = tk.StringVar(value="RD$ 0.00")
        total_edicion = tk.StringVar(value="RD$ 0.00")

        ttk.Label(
            ventana,
            textvariable=contador_productos,
            style="Descripcion.TLabel"
        ).pack(anchor="w", padx=25, pady=(0, 15))

        tabla_frame = ttk.Frame(
            ventana,
            style="Tarjeta.TFrame",
            padding=15
        )

        tabla_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(0, 20)
        )

        columnas = (
            "nombre",
            "precio",
            "cantidad",
            "descuento"
        )

        tabla_edicion = ttk.Treeview(
            tabla_frame,
            columns=columnas,
            show="headings",
            height=4,
            selectmode="browse"
        )

        tabla_edicion.heading("nombre", text="Producto")
        tabla_edicion.heading("precio", text="Precio (RD$)")
        tabla_edicion.heading("cantidad", text="Cantidad")
        tabla_edicion.heading("descuento", text="Descuento (%)")

        tabla_edicion.column("nombre", width=280, anchor="w")
        tabla_edicion.column("precio", width=130, anchor="e")
        tabla_edicion.column("cantidad", width=100, anchor="center")
        tabla_edicion.column("descuento", width=130, anchor="e")

        tabla_edicion.pack(fill="both", expand=True)

        for indice, producto in enumerate(productos):

            tabla_edicion.insert(
                "",
                "end",
                iid=str(indice),
                values=(
                    producto["nombre"],
                    f'{producto["precio"]:,.2f}',
                    producto["cantidad"],
                    f'{producto["descuento"]:.2f}%'
                )
            )

        botones_edicion = ttk.Frame(ventana)

        def recalcular_totales_edicion():

            subtotal = Decimal("0.00")
            descuento = Decimal("0.00")
            base_imponible = Decimal("0.00")
            itbis = Decimal("0.00")
            total = Decimal("0.00")

            for producto in productos:

                resultado = calcular_producto(producto)

                subtotal += resultado["subtotal"]
                descuento += resultado["descuento"]
                base_imponible += resultado["base_imponible"]
                itbis += resultado["itbis"]
                total += resultado["total"]

            subtotal_edicion.set(f"RD$ {subtotal:,.2f}")
            descuento_edicion.set(f"RD$ {descuento:,.2f}")
            base_imponible_edicion.set(f"RD$ {base_imponible:,.2f}")
            itbis_edicion.set(f"RD$ {itbis:,.2f}")
            total_edicion.set(f"RD$ {total:,.2f}")

            return {
                "productos": productos,
                "subtotal": subtotal,
                "descuento": descuento,
                "base_imponible": base_imponible,
                "itbis": itbis,
                "total": total
            }

        recalcular_totales_edicion()

        def guardar_cambios_edicion():

            if productos == productos_originales:

                messagebox.showinfo(
                    "Editar factura",
                    "No hay cambios para guardar.",
                    parent=ventana
                )

                return

            confirmar = messagebox.askyesno(
                "Guardar cambios",
                f"¿Deseas guardar los cambios en {nombre_archivo}?",
                parent=ventana
            )

            if not confirmar:
                return

            resultado = recalcular_totales_edicion()

            texto = generar_texto_factura(resultado)

            if guardar_factura_editada(texto, nombre_archivo):

                messagebox.showinfo(
                    "Editar factura",
                    "Factura actualizada correctamente.",
                    parent=ventana
                )

                self.actualizar_lista_facturas()

                ventana.destroy()

            else:

                messagebox.showerror(
                    "Error",
                    "No fue posible guardar los cambios.",
                    parent=ventana
                )

        def cancelar_edicion():

            if productos != productos_originales:

                confirmar = messagebox.askyesno(
                    "Cancelar edición",
                    "Hay cambios sin guardar.\n"
                    "¿Deseas salir sin guardarlos?",
                    parent=ventana
                )

                if not confirmar:
                    return

            ventana.destroy()

        ventana.protocol(
            "WM_DELETE_WINDOW",
            cancelar_edicion
        )

        def modificar_producto():

            seleccion = tabla_edicion.selection()

            if not seleccion:
                messagebox.showwarning(
                    "Modificar producto",
                    "Selecciona un producto de la tabla.",
                    parent=ventana
                )
                return

            indice = int(seleccion[0])
            producto = productos[indice]

            ventana_producto = tk.Toplevel(ventana)
            ventana_producto.title("Modificar producto")
            ventana_producto.geometry("500x550")
            ventana_producto.minsize(450, 550)
            ventana_producto.configure(bg=COLOR_FONDO)

            ventana_producto.transient(ventana)
            ventana_producto.grab_set()

            ttk.Label(
                ventana_producto,
                text="Modificar producto",
                style="Titulo.TLabel"
            ).pack(anchor="w", padx=25, pady=(20, 10))

            ttk.Label(
                ventana_producto,
                text=producto["nombre"],
                style="Descripcion.TLabel"
            ).pack(anchor="w", padx=25, pady=(0, 15))

            formulario = ttk.Frame(
                ventana_producto,
                style="Tarjeta.TFrame",
                padding=15
            )

            formulario.pack(
                fill="x",
                padx=25,
                pady=(0, 15)
            )

            campos = [
                ("Nombre del producto", "nombre"),
                ("Precio unitario (RD$)", "precio"),
                ("Cantidad", "cantidad"),
                ("Descuento (%)", "descuento")
            ]

            entradas = {}

            for fila, (titulo, clave) in enumerate(campos):

                ttk.Label(
                    formulario,
                    text=titulo,
                    style="Formulario.TLabel"
                ).grid(
                    row=fila,
                    column=0,
                    sticky="w",
                    pady=8
                )

                entrada = ttk.Entry(formulario)

                entrada.grid(
                    row=fila,
                    column=1,
                    sticky="ew",
                    padx=(15, 0),
                    pady=8
                )

                entrada.insert(0, str(producto[clave]))

                entradas[clave] = entrada

            formulario.columnconfigure(1, weight=1)

            def aplicar_cambios():

                nombre = entradas["nombre"].get().strip()

                if not validar_nombre_producto(nombre):
                    messagebox.showerror(
                        "Error",
                        "Introduce un nombre de producto válido, "
                        "sin saltos de línea ni encabezados reservados.",
                        parent=ventana_producto
                    )
                    return

                try:
                    precio = Decimal(
                        entradas["precio"].get().strip().replace(",", ".")
                    )

                    cantidad = int(
                        entradas["cantidad"].get().strip()
                    )

                    descuento = Decimal(
                        entradas["descuento"].get().strip().replace(",", ".")
                    )

                except (InvalidOperation, ValueError):
                    messagebox.showerror(
                        "Validación",
                        "Revisa el precio, la cantidad y el descuento.",
                        parent=ventana_producto
                    )
                    return

                if not precio.is_finite() or precio <= 0:
                    messagebox.showerror(
                        "Validación",
                        "El precio debe ser mayor que cero.",
                        parent=ventana_producto
                    )
                    return

                if cantidad < 1:
                    messagebox.showerror(
                        "Validación",
                        "La cantidad debe ser como mínimo 1.",
                        parent=ventana_producto
                    )
                    return

                if not descuento.is_finite() or not Decimal("0") <= descuento <= Decimal("100"):
                    messagebox.showerror(
                        "Validación",
                        "El descuento debe estar entre 0 y 100.",
                        parent=ventana_producto
                    )
                    return

                productos[indice] = {
                    "nombre": nombre,
                    "precio": precio,
                    "cantidad": cantidad,
                    "descuento": descuento
                }

                tabla_edicion.item(
                    str(indice),
                    values=(
                        nombre,
                        f"{precio:,.2f}",
                        cantidad,
                        f"{descuento:.2f}%"
                    )
                )

                recalcular_totales_edicion()

                ventana_producto.destroy()
                ventana.grab_set()

            ttk.Button(
                ventana_producto,
                text="Aplicar cambios",
                style="Primario.TButton",
                command=aplicar_cambios
            ).pack(anchor="e", padx=25, pady=(0, 10))

            def cancelar_modificacion():

                ventana_producto.destroy()
                ventana.grab_set()

            ttk.Button(
                ventana_producto,
                text="Cancelar",
                style="Secundario.TButton",
                command=cancelar_modificacion
            ).pack(anchor="e", padx=25, pady=(0, 10))

            ventana_producto.protocol(
                "WM_DELETE_WINDOW",
                cancelar_modificacion
            )

        def agregar_producto_edicion():

            ventana_producto = tk.Toplevel(ventana)
            ventana_producto.title("Agregar producto")
            ventana_producto.geometry("500x550")
            ventana_producto.minsize(450, 550)
            ventana_producto.configure(bg=COLOR_FONDO)

            ventana_producto.transient(ventana)
            ventana_producto.grab_set()

            ttk.Label(
                ventana_producto,
                text="Agregar producto",
                style="Titulo.TLabel"
            ).pack(anchor="w", padx=25, pady=(20, 10))

            ttk.Label(
                ventana_producto,
                text="Introduce los datos del nuevo producto.",
                style="Descripcion.TLabel"
            ).pack(anchor="w", padx=25, pady=(0, 15))

            formulario = ttk.Frame(
                ventana_producto,
                style="Tarjeta.TFrame",
                padding=15
            )

            formulario.pack(
                fill="x",
                padx=25,
                pady=(0, 15)
            )

            campos = [
                ("Nombre del producto", "nombre"),
                ("Precio unitario (RD$)", "precio"),
                ("Cantidad", "cantidad"),
                ("Descuento (%)", "descuento")
            ]

            entradas = {}

            for fila, (titulo, clave) in enumerate(campos):

                ttk.Label(
                    formulario,
                    text=titulo,
                    style="Formulario.TLabel"
                ).grid(
                    row=fila,
                    column=0,
                    sticky="w",
                    pady=8
                )

                entrada = ttk.Entry(formulario)

                entrada.grid(
                    row=fila,
                    column=1,
                    sticky="ew",
                    padx=(15, 0),
                    pady=8
                )

                entradas[clave] = entrada

            formulario.columnconfigure(1, weight=1)

            entradas["cantidad"].insert(0, "1")
            entradas["descuento"].insert(0, "0")
            entradas["nombre"].focus_set()

            def guardar_nuevo_producto():

                nombre = entradas["nombre"].get().strip()

                if not validar_nombre_producto(nombre):
                    messagebox.showerror(
                        "Error",
                        "Introduce un nombre de producto válido, "
                        "sin saltos de línea ni encabezados reservados.",
                        parent=ventana_producto
                    )
                    return

                try:
                    precio = Decimal(
                        entradas["precio"].get().strip().replace(",", ".")
                    )

                    cantidad = int(
                        entradas["cantidad"].get().strip()
                    )

                    descuento = Decimal(
                        entradas["descuento"].get().strip().replace(",", ".")
                    )

                except (InvalidOperation, ValueError):
                    messagebox.showerror(
                        "Validación",
                        "Revisa el precio, la cantidad y el descuento.",
                        parent=ventana_producto
                    )
                    return

                if not precio.is_finite() or precio <= 0:
                    messagebox.showerror(
                        "Validación",
                        "El precio debe ser mayor que cero.",
                        parent=ventana_producto
                    )
                    return

                if cantidad < 1:
                    messagebox.showerror(
                        "Validación",
                        "La cantidad debe ser como mínimo 1.",
                        parent=ventana_producto
                    )
                    return

                if not descuento.is_finite() or not Decimal("0") <= descuento <= Decimal("100"):
                    messagebox.showerror(
                        "Validación",
                        "El descuento debe estar entre 0 y 100.",
                        parent=ventana_producto
                    )
                    return

                nuevo_producto = {
                    "nombre": nombre,
                    "precio": precio,
                    "cantidad": cantidad,
                    "descuento": descuento
                }

                productos.append(nuevo_producto)

                contador_productos.set(
                    f"Productos en la factura: {len(productos)}"
                )

                indice = len(productos) - 1

                tabla_edicion.insert(
                    "",
                    "end",
                    iid=str(indice),
                    values=(
                        nombre,
                        f"{precio:,.2f}",
                        cantidad,
                        f"{descuento:.2f}%"
                    )
                )

                recalcular_totales_edicion()

                cerrar_ventana()

            def cerrar_ventana():

                ventana_producto.destroy()
                ventana.grab_set()

            ventana_producto.protocol(
                "WM_DELETE_WINDOW",
                cerrar_ventana
            )

            ttk.Button(
                ventana_producto,
                text="Agregar producto",
                style="Primario.TButton",
                command=guardar_nuevo_producto
            ).pack(
                anchor="e",
                padx=25,
                pady=(0, 10)
            )

            ttk.Button(
                ventana_producto,
                text="Cancelar",
                style="Secundario.TButton",
                command=cerrar_ventana
            ).pack(
                anchor="e",
                padx=25,
                pady=(0, 10)
            )

        def eliminar_producto_edicion():

            seleccion = tabla_edicion.selection()

            if not seleccion:
                messagebox.showwarning(
                    "Eliminar producto",
                    "Selecciona un producto de la tabla.",
                    parent=ventana
                )
                return

            if len(productos) <= 1:
                messagebox.showwarning(
                    "Eliminar producto",
                    "La factura debe contener al menos un producto.",
                    parent=ventana
                )
                return

            indice = int(seleccion[0])

            producto = productos[indice]

            confirmar = messagebox.askyesno(
                "Eliminar producto",
                f"¿Deseas eliminar el producto '{producto['nombre']}'?",
                parent=ventana
            )

            if not confirmar:
                return

            productos.pop(indice)

            for elemento in tabla_edicion.get_children():
                tabla_edicion.delete(elemento)

            for indice, producto in enumerate(productos):

                tabla_edicion.insert(
                    "",
                    "end",
                    iid=str(indice),
                    values=(
                        producto["nombre"],
                        f'{producto["precio"]:,.2f}',
                        producto["cantidad"],
                        f'{producto["descuento"]:.2f}%'
                    )
                )

            contador_productos.set(
                f"Productos en la factura: {len(productos)}"
            )

            recalcular_totales_edicion()

        botones_edicion.pack(
            fill="x",
            padx=25,
            pady=(0, 20)
        )

        ttk.Button(
            botones_edicion,
            text="Modificar producto",
            style="Primario.TButton",
            command=modificar_producto
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            botones_edicion,
            text="Agregar producto",
            style="Secundario.TButton",
            command=agregar_producto_edicion
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            botones_edicion,
            text="Eliminar producto",
            style="Peligro.TButton",
            command=eliminar_producto_edicion
        ).pack(side="left")

        resumen_edicion = ttk.Frame(
            ventana,
            style="Tarjeta.TFrame",
            padding=15
        )

        resumen_edicion.pack(
            fill="x",
            padx=25,
            pady=(0, 15)
        )

        ttk.Label(
            resumen_edicion,
            text="Resumen de factura",
            style="TarjetaTitulo.TLabel"
        ).pack(
            anchor="w",
            pady=(0, 10)
        )

        filas_resumen = [
            ("Subtotal", subtotal_edicion),
            ("Descuentos", descuento_edicion),
            ("Base imponible", base_imponible_edicion),
            ("ITBIS (18 %)", itbis_edicion),
            ("TOTAL A PAGAR", total_edicion)
        ]

        for titulo, variable in filas_resumen:

            if titulo == "TOTAL A PAGAR":

                fila_total = tk.Frame(
                    resumen_edicion,
                    bg="#DBEAFE"
                )

                fila_total.pack(
                    fill="x",
                    pady=(8, 0)
                )

                tk.Label(
                    fila_total,
                    text=titulo,
                    bg="#DBEAFE",
                    fg="#1E40AF",
                    font=("Segoe UI", 12, "bold")
                ).pack(
                    side="left",
                    padx=10,
                    pady=5
                )

                tk.Label(
                    fila_total,
                    textvariable=variable,
                    bg="#DBEAFE",
                    fg="#1E40AF",
                    font=("Segoe UI", 12, "bold")
                ).pack(
                    side="right",
                    padx=10,
                    pady=5
                )

                continue

            fila = ttk.Frame(
                resumen_edicion,
                style="Tarjeta.TFrame"
            )

            fila.pack(
                fill="x",
                pady=3
            )

            ttk.Label(
                fila,
                text=titulo,
                style="TarjetaTexto.TLabel"
            ).pack(side="left")

            tk.Label(
                fila,
                textvariable=variable,
                bg=COLOR_BLANCO,
                fg=COLOR_TEXTO,
                font=("Segoe UI", 10, "bold"),
                anchor="e"
            ).pack(side="right")

        acciones_edicion = ttk.Frame(ventana)

        acciones_edicion.pack(
            fill="x",
            padx=25,
            pady=(0, 15)
        )

        ttk.Button(
            acciones_edicion,
            text="Guardar cambios",
            style="Primario.TButton",
            command=guardar_cambios_edicion
        ).pack(side="right")

        ttk.Button(
            acciones_edicion,
            text="Cancelar edición",
            style="Secundario.TButton",
            command=cancelar_edicion
        ).pack(side="right", padx=(0, 10))

    def actualizar_lista_facturas(self):

        # Limpiar la tabla
        for elemento in self.tabla_facturas.get_children():
            self.tabla_facturas.delete(elemento)

        # Obtener las facturas guardadas
        facturas = listar_facturas()

        # Recorrer las facturas
        for nombre_archivo in facturas:

            detalles = obtener_detalles_factura(nombre_archivo)

            if detalles is None:
                continue

            fecha = detalles["fecha_modificacion"].strftime(
                "%d/%m/%Y %H:%M"
            )

            tamano = f'{detalles["tamano"] / 1024:.2f} KB'

            self.tabla_facturas.insert(
                "",
                "end",
                values=(
                    detalles["nombre"],
                    fecha,
                    tamano
                )
            )    

    def mostrar_busqueda(self):
        self.limpiar_contenido()

        titulo = ttk.Label(
            self.area_contenido,
            text="Buscar factura",
            style="Titulo.TLabel"
        )
        titulo.pack(anchor="w", pady=(0, 20))

        descripcion = ttk.Label(
            self.area_contenido,
            text="Introduce el nombre o número de la factura."
        )
        descripcion.pack(anchor="w", pady=(0, 15))

        busqueda_frame = ttk.Frame(self.area_contenido)
        busqueda_frame.pack(fill="x", pady=(0, 20))

        self.entrada_busqueda = ttk.Entry(
            busqueda_frame,
            width=40
        )
        self.entrada_busqueda.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 10)
        )

        ttk.Button(
            busqueda_frame,
            text="Buscar",
            command=self.ejecutar_busqueda,
            style="Primario.TButton"
        ).pack(side="left")

        tabla_frame = ttk.Frame(self.area_contenido)
        tabla_frame.pack(fill="both", expand=True)

        self.tabla_facturas = ttk.Treeview(
            tabla_frame,
            columns=("factura",),
            show="headings",
            height=12
        )

        self.tabla_facturas.heading(
            "factura",
            text="Factura encontrada"
        )

        self.tabla_facturas.column(
            "factura",
            width=250,
            anchor="center"
        )

        self.tabla_facturas.pack(
            fill="both",
            expand=True
        )

        ttk.Button(
            self.area_contenido,
            text="Ver factura",
            command=self.ver_factura,
            style="Secundario.TButton"
        ).pack(
            anchor="e",
            pady=15
        )

    def ejecutar_busqueda(self):

        termino = self.entrada_busqueda.get().strip()

        if not termino:
            messagebox.showwarning(
                "Buscar factura",
                "Introduce el nombre o número de una factura."
            )
            return

        # Limpiar resultados anteriores
        for elemento in self.tabla_facturas.get_children():
            self.tabla_facturas.delete(elemento)

        resultados = buscar_factura(termino)

        if not resultados:
            messagebox.showinfo(
                "Búsqueda",
                "No se encontraron facturas con ese criterio."
            )
            return

        for nombre_archivo in resultados:
            self.tabla_facturas.insert(
                "",
                "end",
                values=(nombre_archivo,)
            )

    def mostrar_exportacion(self):
        self.limpiar_contenido()

        titulo = ttk.Label(
            self.area_contenido,
            text="Exportar archivos CSV",
            style="Titulo.TLabel"
        )
        titulo.pack(anchor="w", pady=(0, 20))

        descripcion = ttk.Label(
            self.area_contenido,
            text="Selecciona el tipo de exportación que deseas realizar."
        )
        descripcion.pack(anchor="w", pady=(0, 25))

        individual_frame = ttk.LabelFrame(
            self.area_contenido,
            text="Exportación individual",
            padding=20
        )
        individual_frame.pack(
            fill="x",
            pady=(0, 20)
        )

        ttk.Label(
            individual_frame,
            text="Exporta los productos de una factura específica."
        ).pack(anchor="w", pady=(0, 12))

        ttk.Button(
            individual_frame,
            text="Seleccionar factura y exportar",
            command=self.seleccionar_factura_csv,
            style="Primario.TButton"
        ).pack(anchor="w")

        reporte_frame = ttk.LabelFrame(
            self.area_contenido,
            text="Reporte consolidado",
            padding=20
        )
        reporte_frame.pack(fill="x")

        ttk.Label(
            reporte_frame,
            text="Exporta los productos de todas las facturas guardadas."
        ).pack(anchor="w", pady=(0, 12))

        ttk.Button(
            reporte_frame,
            text="Exportar todas las facturas",
            command=self.exportar_todas_facturas,
            style="Primario.TButton"
        ).pack(anchor="w")

    def seleccionar_factura_csv(self):

        facturas = listar_facturas()

        if not facturas:
            messagebox.showwarning(
                "Exportar CSV",
                "No hay facturas guardadas para exportar."
            )
            return

        ventana = tk.Toplevel(self.root)
        ventana.title("Seleccionar factura")
        ventana.geometry("400x300")
        ventana.resizable(False, False)

        ttk.Label(
            ventana,
            text="Selecciona la factura que deseas exportar:"
        ).pack(pady=15)

        lista = ttk.Combobox(
            ventana,
            values=facturas,
            state="readonly",
            width=30
        )
        lista.pack(pady=10)

        lista.current(0)

        def exportar():

            nombre_archivo = lista.get()

            ruta_csv = exportar_factura_csv(nombre_archivo)

            if ruta_csv is None:
                messagebox.showerror(
                    "Error",
                    "No fue posible exportar la factura.",
                    parent=ventana
                )
                return

            messagebox.showinfo(
                "Exportación completada",
                f"Factura exportada correctamente:\n{ruta_csv}",
                parent=ventana
            )

            ventana.destroy()

        ttk.Button(
            ventana,
            text="Exportar factura",
            command=exportar,
            style="Primario.TButton"
        ).pack(pady=20)

    def exportar_todas_facturas(self):

        ruta_csv = exportar_reporte_csv()

        if ruta_csv is None:
            messagebox.showwarning(
                "Exportar reporte",
                "No hay facturas disponibles o no fue posible generar el reporte."
            )
            return

        messagebox.showinfo(
            "Exportación completada",
            f"Reporte consolidado exportado correctamente:\n{ruta_csv}"
        )                

    def mostrar_configuracion(self):

        self.limpiar_contenido()

        self.configuracion_activa = True

        # CONTENEDOR DESPLAZABLE
        contenedor_scroll = tk.Canvas(
            self.area_contenido,
            bg=COLOR_FONDO,
            highlightthickness=0
        )

        barra_scroll = ttk.Scrollbar(
            self.area_contenido,
            orient="vertical",
            command=contenedor_scroll.yview
        )

        barra_scroll.pack(
            side="right",
            fill="y"
        )

        contenedor_scroll.pack(
            side="left",
            fill="both",
            expand=True
        )

        contenedor_scroll.configure(
            yscrollcommand=barra_scroll.set
        )

        contenido_configuracion = tk.Frame(
            contenedor_scroll,
            bg=COLOR_FONDO
        )

        ventana_scroll = contenedor_scroll.create_window(
            (0, 0),
            window=contenido_configuracion,
            anchor="nw"
        )

        contenido_configuracion.bind(
            "<Configure>",
            lambda evento: contenedor_scroll.configure(
                scrollregion=contenedor_scroll.bbox("all")
            )
        )

        contenedor_scroll.bind(
            "<Configure>",
            lambda evento: contenedor_scroll.itemconfigure(
                ventana_scroll,
                width=evento.width
            )
        )

        ttk.Label(
            contenido_configuracion,
            text="Configuración",
            style="Titulo.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            contenido_configuracion,
            text="Personaliza las preferencias del sistema.",
            style="Descripcion.TLabel"
        ).pack(anchor="w", pady=(5, 20))

        self.contenido_configuracion = contenido_configuracion
        self.campos_configuracion = {}

        # DATOS DEL NEGOCIO
        tarjeta_negocio = ttk.Frame(
            contenido_configuracion,
            style="Tarjeta.TFrame",
            padding=20
        )

        tarjeta_negocio.pack(
            fill="x",
            pady=(0, 15)
        )

        ttk.Label(
            tarjeta_negocio,
            text="Datos del negocio",
            style="TarjetaTitulo.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            tarjeta_negocio,
            text="Información comercial para las facturas PDF.",
            style="TarjetaTexto.TLabel"
        ).pack(anchor="w", pady=(5, 15))

        campos_negocio = [
            ("Nombre del negocio", "nombre"),
            ("RNC", "rnc"),
            ("Dirección", "direccion"),
            ("Teléfono", "telefono"),
            ("Correo electrónico", "correo")
        ]

        self.campos_configuracion["negocio"] = {}

        for etiqueta, clave in campos_negocio:

            ttk.Label(
                tarjeta_negocio,
                text=etiqueta,
                style="Formulario.TLabel"
            ).pack(anchor="w", pady=(0, 5))

            variable = tk.StringVar(
                master=self.root,
                value=self.configuracion["negocio"][clave]
            )

            entrada = ttk.Entry(
                tarjeta_negocio,
                textvariable=variable
            )

            entrada.pack(
                fill="x",
                pady=(0, 12)
            )

            self.campos_configuracion["negocio"][clave] = variable

        ttk.Label(
            tarjeta_negocio,
            text="Todos los campos son opcionales.",
            style="TarjetaTexto.TLabel"
        ).pack(anchor="w")

        # PREFERENCIAS PDF
        tarjeta_pdf = ttk.Frame(
            contenido_configuracion,
            style="Tarjeta.TFrame",
            padding=20
        )

        tarjeta_pdf.pack(
            fill="x",
            pady=(0, 15)
        )

        ttk.Label(
            tarjeta_pdf,
            text="Preferencias PDF",
            style="TarjetaTitulo.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            tarjeta_pdf,
            text="Personaliza la presentación de las facturas exportadas.",
            style="TarjetaTexto.TLabel"
        ).pack(anchor="w", pady=(5, 15))

        self.campos_configuracion["pdf"] = {}

        mostrar_datos = tk.BooleanVar(
            master=self.root,
            value=self.configuracion["pdf"]["mostrar_datos_negocio"]
        )

        ttk.Checkbutton(
            tarjeta_pdf,
            text="Mostrar datos del negocio en el PDF",
            variable=mostrar_datos,
            style="Configuracion.TCheckbutton"
        ).pack(anchor="w", pady=(0, 15))

        self.campos_configuracion["pdf"][
            "mostrar_datos_negocio"
        ] = mostrar_datos

        campos_pdf = [
            ("Título del documento", "titulo"),
            ("Mensaje de pie de página", "mensaje_pie")
        ]

        for etiqueta, clave in campos_pdf:

            ttk.Label(
                tarjeta_pdf,
                text=etiqueta,
                style="Formulario.TLabel"
            ).pack(anchor="w", pady=(0, 5))

            variable = tk.StringVar(
                master=self.root,
                value=self.configuracion["pdf"][clave]
            )

            ttk.Entry(
                tarjeta_pdf,
                textvariable=variable
            ).pack(fill="x", pady=(0, 12))

            self.campos_configuracion["pdf"][clave] = variable

        ttk.Label(
            tarjeta_pdf,
            text="El mensaje de pie de página es opcional.",
            style="TarjetaTexto.TLabel"
        ).pack(anchor="w")

        # PREFERENCIAS DE EXPORTACION
        tarjeta_exportacion = ttk.Frame(
            contenido_configuracion,
            style="Tarjeta.TFrame",
            padding=20
        )

        tarjeta_exportacion.pack(
            fill="x",
            pady=(0, 15)
        )

        ttk.Label(
            tarjeta_exportacion,
            text="Preferencias de exportación",
            style="TarjetaTitulo.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            tarjeta_exportacion,
            text="Configura las ubicaciones de los archivos exportados.",
            style="TarjetaTexto.TLabel"
        ).pack(anchor="w", pady=(5, 15))

        self.campos_configuracion["exportacion"] = {}

        campos_exportacion = [
            ("Carpeta de exportación PDF", "carpeta_pdf"),
            ("Carpeta de exportación CSV", "carpeta_csv")
        ]

        for etiqueta, clave in campos_exportacion:

            ttk.Label(
                tarjeta_exportacion,
                text=etiqueta,
                style="Formulario.TLabel"
            ).pack(anchor="w", pady=(0, 5))

            fila = ttk.Frame(
                tarjeta_exportacion,
                style="Tarjeta.TFrame"
            )

            fila.pack(fill="x", pady=(0, 12))

            variable = tk.StringVar(
                master=self.root,
                value=self.configuracion["exportacion"][clave]
            )

            ttk.Button(
                fila,
                text="Examinar",
                style="Secundario.TButton",
                command=lambda var=variable: (
                    self.seleccionar_carpeta_configuracion(var)
                )
            ).pack(side="right", padx=(10, 0))

            ttk.Entry(
                fila,
                textvariable=variable
            ).pack(side="left", fill="x", expand=True)

            self.campos_configuracion["exportacion"][clave] = variable

        abrir_pdf = tk.BooleanVar(
            master=self.root,
            value=self.configuracion["exportacion"][
                "abrir_pdf_automaticamente"
            ]
        )

        ttk.Checkbutton(
            tarjeta_exportacion,
            text="Abrir automáticamente el PDF después de exportarlo",
            variable=abrir_pdf,
            style="Configuracion.TCheckbutton"
        ).pack(anchor="w", pady=(5, 12))

        self.campos_configuracion["exportacion"][
            "abrir_pdf_automaticamente"
        ] = abrir_pdf

        ttk.Label(
            tarjeta_exportacion,
            text="La carpeta PDF puede dejarse vacía.",
            style="TarjetaTexto.TLabel"
        ).pack(anchor="w")

        # PREFERENCIAS GENERALES
        tarjeta_general = ttk.Frame(
            contenido_configuracion,
            style="Tarjeta.TFrame",
            padding=20
        )

        tarjeta_general.pack(
            fill="x",
            pady=(0, 15)
        )

        ttk.Label(
            tarjeta_general,
            text="Preferencias generales",
            style="TarjetaTitulo.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            tarjeta_general,
            text="Personaliza los valores iniciales de los nuevos productos.",
            style="TarjetaTexto.TLabel"
        ).pack(anchor="w", pady=(5, 15))

        self.campos_configuracion["general"] = {}

        fila_general = ttk.Frame(
            tarjeta_general,
            style="Tarjeta.TFrame"
        )

        fila_general.pack(fill="x", pady=(0, 12))

        campos_generales = [
            ("Cantidad inicial", "cantidad_inicial"),
            ("Descuento inicial (%)", "descuento_inicial")
        ]

        for columna, (etiqueta, clave) in enumerate(
            campos_generales
        ):

            contenedor = ttk.Frame(
                fila_general,
                style="Tarjeta.TFrame"
            )

            contenedor.grid(
                row=0,
                column=columna,
                sticky="ew",
                padx=(0, 10) if columna == 0 else (10, 0)
            )

            fila_general.columnconfigure(
                columna,
                weight=1,
                uniform="general"
            )

            ttk.Label(
                contenedor,
                text=etiqueta,
                style="Formulario.TLabel"
            ).pack(anchor="w", pady=(0, 5))

            variable = tk.StringVar(
                master=self.root,
                value=str(
                    self.configuracion["general"][clave]
                )
            )

            ttk.Entry(
                contenedor,
                textvariable=variable,
                width=10
            ).pack(fill="x")

            self.campos_configuracion["general"][clave] = variable

        ttk.Label(
            tarjeta_general,
            text="Cantidad mínima: 1. Descuento permitido: 0 a 100%.",
            style="TarjetaTexto.TLabel"
        ).pack(anchor="w")

        # ADMINISTRAR CONFIGURACION
        tarjeta_acciones = ttk.Frame(
            contenido_configuracion,
            style="Tarjeta.TFrame",
            padding=20
        )

        tarjeta_acciones.pack(
            fill="x",
            pady=(0, 20)
        )

        ttk.Label(
            tarjeta_acciones,
            text="Administrar configuración",
            style="TarjetaTitulo.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            tarjeta_acciones,
            text="Guarda tus preferencias o recupera los valores originales.",
            style="TarjetaTexto.TLabel"
        ).pack(anchor="w", pady=(5, 15))

        botones_configuracion = ttk.Frame(
            tarjeta_acciones,
            style="Tarjeta.TFrame"
        )

        botones_configuracion.pack(fill="x")

        ttk.Button(
            botones_configuracion,
            text="Guardar configuración",
            style="Primario.TButton",
            command=self.guardar_configuracion_interfaz
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            botones_configuracion,
            text="Restaurar valores predeterminados",
            style="Secundario.TButton",
            command=self.restaurar_configuracion_interfaz
        ).pack(side="left")

    def hay_cambios_configuracion(self):

        if not self.configuracion_activa:
            return False

        for seccion, campos in self.campos_configuracion.items():

            for clave, variable in campos.items():

                valor_actual = variable.get()
                valor_guardado = self.configuracion[seccion][clave]

                if isinstance(valor_actual, str):
                    valor_guardado = str(valor_guardado)

                if valor_actual != valor_guardado:
                    return True

        return False

    def confirmar_salida_configuracion(self):

        if not self.hay_cambios_configuracion():
            return True

        return messagebox.askyesno(
            "Cambios sin guardar",
            "Tienes cambios de configuración sin guardar.\n\n"
            "¿Deseas continuar y descartar los cambios?",
            parent=self.root,
            default=messagebox.NO
        )

    def recopilar_configuracion(self):

        campos = self.campos_configuracion

        try:
            cantidad = int(
                campos["general"]["cantidad_inicial"].get()
            )

        except ValueError:
            messagebox.showwarning(
                "Configuración",
                "La cantidad inicial debe ser un número entero.",
                parent=self.root
            )
            return None

        configuracion = {
            "version_esquema": self.configuracion["version_esquema"],

            "negocio": {
                clave: variable.get()
                for clave, variable in campos["negocio"].items()
            },

            "pdf": {
                clave: variable.get()
                for clave, variable in campos["pdf"].items()
            },

            "exportacion": {
                clave: variable.get()
                for clave, variable in campos["exportacion"].items()
            },

            "general": {
                "cantidad_inicial": cantidad,
                "descuento_inicial": campos["general"][
                    "descuento_inicial"
                ].get()
            }
        }

        validaciones = [
            (
                "Datos del negocio",
                validar_datos_negocio,
                "negocio"
            ),
            (
                "Preferencias PDF",
                validar_preferencias_pdf,
                "pdf"
            ),
            (
                "Preferencias de exportación",
                validar_preferencias_exportacion,
                "exportacion"
            ),
            (
                "Preferencias generales",
                validar_preferencias_generales,
                "general"
            )
        ]

        for titulo, validador, seccion in validaciones:

            if not validador(configuracion[seccion]):

                messagebox.showwarning(
                    "Configuración inválida",
                    f"Revisa los valores de la sección: {titulo}.",
                    parent=self.root
                )

                return None

        return configuracion

    def sincronizar_campos_configuracion(self):

        for seccion, campos in self.campos_configuracion.items():

            for clave, variable in campos.items():

                variable.set(
                    self.configuracion[seccion][clave]
                )

    def guardar_configuracion_interfaz(self):

        configuracion = self.recopilar_configuracion()

        if configuracion is None:
            return

        confirmar = messagebox.askyesno(
            "Guardar configuración",
            "¿Deseas guardar los cambios realizados?",
            parent=self.root
        )

        if not confirmar:
            return

        resultado, error = guardar_configuracion(
            configuracion
        )

        if not resultado:

            messagebox.showerror(
                "Error de configuración",
                error or "No fue posible guardar la configuración.",
                parent=self.root
            )

            return

        self.configuracion = configuracion

        self.sincronizar_campos_configuracion()

        messagebox.showinfo(
            "Configuración guardada",
            "Los cambios se guardaron correctamente.",
            parent=self.root
        )

    def restaurar_configuracion_interfaz(self):

        confirmar = messagebox.askyesno(
            "Restaurar configuración",
            "¿Deseas restaurar los valores predeterminados?\n\n"
            "Se perderán las preferencias personalizadas "
            "y los cambios sin guardar.",
            parent=self.root
        )

        if not confirmar:
            return

        resultado, configuracion, error = (
            restaurar_configuracion()
        )

        if not resultado:

            messagebox.showerror(
                "Error de configuración",
                error or "No fue posible restaurar la configuración.",
                parent=self.root
            )

            return

        self.configuracion = configuracion

        self.sincronizar_campos_configuracion()

        messagebox.showinfo(
            "Configuración restaurada",
            "Los valores predeterminados se restauraron correctamente.",
            parent=self.root
        )

    def seleccionar_carpeta_configuracion(self, variable):

        carpeta = filedialog.askdirectory(
            parent=self.root,
            title="Seleccionar carpeta de exportación",
            mustexist=True
        )

        if carpeta:
            variable.set(carpeta)



# ==============================
# INICIO DE LA APLICACIÓN
# ==============================

if __name__ == "__main__":

    ventana = tk.Tk()

    aplicacion = CalculadoraITBIS(ventana)

    ventana.mainloop()
