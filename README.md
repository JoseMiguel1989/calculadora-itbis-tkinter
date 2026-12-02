# Calculadora de ITBIS - República Dominicana (V4.3)

## Descripción

Aplicación de escritorio desarrollada en Python con Tkinter para calcular el ITBIS (18 %) y los descuentos aplicables a múltiples productos.

La versión 4.3 incorpora la exportación de facturas a documentos PDF directamente desde la interfaz gráfica mediante ReportLab. Los documentos incluyen un diseño profesional, identificación de la factura, fecha de generación, detalle de productos, resumen de importes y una nota informativa sobre su validez fiscal.

La exportación PDF admite documentos multipágina, ajuste dinámico del tamaño de fuente para importes monetarios, protección contra sobrescritura de archivos existentes y manejo de errores durante la generación y publicación de documentos.

La versión 4.2 incorporó la edición de facturas guardadas directamente desde la interfaz gráfica. Permite modificar, agregar y eliminar productos, recalcular automáticamente los importes y guardar los cambios de forma segura mediante archivos temporales.

También se mantienen las confirmaciones de guardado, la protección contra la pérdida accidental de cambios sin guardar y las validaciones adicionales de los nombres de productos.

Se mantienen las mejoras visuales, de usabilidad y productividad introducidas en la versión 4.1, incluyendo el formulario optimizado, la navegación mediante el teclado, los valores predeterminados, las tablas con colores alternos y las barras de desplazamiento.

La aplicación permite registrar, consultar, buscar, editar y eliminar facturas, además de exportar información en formatos CSV y PDF.

El proyecto reutiliza la lógica de cálculo, validación y gestión de archivos desarrollada en las versiones anteriores.

La versión 4.3 cuenta con 100 pruebas automatizadas superadas satisfactoriamente, incluyendo 17 pruebas específicas para la exportación PDF.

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

#### Exportación CSV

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

#### Exportación PDF (V4.3)

- Exportación individual de facturas a documentos PDF mediante ReportLab.
- Exportación directamente desde la pantalla de facturas guardadas.
- Selección del nombre y ubicación del documento mediante un cuadro de diálogo.
- Diseño profesional en formato A4.
- Identificación de la factura y fecha de generación.
- Tabla de productos con encabezados y colores alternos.
- Resumen de subtotal, descuentos, base imponible, ITBIS y total a pagar.
- Recálculo de los importes a partir de los productos de la factura original.
- Conservación de la precisión decimal de los precios unitarios.
- Ajuste dinámico del tamaño de fuente para valores numéricos.
- Generación automática de documentos multipágina.
- Repetición de los encabezados de la tabla en páginas adicionales.
- Protección del bloque de resumen y pie de página.
- Protección contra sobrescritura de archivos existentes.
- Generación segura mediante archivos temporales.
- Sincronización del archivo antes de su publicación definitiva.
- Manejo de errores de permisos, generación, sincronización y publicación.
- Limpieza de archivos temporales después de la exportación.
- Conservación de las facturas originales en formato TXT.
- Identificación del documento como documento de cálculo sin validez fiscal.

## Tecnologías utilizadas

### Lenguaje de programación

- Python 3.

### Interfaz gráfica

- Tkinter.
- tkinter.ttk.

### Bibliotecas y módulos estándar

- decimal: cálculos monetarios de precisión decimal.
- os: operaciones del sistema de archivos.
- csv: generación de archivos CSV.
- tempfile: gestión de archivos y directorios temporales.
- pathlib: gestión de rutas de archivos.
- datetime: gestión de fechas.
- xml.sax.saxutils: escape de caracteres especiales.

### Bibliotecas externas

- ReportLab: generación, diseño y maquetación de documentos PDF.

### Pruebas automatizadas

- unittest: desarrollo y ejecución de pruebas automatizadas.
- unittest.mock: simulación de errores y operaciones del sistema.

### Control de versiones

- Git.
- GitHub.

## Estructura del proyecto

```text
calculadora_itbis_v4/
│
├── interfaz.py
├── main.py
├── calculos.py
├── validaciones.py
├── archivos.py
├── exportacion_pdf.py
├── requirements.txt
├── README.md
├── .gitignore
│
└── tests/
    ├── test_archivos.py
    ├── test_calculos.py
    ├── test_validaciones.py
    └── test_exportacion_pdf.py
```

### Descripción de los archivos principales

