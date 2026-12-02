import os
import csv
import tempfile
from decimal import Decimal
from datetime import datetime

from calculos import calcular_producto

def listar_facturas():
    facturas = []

    for nombre_archivo in os.listdir("."):
        if nombre_archivo.startswith("factura_") and nombre_archivo.endswith(".txt"):
            numero = nombre_archivo[len("factura_"):-len(".txt")]

            if numero.isdigit() and os.path.isfile(nombre_archivo):
                facturas.append(nombre_archivo)

    facturas.sort(
        key=lambda nombre: int(
            nombre[len("factura_"):-len(".txt")]
        )
    )
    return facturas

def leer_factura(nombre_archivo):
    try:
        with open(nombre_archivo, "r", encoding="utf-8") as archivo:
            contenido = archivo.read()

        return contenido

    except (OSError, UnicodeDecodeError):
        return None

def leer_productos_factura(nombre_archivo):
    contenido = leer_factura(nombre_archivo)

    if contenido is None:
        return None

    if contenido.count("DETALLE DE PRODUCTOS") != 1:
        return None

    if contenido.count("RESUMEN DE FACTURA") != 1:
        return None

    if contenido.index("RESUMEN DE FACTURA") < contenido.index("DETALLE DE PRODUCTOS"):
        return None

    lineas_contenido = contenido.rstrip().splitlines()

    if not lineas_contenido or lineas_contenido[-1].strip() != "=" * 40:
        return None

    seccion_encabezado = contenido.split("DETALLE DE PRODUCTOS", 1)[0]

    lineas_encabezado = [
        linea.strip()
        for linea in seccion_encabezado.splitlines()
        if linea.strip()
    ]

    if any(
        linea != "FACTURA DE ITBIS" and set(linea) != {"="}
        for linea in lineas_encabezado
    ):
        return None

    seccion_productos = contenido.split("DETALLE DE PRODUCTOS", 1)[1]
    seccion_productos = seccion_productos.split("RESUMEN DE FACTURA", 1)[0]

    productos = []

    bloques_productos = seccion_productos.split("\nProducto:")

    for bloque in bloques_productos[1:]:
        lineas = [
            linea for linea in bloque.splitlines()
            if linea.strip()
        ]

        if len(lineas) < 4:
            return None

        nombre = lineas[0].strip()

        if not nombre:
            return None

        if not lineas[1].strip().startswith("Precio unitario:"):
            return None

        if not lineas[2].strip().startswith("Cantidad:"):
            return None

        if not lineas[3].strip().startswith("Descuento:"):
            return None

        if any(
            linea.strip().startswith("Descuento:")
            for linea in lineas[4:]
        ):
            return None

        if any(
            set(linea.strip()) != {"="}
            for linea in lineas[4:]
        ):
            return None

        try:
            precio = Decimal(lineas[1].split("RD$", 1)[1].strip())
            cantidad = int(lineas[2].split(":", 1)[1].strip())
            descuento = Decimal(lineas[3].split(":", 1)[1].replace("%", "").strip())

        except (ValueError, IndexError, ArithmeticError):
            return None

        if not precio.is_finite():
            return None

        if not descuento.is_finite():
            return None

        if precio <= 0:
            return None

        if cantidad <= 0:
            return None

        if descuento < 0 or descuento > 100:
            return None

        producto = {
            "nombre": nombre,
            "precio": precio,
            "cantidad": cantidad,
            "descuento": descuento
        }

        productos.append(producto)

    if not productos:
        return None

    return productos

def eliminar_factura(nombre_archivo):
    try:
        if os.path.isfile(nombre_archivo):
            os.remove(nombre_archivo)
            return True

        return False

    except OSError:
        return False

def obtener_nombre_factura():
    numero = 1

    while os.path.exists(f"factura_{numero}.txt"):
        numero += 1

    return f"factura_{numero}.txt"

def generar_texto_factura(resultado):
    texto = """
========================================
       FACTURA DE ITBIS
========================================

DETALLE DE PRODUCTOS
----------------------------------------
"""

    for producto in resultado["productos"]:
        texto += f"""
Producto: {producto["nombre"]}
Precio unitario: RD$ {producto["precio"]}
Cantidad: {producto["cantidad"]}
Descuento: {producto["descuento"]}%
"""

    texto += f"""
========================================
RESUMEN DE FACTURA
========================================

Subtotal:       RD$ {resultado["subtotal"]}
Descuento:      RD$ {resultado["descuento"]}
Base imponible: RD$ {resultado["base_imponible"]}
ITBIS (18%):    RD$ {resultado["itbis"]}

TOTAL:          RD$ {resultado["total"]}
========================================
"""
    return texto


