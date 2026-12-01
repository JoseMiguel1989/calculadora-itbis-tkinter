import os
import csv
import tempfile
import unittest
from unittest.mock import patch
from decimal import Decimal
from datetime import datetime
from archivos import (
    eliminar_factura,
    buscar_factura,
    obtener_detalles_factura,
    generar_texto_factura,
    guardar_factura,
    guardar_factura_editada,
    obtener_nombre_factura,
    listar_facturas,
    leer_productos_factura,
    exportar_reporte_csv,
    exportar_factura_csv
)

class TestEliminarFactura(unittest.TestCase):

    def setUp(self):
        self.nombre_archivo = "factura_prueba.txt"
        self.nombre_busqueda = "factura_2.txt"

        self.addCleanup(
            lambda: [
                os.remove(nombre)
                for nombre in (
                    self.nombre_archivo,
                    self.nombre_busqueda
                )
                if os.path.exists(nombre)
            ]
        )

        for nombre in (
            self.nombre_archivo,
            self.nombre_busqueda
        ):
            with open(nombre, "w", encoding="utf-8") as archivo:
                archivo.write("Factura de prueba")

    def test_eliminar_factura_inexistente(self):
        resultado = eliminar_factura("factura_inexistente.txt")

        self.assertFalse(resultado)

    def test_eliminar_factura_existente(self):
        resultado = eliminar_factura(self.nombre_archivo)

        self.assertTrue(resultado)
        self.assertFalse(os.path.exists(self.nombre_archivo))

    def test_buscar_factura_existente(self):
        resultado = buscar_factura("2")

        self.assertIn("factura_2.txt", resultado)

    def test_buscar_factura_inexistente(self):
        resultado = buscar_factura("99")

        self.assertEqual(resultado, [])