- `interfaz.py`: interfaz gráfica de escritorio desarrollada con Tkinter.
- `main.py`: versión de consola de la calculadora.
- `calculos.py`: lógica de cálculos monetarios, descuentos e ITBIS.
- `validaciones.py`: validación de datos de entrada.
- `archivos.py`: gestión, lectura, escritura y exportación CSV de facturas.
- `exportacion_pdf.py`: generación y exportación de documentos PDF mediante ReportLab.
- `requirements.txt`: dependencias externas del proyecto.
- `README.md`: documentación del proyecto.
- `.gitignore`: exclusión de archivos locales del control de versiones.
- `tests/`: pruebas automatizadas del proyecto.

Las facturas TXT y la carpeta `exportaciones/` se generan localmente durante el uso de la aplicación y se excluyen del control de versiones mediante `.gitignore`.

Los documentos y archivos utilizados durante las pruebas manuales de exportación PDF se almacenan en la carpeta `pruebas_pdf_v43/`, también excluida del control de versiones.

## Requisitos

- Windows 10 u 11.
- Python 3 instalado.
- Tkinter disponible en la instalación de Python.
- pip para la instalación de dependencias externas.
- ReportLab para la generación de documentos PDF.
- Terminal o editor de código compatible con Python.
- Git (opcional, para clonar el repositorio).

Las dependencias externas se encuentran definidas en el archivo `requirements.txt`.

## Instalación y ejecución

### 1. Clonar el repositorio

```bash
git clone https://github.com/JoseMiguel1989/calculadora-itbis-tkinter.git
```

### 2. Acceder a la carpeta del proyecto

```bash
cd calculadora-itbis-tkinter
```

### 3. Instalar las dependencias

```bash
python -m pip install -r requirements.txt
```

### 4. Ejecutar la aplicación gráfica

```bash
python interfaz.py
```

### Ejecución alternativa en consola

El proyecto conserva la versión de consola, que puede ejecutarse mediante:

```bash
python main.py
```

## Navegación de la aplicación

La interfaz cuenta con un panel lateral con las siguientes opciones:

1. **Inicio:** pantalla principal de la aplicación.
2. **Nueva factura:** permite registrar productos y generar una factura.
3. **Facturas guardadas:** permite consultar, editar, eliminar y exportar a PDF las facturas almacenadas.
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

## Exportación PDF

La versión 4.3 permite exportar facturas guardadas a documentos PDF mediante la biblioteca ReportLab, directamente desde la interfaz gráfica.

### Procedimiento de exportación

1. Acceder a la sección **Facturas guardadas**.
2. Seleccionar la factura que se desea exportar.
3. Presionar el botón **Exportar PDF**.
4. Seleccionar el nombre y la ubicación del documento.
5. Guardar el archivo PDF.
6. Verificar el mensaje de confirmación de la exportación.

### Características del documento

- Diseño profesional en formato A4.
- Identificación de la factura.
- Fecha de generación del documento.
- Tabla con el detalle de los productos.
- Encabezados y colores alternos en las filas.
- Importes expresados en pesos dominicanos (RD$).
- Conservación de la precisión decimal de los precios unitarios.
- Resumen de subtotal, descuentos, base imponible, ITBIS y total a pagar.
- Ajuste dinámico del tamaño de fuente de los valores numéricos.
- Generación automática de documentos multipágina.
- Repetición de los encabezados de la tabla en páginas adicionales.
- Protección del bloque de resumen y pie de página.

### Seguridad e integridad de los archivos

- Validación de la estructura de la factura original.
- Recálculo de los importes a partir del detalle de los productos.
- Validación de la ruta de destino.
- Protección contra sobrescritura de archivos existentes.
- Generación del documento mediante un archivo temporal.
- Sincronización del archivo antes de su publicación definitiva.
- Manejo de errores durante la generación y publicación del PDF.
- Limpieza de archivos temporales, siempre que el sistema de archivos lo permita.
- Conservación de las facturas originales en formato TXT.

### Validez fiscal

Los documentos PDF generados por la aplicación tienen fines informativos, educativos y de cálculo.

No constituyen comprobantes fiscales autorizados.

Cada documento incluye la siguiente nota:

**Documento de cálculo - Sin validez fiscal.**

## Ejecución de pruebas automatizadas

Para ejecutar las pruebas de forma aislada y proteger las facturas existentes, utilizar el siguiente comando desde PowerShell, ubicado en la carpeta del proyecto:

```powershell
python -c "import os, sys, tempfile, unittest; proyecto = os.getcwd(); sys.path.insert(0, proyecto); temporal = tempfile.TemporaryDirectory(); os.chdir(temporal.name); resultado = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover(os.path.join(proyecto, 'tests'))); os.chdir(proyecto); temporal.cleanup(); sys.exit(0 if resultado.wasSuccessful() else 1)"
```

La ejecución en un directorio temporal evita que las pruebas sobrescriban o eliminen las facturas almacenadas en la carpeta del proyecto.

La versión 4.3 cuenta con 100 pruebas automatizadas:

