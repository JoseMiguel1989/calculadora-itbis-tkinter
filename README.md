# Calculadora de ITBIS - República Dominicana (V4.1)

## Descripción

Aplicación de escritorio desarrollada en Python con Tkinter para calcular el ITBIS (18 %) y los descuentos aplicables a múltiples productos.

La versión 4.1 incorpora mejoras visuales, de usabilidad y productividad sobre la interfaz gráfica desarrollada en la versión 4.0. Incluye un formulario optimizado, navegación mediante el teclado, valores predeterminados, tablas con colores alternos y barras de desplazamiento.

La aplicación permite registrar y gestionar facturas, consultar información guardada, buscar documentos y exportar datos en formato CSV.

El proyecto reutiliza la lógica de cálculo, validación y gestión de archivos desarrollada en las versiones anteriores.

## Características

### Interfaz gráfica

- Interfaz de escritorio desarrollada con Tkinter.
- Diseño moderno con estilos visuales de ttk.
- Panel lateral de navegación.
- Área principal para mostrar las diferentes secciones.
- Ventanas secundarias para consultar y seleccionar facturas.
- Botones con estilos diferenciados para acciones primarias, secundarias y de eliminación.
- Desplazamiento vertical en la pantalla de registro de facturas.
- Tabla de productos con colores alternos en las filas.
- Alineación de valores monetarios y numéricos.
- Barra de desplazamiento independiente en la tabla de productos.
- Resumen de factura con total a pagar destacado visualmente.
- Formulario con etiquetas personalizadas y distribución proporcional de los campos.

### Usabilidad y productividad

- Cantidad predeterminada de 1 unidad.
- Descuento predeterminado de 0 %.
- Restablecimiento automático de los campos después de registrar un producto.
- Posicionamiento automático del cursor en el nombre del producto.
- Navegación entre campos mediante la tecla Tab.
- Registro de productos mediante la tecla Enter.
- Validaciones disponibles tanto mediante el teclado como mediante el botón de registro.

### Gestión de facturas

- Registro de múltiples productos por factura.
- Cálculo de subtotales.
- Aplicación de descuentos entre 0 % y 100 %.
- Cálculo de la base imponible.
- Cálculo del ITBIS del 18 %.
- Generación de facturas detalladas.
- Guardado de facturas en archivos de texto (.txt).
- Asignación automática de nombres consecutivos.
- Listado de facturas guardadas.
- Consulta de facturas seleccionadas.
- Búsqueda de facturas por número o nombre.
- Eliminación de facturas con confirmación previa.

### Cálculos y validaciones

- Validación de precios, cantidades y descuentos.
- Manejo de valores monetarios mediante `Decimal`.
- Redondeo a dos decimales con `ROUND_HALF_UP`.
- Aplicación del descuento antes del cálculo del ITBIS.
- Manejo de errores durante las operaciones con archivos.

### Exportación de información

- Exportación individual de facturas a archivos CSV.
- Generación de un reporte consolidado con los productos de todas las facturas válidas.
- Compatibilidad con Microsoft Excel mediante codificación UTF-8 con BOM.
- Creación automática de la carpeta `
`exportaciones/`.
- Manejo de errores durante la generación y escritura de archivos CSV.
- Conservación de las facturas originales en formato TXT.

Los archivos CSV incluyen las siguientes columnas:

- factura
- producto
- precio_unitario
- cantidad
- descuento
- subtotal
- descuento_rd
- base_imponible
- itbis
- total

## Tecnologías utilizadas

- Python 3
- Tkinter
- tkinter.ttk
- Decimal
- os
- csv
- unittest
- unittest.mock
- Git y GitHub para el control de versiones.

## Estructura del proyecto

```text
calculadora_itbis_v4/
│
├── interfaz.py
├── main.py
├── calculos.py
├── validaciones.py
├── archivos.py
├── README.md
├── README_V3_9_respaldo.md
├── .gitignore
├── exportaciones/
│
└── tests/
    ├── test_archivos.py
    ├── test_calculos.py
    └── test_validaciones.py