class TestObtenerDetallesFactura(unittest.TestCase):

    def setUp(self):
        self.nombre_archivo = "factura_detalles_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(self.nombre_archivo) and os.remove(self.nombre_archivo)
        )

        with open(self.nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write("Factura de prueba")

    def test_obtener_detalles_factura_existente(self):
        detalles = obtener_detalles_factura(self.nombre_archivo)

        self.assertIsNotNone(detalles)
        self.assertEqual(detalles["nombre"], self.nombre_archivo)
        self.assertEqual(detalles["tamano"], 17)
        self.assertIsInstance(detalles["fecha_modificacion"], datetime)

    def test_obtener_detalles_factura_inexistente(self):
        detalles = obtener_detalles_factura("factura_inexistente.txt")

        self.assertIsNone(detalles)

class TestGenerarTextoFactura(unittest.TestCase):

    def test_generar_texto_factura_con_productos(self):

        resultado = {
            "nombre": "Factura de productos",
            "productos": [
                {
                    "nombre": "Cable HDMI",
                    "precio": Decimal("250.75"),
                    "cantidad": 2,
                    "descuento": Decimal("5")
                }
            ],
            "subtotal": Decimal("501.50"),
            "descuento": Decimal("25.08"),
            "base_imponible": Decimal("476.42"),
            "itbis": Decimal("85.76"),
            "total": Decimal("562.18")
        }

        texto = generar_texto_factura(resultado)

        self.assertIn("Cable HDMI", texto)
        self.assertIn("250.75", texto)
        self.assertIn("Cantidad: 2", texto)
        self.assertIn("Descuento: 5%", texto)
        self.assertIn("562.18", texto)

class TestGuardarFactura(unittest.TestCase):

    def test_guardar_factura_exitosa(self):
        nombre_archivo = "factura_prueba_v37.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = "Factura de prueba V3.7"

        resultado = guardar_factura(texto, nombre_archivo)

        self.assertTrue(resultado)

        with open(nombre_archivo, "r", encoding="utf-8") as archivo:
            contenido = archivo.read()

        self.assertEqual(contenido, texto)

class TestLeerProductosFactura(unittest.TestCase):

    def test_leer_productos_factura_existente(self):
        nombre_archivo = "factura_lectura_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ 250.75
Cantidad: 2
Descuento: 5%
========================================
RESUMEN DE FACTURA
========================================
"""
        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertEqual(len(productos), 1)
        self.assertEqual(productos[0]["nombre"], "Cable HDMI")
        self.assertEqual(productos[0]["precio"], Decimal("250.75"))
        self.assertEqual(productos[0]["cantidad"], 2)
        self.assertEqual(productos[0]["descuento"], Decimal("5"))

    def test_leer_productos_factura_nombre_contiene_separador(self):
        nombre_archivo = "factura_nombre_separador_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Kit Producto: Premium
Precio unitario: RD$ 500.00
Cantidad: 1
Descuento: 0%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNotNone(productos)
        self.assertEqual(len(productos), 1)
        self.assertEqual(productos[0]["nombre"], "Kit Producto: Premium")

    def test_leer_productos_factura_incompleta(self):
        nombre_archivo = "factura_incompleta_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ 250.75
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_antigua(self):
        nombre_archivo = "factura_antigua_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
FACTURA DE ITBIS

Producto: Factura de productos

Subtotal: RD$ 800.00
Descuento: RD$ 0.00
Base imponible: RD$ 800.00
ITBIS (18%): RD$ 144.00

TOTAL: RD$ 944.00
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_inexistente(self):
        productos = leer_productos_factura("factura_inexistente.txt")

        self.assertIsNone(productos)


    def test_leer_productos_factura_precio_invalido(self):
        nombre_archivo = "factura_precio_invalido_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ ABC
Cantidad: 2
Descuento: 5%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_cantidad_invalida(self):
        nombre_archivo = "factura_cantidad_invalida_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ 250.75
Cantidad: DOS
Descuento: 5%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_descuento_invalido(self):
        nombre_archivo = "factura_descuento_invalido_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ 250.75
Cantidad: 2
Descuento: CINCO%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_nombre_vacio(self):
        nombre_archivo = "factura_nombre_vacio_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto:
Precio unitario: RD$ 250.75
Cantidad: 2
Descuento: 5%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_precio_negativo(self):
        nombre_archivo = "factura_precio_negativo_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ -250.75
Cantidad: 2
Descuento: 5%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_precio_cero(self):
        nombre_archivo = "factura_precio_cero_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ 0.00
Cantidad: 2
Descuento: 5%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_cantidad_negativa(self):
        nombre_archivo = "factura_cantidad_negativa_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ 250.75
Cantidad: -2
Descuento: 5%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_cantidad_cero(self):
        nombre_archivo = "factura_cantidad_cero_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ 250.75
Cantidad: 0
Descuento: 5%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_descuento_negativo(self):
        nombre_archivo = "factura_descuento_negativo_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ 250.75
Cantidad: 2
Descuento: -5%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_descuento_mayor_cien(self):
        nombre_archivo = "factura_descuento_mayor_cien_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ 250.75
Cantidad: 2
Descuento: 105%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_precio_nan(self):
        nombre_archivo = "factura_precio_nan_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ NaN
Cantidad: 2
Descuento: 5%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_precio_infinito(self):
        nombre_archivo = "factura_precio_infinito_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ Infinity
Cantidad: 2
Descuento: 5%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_descuento_nan(self):
        nombre_archivo = "factura_descuento_nan_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ 250.75
Cantidad: 2
Descuento: NaN%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_descuento_infinito(self):
        nombre_archivo = "factura_descuento_infinito_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ 250.75
Cantidad: 2
Descuento: Infinity%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_etiqueta_precio_incorrecta(self):
        nombre_archivo = "factura_etiqueta_precio_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio: RD$ 250.75
Cantidad: 2
Descuento: 5%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_etiqueta_cantidad_incorrecta(self):
        nombre_archivo = "factura_etiqueta_cantidad_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ 250.75
Unidades: 2
Descuento: 5%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_etiqueta_descuento_incorrecta(self):
        nombre_archivo = "factura_etiqueta_descuento_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ 250.75
Cantidad: 2
Rebaja: 5%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_sin_productos(self):
        nombre_archivo = "factura_sin_productos_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_espacios_adicionales(self):
        nombre_archivo = "factura_espacios_adicionales_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario:  RD$ 250.75
Cantidad:  2
Descuento:  5%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNotNone(productos)
        self.assertEqual(productos[0]["nombre"], "Cable HDMI")
        self.assertEqual(productos[0]["precio"], Decimal("250.75"))
        self.assertEqual(productos[0]["cantidad"], 2)
        self.assertEqual(productos[0]["descuento"], Decimal("5"))

    def test_leer_productos_factura_espacios_antes_valores(self):
        nombre_archivo = "factura_espacios_valores_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario:    RD$ 250.75
Cantidad:    2
Descuento:    5%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNotNone(productos)
        self.assertEqual(productos[0]["precio"], Decimal("250.75"))
        self.assertEqual(productos[0]["cantidad"], 2)
        self.assertEqual(productos[0]["descuento"], Decimal("5"))

    def test_leer_productos_factura_tabulaciones_antes_etiquetas(self):
        nombre_archivo = "factura_tabulaciones_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
\tPrecio unitario: RD$ 250.75
\tCantidad: 2
\tDescuento: 5%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNotNone(productos)
        self.assertEqual(len(productos), 1)
        self.assertEqual(productos[0]["precio"], Decimal("250.75"))
        self.assertEqual(productos[0]["cantidad"], 2)
        self.assertEqual(productos[0]["descuento"], Decimal("5"))

    def test_leer_productos_factura_lineas_vacias_entre_datos(self):
        nombre_archivo = "factura_lineas_vacias_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI

Precio unitario: RD$ 250.75

Cantidad: 2

Descuento: 5%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNotNone(productos)
        self.assertEqual(len(productos), 1)
        self.assertEqual(productos[0]["precio"], Decimal("250.75"))
        self.assertEqual(productos[0]["cantidad"], 2)
        self.assertEqual(productos[0]["descuento"], Decimal("5"))

    def test_leer_productos_factura_dos_productos(self):
        nombre_archivo = "factura_dos_productos_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ 250.75
Cantidad: 2
Descuento: 5%

Producto: Mouse USB
Precio unitario: RD$ 350.00
Cantidad: 1
Descuento: 0%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNotNone(productos)
        self.assertEqual(len(productos), 2)

        self.assertEqual(productos[0]["nombre"], "Cable HDMI")
        self.assertEqual(productos[0]["precio"], Decimal("250.75"))
        self.assertEqual(productos[0]["cantidad"], 2)

        self.assertEqual(productos[1]["nombre"], "Mouse USB")
        self.assertEqual(productos[1]["precio"], Decimal("350.00"))
        self.assertEqual(productos[1]["cantidad"], 1)

    def test_leer_productos_factura_segundo_producto_incompleto(self):
        nombre_archivo = "factura_segundo_producto_incompleto.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ 250.75
Cantidad: 2
Descuento: 5%

Producto: Mouse USB
Precio unitario: RD$ 350.00
Cantidad: 1
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_precio_duplicado(self):
        nombre_archivo = "factura_precio_duplicado_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ 250.75
Precio unitario: RD$ 300.00
Cantidad: 2
Descuento: 5%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_cantidad_duplicada(self):
        nombre_archivo = "factura_cantidad_duplicada_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ 250.75
Cantidad: 2
Cantidad: 3
Descuento: 5%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_descuento_duplicado(self):
        nombre_archivo = "factura_descuento_duplicado_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ 250.75
Cantidad: 2
Descuento: 5%
Descuento: 10%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_linea_inesperada(self):
        nombre_archivo = "factura_linea_inesperada_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ 250.75
Cantidad: 2
Descuento: 5%
Observacion: Producto de prueba
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_saltos_linea_windows(self):
        nombre_archivo = "factura_saltos_windows_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = (
            "========================================\r\n"
            "DETALLE DE PRODUCTOS\r\n"
            "----------------------------------------\r\n"
            "Producto: Cable HDMI\r\n"
            "Precio unitario: RD$ 250.75\r\n"
            "Cantidad: 2\r\n"
            "Descuento: 5%\r\n"
            "========================================\r\n"
            "RESUMEN DE FACTURA\r\n"
            "========================================\r\n"
        )

        with open(nombre_archivo, "w", encoding="utf-8", newline="") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNotNone(productos)
        self.assertEqual(len(productos), 1)

    def test_leer_productos_factura_seccion_productos_duplicada(self):
        nombre_archivo = "factura_seccion_duplicada_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ 250.75
Cantidad: 2
Descuento: 5%
========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Mouse
Precio unitario: RD$ 500
Cantidad: 1
Descuento: 0%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_resumen_duplicado(self):
        nombre_archivo = "factura_resumen_duplicado_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ 250.75
Cantidad: 2
Descuento: 5%
========================================
RESUMEN DE FACTURA
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_secciones_orden_incorrecto(self):
        nombre_archivo = "factura_secciones_orden_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
RESUMEN DE FACTURA
========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ 250.75
Cantidad: 2
Descuento: 5%
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_contenido_despues_resumen(self):
        nombre_archivo = "factura_contenido_extra_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ 250.75
Cantidad: 2
Descuento: 5%
========================================
RESUMEN DE FACTURA
========================================
Subtotal: RD$ 501.50
TOTAL: RD$ 562.18
========================================
CONTENIDO NO AUTORIZADO
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

    def test_leer_productos_factura_contenido_antes_detalle(self):
        nombre_archivo = "factura_contenido_antes_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        texto = """CONTENIDO NO AUTORIZADO
========================================
DETALLE DE PRODUCTOS
----------------------------------------
Producto: Cable HDMI
Precio unitario: RD$ 250.75
Cantidad: 2
Descuento: 5%
========================================
RESUMEN DE FACTURA
========================================
"""

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto)

        productos = leer_productos_factura(nombre_archivo)

        self.assertIsNone(productos)

class TestGuardarYLeerFactura(unittest.TestCase):
    def test_guardar_y_leer_factura(self):
        nombre_archivo = "factura_integracion_prueba.txt"

        self.addCleanup(
            lambda: os.path.exists(nombre_archivo) and os.remove(nombre_archivo)
        )

        resultado = {
            "nombre": "Factura de productos",
            "productos": [
                {
                    "nombre": "Mouse inalámbrico",
                    "precio": Decimal("750.50"),
                    "cantidad": 2,
                    "descuento": Decimal("10")
                }
            ],
            "subtotal": Decimal("1501.00"),
            "descuento": Decimal("150.10"),
            "base_imponible": Decimal("1350.90"),
            "itbis": Decimal("243.16"),
            "total": Decimal("1594.06")
        }

        texto = generar_texto_factura(resultado)

        guardado = guardar_factura(texto, nombre_archivo)

        self.assertTrue(guardado)

        productos = leer_productos_factura(nombre_archivo)

        self.assertEqual(len(productos), 1)
        self.assertEqual(productos[0]["nombre"], "Mouse inalámbrico")
        self.assertEqual(productos[0]["precio"], Decimal("750.50"))
        self.assertEqual(productos[0]["cantidad"], 2)
        self.assertEqual(productos[0]["descuento"], Decimal("10"))

class TestExportarFacturaCSV(unittest.TestCase):

    def setUp(self):
        self.carpeta_temporal = tempfile.TemporaryDirectory()
        self.addCleanup(self.carpeta_temporal.cleanup)

        self.carpeta_exportaciones = os.path.join(
            self.carpeta_temporal.name,
            "exportaciones"
        )

        self.productos = [
            {
                "nombre": "Cable HDMI",
                "precio": Decimal("250.75"),
                "cantidad": 2,
                "descuento": Decimal("5")
            }
        ]

        self.resultado = {
            "nombre": "Factura de productos",
            "productos": self.productos,
            "subtotal": Decimal("501.50"),
            "descuento": Decimal("25.08"),
            "base_imponible": Decimal("476.42"),
            "itbis": Decimal("85.76"),
            "total": Decimal("562.18")
        }

    def crear_factura_prueba(self, numero, resultado=None):
        if resultado is None:
            resultado = self.resultado

        nombre_archivo = os.path.join(
            self.carpeta_temporal.name,
            f"factura_{numero}.txt"
        )

        texto = generar_texto_factura(resultado)
        guardado = guardar_factura(texto, nombre_archivo)

        self.assertTrue(guardado)

        return nombre_archivo

    def test_exportar_factura_csv_exitosa(self):
        nombre_factura = os.path.join(
            self.carpeta_temporal.name,
            "factura_prueba.txt"
        )

        texto = generar_texto_factura(self.resultado)
        guardado = guardar_factura(texto, nombre_factura)

        self.assertTrue(guardado)

        ruta_csv = exportar_factura_csv(
            nombre_factura,
            self.carpeta_exportaciones
        )

        self.assertIsNotNone(ruta_csv)
        self.assertTrue(os.path.exists(ruta_csv))

        with open(
            ruta_csv,
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as archivo:
            lector = csv.DictReader(archivo)
            filas = list(lector)

        self.assertEqual(len(filas), 1)
        self.assertEqual(filas[0]["producto"], "Cable HDMI")
        self.assertEqual(filas[0]["precio_unitario"], "250.75")
        self.assertEqual(filas[0]["cantidad"], "2")
        self.assertEqual(filas[0]["descuento"], "5")
        self.assertEqual(filas[0]["subtotal"], "501.50")
        self.assertEqual(filas[0]["descuento_rd"], "25.08")
        self.assertEqual(filas[0]["base_imponible"], "476.42")
        self.assertEqual(filas[0]["itbis"], "85.76")
        self.assertEqual(filas[0]["total"], "562.18")

    def test_exportar_factura_csv_inexistente(self):
        nombre_factura = os.path.join(
            self.carpeta_temporal.name,
            "factura_inexistente.txt"
        )

        resultado = exportar_factura_csv(
            nombre_factura,
            self.carpeta_exportaciones
        )

        self.assertIsNone(resultado)
        self.assertFalse(os.path.exists(self.carpeta_exportaciones))

    def test_exportar_factura_csv_error_escritura(self):
        nombre_factura = self.crear_factura_prueba(3)

        archivo_bloqueo = os.path.join(
            self.carpeta_temporal.name,
            "archivo_bloqueo"
        )

        with open(archivo_bloqueo, "w", encoding="utf-8") as archivo:
            archivo.write("Prueba")

        resultado = exportar_factura_csv(
            nombre_factura,
            archivo_bloqueo
        )

        self.assertIsNone(resultado)

    def test_exportar_reporte_csv_exitoso(self):
        self.crear_factura_prueba(1)
        self.crear_factura_prueba(2)

        directorio_original = os.getcwd()

        try:
            os.chdir(self.carpeta_temporal.name)

            ruta_csv = exportar_reporte_csv(
                self.carpeta_exportaciones
            )

        finally:
            os.chdir(directorio_original)

        self.assertIsNotNone(ruta_csv)
        self.assertTrue(os.path.exists(ruta_csv))

        with open(
            ruta_csv,
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as archivo:
            lector = csv.DictReader(archivo)
            filas = list(lector)

        self.assertEqual(len(filas), 2)
        self.assertEqual(
            filas[0]["factura"],
            "factura_1.txt"
        )
        self.assertEqual(
            filas[1]["factura"],
            "factura_2.txt"
        )
        self.assertEqual(filas[0]["producto"], "Cable HDMI")
        self.assertEqual(filas[1]["producto"], "Cable HDMI")

    def test_exportar_reporte_csv_sin_facturas(self):
        directorio_original = os.getcwd()

        try:
            os.chdir(self.carpeta_temporal.name)

            resultado = exportar_reporte_csv(
                self.carpeta_exportaciones
            )

        finally:
            os.chdir(directorio_original)

        self.assertIsNone(resultado)
        self.assertFalse(os.path.exists(self.carpeta_exportaciones))

    def test_exportar_reporte_csv_error_escritura(self):
        self.crear_factura_prueba(1)

        archivo_bloqueo = os.path.join(
            self.carpeta_temporal.name,
            "archivo_bloqueo"
        )

        with open(archivo_bloqueo, "w", encoding="utf-8") as archivo:
            archivo.write("Prueba")

        directorio_original = os.getcwd()

        try:
            os.chdir(self.carpeta_temporal.name)

            resultado = exportar_reporte_csv(
                archivo_bloqueo
            )

        finally:
            os.chdir(directorio_original)

        self.assertIsNone(resultado)

class TestGuardarFacturaEditada(unittest.TestCase):

    def setUp(self):

        self.carpeta_temporal = tempfile.TemporaryDirectory()

        self.addCleanup(self.carpeta_temporal.cleanup)

        self.nombre_archivo = os.path.join(
            self.carpeta_temporal.name,
            "factura_1.txt"
        )

        self.contenido_original = "Contenido original de la factura"
        self.contenido_editado = "Contenido actualizado de la factura"

        with open(
            self.nombre_archivo,
            "w",
            encoding="utf-8"
        ) as archivo:

            archivo.write(self.contenido_original)

    def test_guardar_factura_editada_correctamente(self):

        resultado = guardar_factura_editada(
            self.contenido_editado,
            self.nombre_archivo
        )

        self.assertTrue(resultado)

        with open(
            self.nombre_archivo,
            "r",
            encoding="utf-8"
        ) as archivo:

            contenido = archivo.read()

        self.assertEqual(
            contenido,
            self.contenido_editado
        )

    def test_guardar_factura_editada_inexistente(self):

        ruta_inexistente = os.path.join(
            self.carpeta_temporal.name,
            "factura_999.txt"
        )

        resultado = guardar_factura_editada(
            self.contenido_editado,
            ruta_inexistente
        )

        self.assertFalse(resultado)

        self.assertFalse(
            os.path.exists(ruta_inexistente)
        )

    def test_guardar_factura_editada_error_escritura(self):

        with patch(
            "archivos.os.fsync",
            side_effect=OSError("Error de escritura simulado")
        ):

            resultado = guardar_factura_editada(
                self.contenido_editado,
                self.nombre_archivo
            )

        self.assertFalse(resultado)

        with open(
            self.nombre_archivo,
            "r",
            encoding="utf-8"
        ) as archivo:

            contenido = archivo.read()

        self.assertEqual(
            contenido,
            self.contenido_original
        )

    def test_guardar_factura_editada_error_reemplazo(self):

        with patch(
            "archivos.os.replace",
            side_effect=OSError("Error de reemplazo simulado")
        ):

            resultado = guardar_factura_editada(
                self.contenido_editado,
                self.nombre_archivo
            )

        self.assertFalse(resultado)

        with open(
            self.nombre_archivo,
            "r",
            encoding="utf-8"
        ) as archivo:

            contenido = archivo.read()

        self.assertEqual(
            contenido,
            self.contenido_original
        )

    def test_guardar_factura_editada_limpieza_temporales(self):

        resultado = guardar_factura_editada(
            self.contenido_editado,
            self.nombre_archivo
        )

        self.assertTrue(resultado)

        self.assertEqual(
            os.listdir(self.carpeta_temporal.name),
            ["factura_1.txt"]
        )

        with patch(
            "archivos.os.replace",
            side_effect=OSError("Error simulado")
        ):

            resultado = guardar_factura_editada(
                self.contenido_original,
                self.nombre_archivo
            )

        self.assertFalse(resultado)

        self.assertEqual(
            os.listdir(self.carpeta_temporal.name),
            ["factura_1.txt"]
        )

if __name__ == "__main__":
    unittest.main()