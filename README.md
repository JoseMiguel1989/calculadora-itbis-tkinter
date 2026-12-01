# Calculadora de ITBIS - República Dominicana (V4.2)

## Descripción

Aplicación de escritorio desarrollada en Python con Tkinter para calcular el ITBIS (18 %) y los descuentos aplicables a múltiples productos.

La versión 4.2 incorpora la edición de facturas guardadas directamente desde la interfaz gráfica. Permite modificar, agregar y eliminar productos, recalcular automáticamente los importes y guardar los cambios de forma segura mediante archivos temporales.

También incorpora confirmaciones de guardado, protección contra la pérdida accidental de cambios sin guardar y validaciones adicionales de los nombres de productos.

Se mantienen las mejoras visuales, de usabilidad y productividad introducidas en la versión 4.1, incluyendo el formulario optimizado, la navegación mediante el teclado, los valores predeterminados, las tablas con colores alternos y las barras de desplazamiento.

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
- Edición de facturas guardadas desde la interfaz gráfica.
- Recuperación de los productos de una factura existente.
- Modificación, incorporación y eliminación de productos.
- Recálculo automático de los importes durante la edición.
- Guardado seguro de los cambios mediante archivos temporales.
- Confirmación previa al guardar los cambios.
- Advertencia al cancelar una edición con cambios sin guardar.
- Protección contra la eliminación del único producto de una factura.
- Búsqueda de facturas por número o nombre.
- Eliminación de facturas con confirmación previa.

### Edición de facturas

- Selección de una factura guardada para su edición.
- Recuperación automática de los productos registrados.
- Ventana independiente para gestionar los productos.
- Modificación del nombre, precio, cantidad y descuento.
- Incorporación de nuevos productos.
- Eliminación de productos con confirmación previa.
- Actualización automática de la cantidad de productos.
- Recálculo automático del subtotal, descuento, base imponible, ITBIS y total.
- Detección de cambios pendientes de guardar.
- Confirmación antes de guardar las modificaciones.
- Guardado mediante un archivo temporal y reemplazo del archivo original.
- Cancelación de la edición sin modificar la factura original.
- Advertencia al cerrar la ventana con cambios sin guardar.

El mecanismo de guardado seguro reduce el riesgo de pérdida de información ante errores durante la escritura del archivo.

### Cálculos y validaciones

- Validación de precios, cantidades y descuentos.
- Validación centralizada de los nombres de productos.
- Rechazo de nombres vacíos o compuestos únicamente por espacios.
- Rechazo de nombres con saltos de línea.
- Rechazo de encabezados reservados para proteger la estructura de las facturas TXT.
- Validación del tipo de dato del nombre del producto.
- Validaciones consistentes durante el registro y la edición de productos.
- Manejo de valores monetarios mediante `Decimal`.
- Redondeo a dos decimales con `ROUND_HALF_UP`.
- Aplicación del descuento antes del cálculo del ITBIS.
- Manejo de errores durante las operaciones con archivos.

### Exportación de información

- Exportación individual de facturas a archivos CSV.
- Generación de un reporte consolidado con los productos de todas las facturas válidas.
- Compatibilidad con Microsoft Excel mediante codificación UTF-8 con BOM.
- Creación automática de la carpeta `exportaciones/`.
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
- tempfile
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
├── .gitignore
│
└── tests/
    ├── test_archivos.py
    ├── test_calculos.py
    └── test_validaciones.py
```

Las facturas TXT y la carpeta `exportaciones/` se generan localmente durante el uso de la aplicación y se excluyen del control de versiones mediante `.gitignore`.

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
3. **Facturas guardadas:** permite consultar, editar y eliminar las facturas almacenadas.
4. **Buscar factura:** permite localizar facturas por número o nombre.
5. **Exportar CSV:** permite exportar una factura individual o generar un reporte consolidado.
6. **Configuración:** sección reservada para futuras opciones de configuración de la aplicación (pendiente de implementación).

## Gestión y almacenamiento de facturas

Las facturas se guardan en formato TXT con nombres consecutivos, por ejemplo:

- `factura_1.txt`
- `factura_2.txt`
- `factura_3.txt`

La aplicación permite consultar, visualizar, editar y eliminar las facturas guardadas.

Durante la edición, los cambios se mantienen en memoria hasta que el usuario confirma su guardado.

El guardado de una factura editada utiliza un archivo temporal y reemplaza el archivo original únicamente después de completar correctamente la escritura.

Si ocurre un error durante la escritura o el reemplazo del archivo, se conserva la factura original.

El usuario puede cancelar la edición sin guardar las modificaciones realizadas.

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

Para ejecutar las pruebas de forma aislada y proteger las facturas existentes, utilizar el siguiente comando desde PowerShell, ubicado en la carpeta del proyecto:

```powershell
python -c "import os, sys, tempfile, unittest; proyecto = os.getcwd(); sys.path.insert(0, proyecto); temporal = tempfile.TemporaryDirectory(); os.chdir(temporal.name); resultado = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover(os.path.join(proyecto, 'tests'))); os.chdir(proyecto); temporal.cleanup(); sys.exit(0 if resultado.wasSuccessful() else 1)"
```

La ejecución en un directorio temporal evita que las pruebas sobrescriban o eliminen las facturas almacenadas en la carpeta del proyecto.

La versión 4.2 cuenta con 83 pruebas automatizadas:

- 70 pruebas heredadas de la versión 4.1.
- 5 nuevas pruebas de guardado seguro de facturas editadas.
- 8 nuevas pruebas de validación de nombres de productos.

Las pruebas verifican los cálculos, las validaciones, la gestión de archivos, la generación y lectura de facturas, el guardado seguro y la exportación individual y consolidada a CSV.

Las 83 pruebas automatizadas fueron superadas correctamente, sin errores ni fallos.

La interfaz gráfica se verifica adicionalmente mediante pruebas manuales de funcionamiento.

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
- Simulación de errores mediante `unittest.mock`.
- Desarrollo guiado por pruebas (TDD).
- Ejecución de pruebas en entornos aislados.
- Gestión de archivos temporales mediante `tempfile`.
- Escritura segura y reemplazo de archivos.
- Gestión de cambios pendientes de guardar.
- Reutilización y centralización de funciones de validación.
- Organización de proyectos.
- Control de versiones con Git.
- Gestión de ramas de desarrollo.

## Estado del proyecto

**Versión 4.2** - Incorporación de la edición de facturas guardadas desde la interfaz gráfica desarrollada con Tkinter.

Esta versión permite recuperar, modificar, agregar y eliminar productos de facturas existentes, con actualización automática de los importes.

También incorpora un mecanismo de guardado seguro mediante archivos temporales, confirmación de cambios y advertencias al cancelar una edición con modificaciones pendientes.

Se incorporan validaciones centralizadas de los nombres de productos para proteger la estructura de las facturas TXT.

Se mantienen las mejoras visuales, de usabilidad y productividad de la versión 4.1, así como las funcionalidades de cálculo, gestión de archivos y exportación CSV desarrolladas en las versiones anteriores.

### Resultados de las pruebas

- Pruebas automatizadas ejecutadas: 83.
- Pruebas superadas: 83.
- Nuevas pruebas incorporadas: 13.
- Errores y fallos: 0.
- Pruebas manuales de la interfaz gráfica: satisfactorias.
- Guardado seguro de facturas: verificado.
- Validación de nombres de productos: verificada.
- Compatibilidad verificada en Windows.

## Autor

Proyecto personal de aprendizaje y desarrollo con Python.