- 70 pruebas heredadas de la versión 4.1.
- 5 pruebas de guardado seguro de facturas editadas.
- 8 pruebas de validación de nombres de productos.
- 17 nuevas pruebas de generación y exportación de documentos PDF.

Las pruebas verifican los cálculos, las validaciones, la gestión de archivos, la generación y lectura de facturas, el guardado seguro y la exportación individual y consolidada a CSV.

### Pruebas específicas de exportación PDF

Las nuevas pruebas verifican:

- Preparación de los datos de las facturas.
- Exactitud de los cálculos monetarios.
- Generación correcta de documentos PDF.
- Verificación de la firma y el marcador final del archivo PDF.
- Manejo de facturas inexistentes, inválidas o con errores de codificación.
- Validación de las rutas de destino.
- Protección contra sobrescritura de archivos existentes.
- Manejo de errores de permisos.
- Manejo de errores de sincronización.
- Manejo de errores de maquetación.
- Protección frente a conflictos durante la publicación del archivo.
- Limpieza de archivos temporales.
- Generación de documentos multipágina con 50 productos.

Para ejecutar únicamente las pruebas de exportación PDF:

```powershell
python -m unittest tests.test_exportacion_pdf -v
```

Estas pruebas utilizan directorios temporales independientes para proteger las facturas existentes.

### Resultado general

Las 100 pruebas automatizadas fueron superadas correctamente, sin errores ni fallos.

La interfaz gráfica y el diseño de los documentos PDF se verifican adicionalmente mediante pruebas manuales de funcionamiento.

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
- Manejo de archivos TXT, CSV y PDF.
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
- Gestión de dependencias externas mediante pip y requirements.txt.
- Generación de documentos PDF mediante ReportLab.
- Diseño y maquetación de documentos profesionales.
- Personalización de estilos, tablas, colores y tipografías.
- Generación de documentos multipágina.
- Ajuste dinámico del tamaño de fuente.
- Conservación de la precisión decimal en documentos PDF.
- Gestión de rutas de archivos mediante pathlib.
- Escape de caracteres especiales en documentos.
- Sincronización de archivos mediante os.fsync.
- Publicación segura de archivos sin sobrescritura.
- Manejo de conflictos durante la publicación de documentos.
- Pruebas automatizadas de generación y exportación PDF.
- Simulación de errores de permisos, sincronización y maquetación.
- Pruebas manuales de diseño y presentación de documentos.
- Pruebas de regresión para conservar las funcionalidades existentes.

## Estado del proyecto

**Versión 4.3** - Incorporación de la generación y exportación de facturas a documentos PDF desde la interfaz gráfica desarrollada con Tkinter, mediante la biblioteca ReportLab.

Esta versión permite generar documentos PDF con diseño profesional, identificación de la factura, fecha de generación, detalle de productos y resumen de importes.

Se incorpora la generación automática de documentos multipágina, la repetición de encabezados de tablas, el ajuste dinámico del tamaño de fuente y la conservación de la precisión decimal de los precios unitarios.

También se incorporan mecanismos de generación segura mediante archivos temporales, sincronización de archivos, protección contra sobrescritura y manejo de errores durante la generación y publicación de documentos PDF.

Se mejora el manejo de errores de codificación durante la lectura de facturas TXT.

Se mantienen las funcionalidades de edición de facturas, guardado seguro y validación de nombres de productos incorporadas en la versión 4.2.

Asimismo, se conservan las mejoras visuales, de usabilidad y productividad de la versión 4.1, junto con las funcionalidades de cálculo, gestión de archivos y exportación CSV desarrolladas en las versiones anteriores.

### Resultados de las pruebas

- Pruebas automatizadas ejecutadas: 100.
- Pruebas superadas: 100.
- Pruebas heredadas de la versión 4.2: 83.
- Nuevas pruebas de exportación PDF: 17.
- Errores y fallos: 0.
- Porcentaje de pruebas superadas: 100 %.
- Pruebas manuales de la interfaz gráfica: satisfactorias.
- Generación de documentos PDF: verificada.
- Generación de documentos multipágina: verificada.
- Conservación de la precisión decimal: verificada.
- Ajuste dinámico del tamaño de fuente: verificado.
- Protección contra sobrescritura de archivos PDF: verificada.
- Manejo de errores simulados de exportación: verificado.
- Limpieza de archivos temporales en los escenarios probados: verificada.
- Guardado seguro de facturas TXT: verificado.
- Validación de nombres de productos: verificada.
- Compatibilidad verificada en Windows.

La aplicación conserva su finalidad educativa y de cálculo. Los documentos PDF generados no tienen validez fiscal.

## Autor

Proyecto personal de aprendizaje y desarrollo con Python.