```

## Requisitos

- Windows 10 u 11.
- Python 3 instalado.
- Tkinter disponible en la instalación de Python.
- Terminal o editor de código compatible con Python.

No requiere instalar bibliotecas externas adicionales.

## Instalación y ejecución

1. Clonar o descargar el repositorio.
2. Abrir la carpeta `calculadora_itbis_v4` en la terminal o en Visual Studio Code.
3. Ejecutar la aplicación gráfica:

```bash
python interfaz.py
```

## Navegación de la aplicación

La interfaz cuenta con un panel lateral con las siguientes opciones:

1. **Inicio:** pantalla principal de la aplicación.
2. **Nueva factura:** permite registrar productos y generar una factura.
3. **Facturas guardadas:** permite consultar las facturas almacenadas.
4. **Buscar factura:** permite localizar facturas por número o nombre.
5. **Exportar CSV:** permite exportar una factura individual o generar un reporte consolidado.
6. **Configuración:** sección de configuración de la aplicación.

## Gestión y almacenamiento de facturas

Las facturas se guardan en formato TXT con nombres consecutivos, por ejemplo:

- `factura_1.txt`
- `factura_2.txt`
- `factura_3.txt`

La aplicación permite consultar las facturas guardadas, visualizar su información y eliminarlas mediante una confirmación previa.

La exportación a CSV no modifica ni elimina las facturas originales en formato TXT.

## Exportación CSV

La sección **Exportar CSV** dispone de dos modalidades:

### Exportación individual

Permite seleccionar una factura guardada y generar un archivo CSV con el detalle de sus productos y los importes calculados.

### Reporte consolidado

Genera un único archivo CSV con los productos de todas las facturas válidas disponibles.

Los archivos se almacenan en la carpeta `exportaciones/`, que se crea automáticamente cuando es necesario.

La codificación UTF-8 con BOM facilita la apertura de los archivos mediante Microsoft Excel.

## Ejecución de pruebas automatizadas

Para ejecutar las pruebas:

```bash
python -m unittest discover -s tests -v
```

El proyecto cuenta actualmente con 70 pruebas automatizadas que verifican los cálculos, las validaciones, la gestión de archivos, la generación y lectura de facturas, y la exportación individual y consolidada a CSV, incluyendo el manejo de errores.

Las pruebas automatizadas cubren los módulos de cálculo, validación y gestión de archivos. La interfaz gráfica se verifica adicionalmente mediante pruebas manuales de funcionamiento.

## Ejemplo de funcionamiento

Producto: Cable HDMI

- Precio unitario: RD$250.75
- Cantidad: 2
- Descuento: 5 %

Resultado:

| Concepto | Importe |
|---|---:|
| Subtotal | RD$501.50 |
| Descuento | RD$25.08 |
| Base imponible | RD$476.42 |
| ITBIS (18 %) | RD$85.76 |
| Total | RD$562.18 |

## Objetivo de aprendizaje

Este proyecto forma parte de mi proceso de aprendizaje y práctica de programación con Python.

Su desarrollo permite trabajar con:

- Programación modular.
- Funciones y estructuras de control.
- Listas y diccionarios.
- Interfaces gráficas con Tkinter.
- Diseño y organización de ventanas.
- Validación de entradas.
- Manejo de archivos TXT y CSV.
- Lectura y escritura de archivos.
- Manejo de excepciones.
- Aritmética decimal con `Decimal`.
- Pruebas automatizadas con `unittest`.
- Organización de proyectos.
- Control de versiones con Git.

## Estado del proyecto

**Versión 4.1** - Optimización visual y funcional de la interfaz gráfica de escritorio desarrollada con Tkinter.

Esta versión incorpora mejoras en los estilos de botones, distribución de formularios, presentación de tablas, barras de desplazamiento y visualización del resumen de factura.

También incorpora mejoras de productividad mediante valores predeterminados, navegación con el teclado, registro de productos con la tecla Enter y posicionamiento automático del cursor.

Se mantiene la lógica de cálculo, validación, gestión de archivos y exportación CSV desarrollada en las versiones anteriores.

### Resultados de las pruebas

- Pruebas automatizadas ejecutadas: 70.
- Pruebas superadas: 70.
- Errores y fallos: 0.
- Pruebas manuales de la interfaz gráfica: satisfactorias.
- Compatibilidad verificada en Windows.

## Autor

Proyecto personal de aprendizaje y desarrollo con Python.