def guardar_factura(texto, nombre_archivo):
    try:
        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        return True

    except OSError:
        return False

def guardar_factura_editada(texto, nombre_archivo):

    archivo_temporal = None

    try:
        ruta_original = os.path.abspath(nombre_archivo)

        if not os.path.isfile(ruta_original):
            return False

        directorio = os.path.dirname(ruta_original)

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=directorio,
            prefix=".factura_",
            suffix=".tmp",
            delete=False
        ) as archivo:

            archivo_temporal = archivo.name

            archivo.write(texto)
            archivo.flush()
            os.fsync(archivo.fileno())

        os.replace(archivo_temporal, ruta_original)

        return True

    except (OSError, UnicodeError):
        return False

    finally:
        if archivo_temporal is not None:
            try:
                if os.path.exists(archivo_temporal):
                    os.remove(archivo_temporal)
            except OSError:
                pass

def buscar_factura(termino):
    facturas = listar_facturas()
    resultados = []

    termino = termino.strip().lower()

    for nombre_archivo in facturas:
        if termino in nombre_archivo.lower():
            resultados.append(nombre_archivo)

    return resultados

def obtener_detalles_factura(nombre_archivo):
    try:
        if not os.path.isfile(nombre_archivo):
            return None

        detalles = {
            "nombre": nombre_archivo,
            "tamano": os.path.getsize(nombre_archivo),
            "fecha_modificacion": datetime.fromtimestamp(
                os.path.getmtime(nombre_archivo)
            )
        }

        return detalles

    except OSError:
        return None

def exportar_factura_csv(nombre_archivo, carpeta_destino="exportaciones"):
    productos = leer_productos_factura(nombre_archivo)

    if productos is None:
        return None

    columnas = [
        "factura",
        "producto",
        "precio_unitario",
        "cantidad",
        "descuento",
        "subtotal",
        "descuento_rd",
        "base_imponible",
        "itbis",
        "total"
    ]

    try:
        os.makedirs(carpeta_destino, exist_ok=True)

        nombre_csv = os.path.splitext(
            os.path.basename(nombre_archivo)
        )[0] + ".csv"

        ruta_csv = os.path.join(carpeta_destino, nombre_csv)

        with open(
            ruta_csv,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as archivo:

            escritor = csv.DictWriter(
                archivo,
                fieldnames=columnas
            )

            escritor.writeheader()

            for producto in productos:
                calculos = calcular_producto(producto)

                escritor.writerow({
                    "factura": os.path.basename(nombre_archivo),
                    "producto": producto["nombre"],
                    "precio_unitario": f'{producto["precio"]:.2f}',
                    "cantidad": producto["cantidad"],
                    "descuento": str(producto["descuento"]),
                    "subtotal": f'{calculos["subtotal"]:.2f}',
                    "descuento_rd": f'{calculos["descuento"]:.2f}',
                    "base_imponible": f'{calculos["base_imponible"]:.2f}',
                    "itbis": f'{calculos["itbis"]:.2f}',
                    "total": f'{calculos["total"]:.2f}'
                })

        return ruta_csv

    except (OSError, csv.Error):
        return None

def exportar_reporte_csv(carpeta_destino="exportaciones"):
    columnas = [
        "factura",
        "producto",
        "precio_unitario",
        "cantidad",
        "descuento",
        "subtotal",
        "descuento_rd",
        "base_imponible",
        "itbis",
        "total"
    ]

    filas = []

    for nombre_archivo in listar_facturas():
        productos = leer_productos_factura(nombre_archivo)

        if productos is None:
            continue

        for producto in productos:
            calculos = calcular_producto(producto)

            filas.append({
                "factura": os.path.basename(nombre_archivo),
                "producto": producto["nombre"],
                "precio_unitario": f'{producto["precio"]:.2f}',
                "cantidad": producto["cantidad"],
                "descuento": str(producto["descuento"]),
                "subtotal": f'{calculos["subtotal"]:.2f}',
                "descuento_rd": f'{calculos["descuento"]:.2f}',
                "base_imponible": f'{calculos["base_imponible"]:.2f}',
                "itbis": f'{calculos["itbis"]:.2f}',
                "total": f'{calculos["total"]:.2f}'
            })

    if not filas:
        return None

    try:
        os.makedirs(carpeta_destino, exist_ok=True)

        ruta_csv = os.path.join(
            carpeta_destino,
            "reporte_facturas.csv"
        )

        with open(
            ruta_csv,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as archivo:

            escritor = csv.DictWriter(
                archivo,
                fieldnames=columnas
            )

            escritor.writeheader()
            escritor.writerows(filas)

        return ruta_csv

    except (OSError, csv.Error):
        return None
