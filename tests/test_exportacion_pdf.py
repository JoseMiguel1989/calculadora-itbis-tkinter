import os
import tempfile
import unittest

from pathlib import Path
from decimal import Decimal
from unittest.mock import patch

from exportacion_pdf import (
    preparar_datos_factura,
    exportar_factura_pdf
)

class TestExportacionPDF(unittest.TestCase):

    def setUp(self):
        self.temporal = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporal.cleanup)

        self.directorio = Path(self.temporal.name)

        self.ruta_factura = self.directorio / "factura_1.txt"
        self.ruta_pdf = self.directorio / "factura_1.pdf"

    def crear_factura_prueba(self):
        contenido = """========================================
       FACTURA DE ITBIS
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

Subtotal:       RD$ 501.50
Descuento:      RD$ 25.08
Base imponible: RD$ 476.42
ITBIS (18%):    RD$ 85.76

TOTAL:          RD$ 562.18
========================================
"""

        self.ruta_factura.write_text(
            contenido,
            encoding="utf-8"
        )

    def test_preparar_datos_factura_valida(self):
        self.crear_factura_prueba()

        datos = preparar_datos_factura(self.ruta_factura)

        self.assertIsNotNone(datos)
        self.assertEqual(datos["factura"], "factura_1.txt")
        self.assertEqual(len(datos["productos"]), 1)

        producto = datos["productos"][0]

        self.assertEqual(producto["nombre"], "Cable HDMI")
        self.assertEqual(producto["precio"], Decimal("250.75"))
        self.assertEqual(producto["cantidad"], 2)
        self.assertEqual(
            producto["descuento_porcentaje"],
            Decimal("5")
        )

    def test_preparar_datos_calculos_monetarios(self):
        self.crear_factura_prueba()

        datos = preparar_datos_factura(self.ruta_factura)

        self.assertIsNotNone(datos)

        valores_esperados = {
            "subtotal": Decimal("501.50"),
            "descuento": Decimal("25.08"),
            "base_imponible": Decimal("476.42"),
            "itbis": Decimal("85.76"),
            "total": Decimal("562.18")
        }

        producto = datos["productos"][0]

        for campo, esperado in valores_esperados.items():
            with self.subTest(campo=campo):
                self.assertEqual(producto[campo], esperado)
                self.assertEqual(datos[campo], esperado)

    def test_exportar_factura_pdf_correctamente(self):
        self.crear_factura_prueba()

        resultado = exportar_factura_pdf(
            self.ruta_factura,
            self.ruta_pdf
        )

        self.assertTrue(resultado)
        self.assertTrue(self.ruta_pdf.is_file())
        self.assertGreater(self.ruta_pdf.stat().st_size, 0)

    def test_exportar_factura_pdf_firma_valida(self):
        self.crear_factura_prueba()

        resultado = exportar_factura_pdf(
            self.ruta_factura,
            self.ruta_pdf
        )

        self.assertTrue(resultado)

        contenido = self.ruta_pdf.read_bytes()

        self.assertTrue(contenido.startswith(b"%PDF-"))
        self.assertTrue(contenido.rstrip().endswith(b"%%EOF"))

    def test_exportar_factura_pdf_sin_temporales(self):
        self.crear_factura_prueba()

        resultado = exportar_factura_pdf(
            self.ruta_factura,
            self.ruta_pdf
        )

        self.assertTrue(resultado)
        self.assertTrue(self.ruta_pdf.is_file())

        temporales = list(
            self.directorio.glob(".factura_*.pdf")
        )

        self.assertEqual(len(temporales), 0)

    def test_exportar_factura_pdf_inexistente(self):
        self.assertFalse(self.ruta_factura.exists())

        resultado = exportar_factura_pdf(
            self.ruta_factura,
            self.ruta_pdf
        )

        self.assertFalse(resultado)
        self.assertFalse(self.ruta_pdf.exists())

        temporales = list(
            self.directorio.glob(".factura_*.pdf")
        )

        self.assertEqual(len(temporales), 0)

    def test_exportar_factura_pdf_invalida(self):
        self.ruta_factura.write_text(
            "Contenido sin estructura de factura.",
            encoding="utf-8"
        )

        self.assertTrue(self.ruta_factura.is_file())

        resultado = exportar_factura_pdf(
            self.ruta_factura,
            self.ruta_pdf
        )

        self.assertFalse(resultado)
        self.assertFalse(self.ruta_pdf.exists())

        temporales = list(
            self.directorio.glob(".factura_*.pdf")
        )

        self.assertEqual(len(temporales), 0)

    def test_exportar_factura_pdf_codificacion_invalida(self):
        self.ruta_factura.write_bytes(
            b"\xff\xfe\xfa"
        )

        self.assertTrue(self.ruta_factura.is_file())

        resultado = exportar_factura_pdf(
            self.ruta_factura,
            self.ruta_pdf
        )

        self.assertFalse(resultado)
        self.assertFalse(self.ruta_pdf.exists())

        temporales = list(
            self.directorio.glob(".factura_*.pdf")
        )

        self.assertEqual(len(temporales), 0)

    def test_exportar_factura_pdf_destino_existente(self):
        self.crear_factura_prueba()

        contenido_original = b"Archivo existente de prueba"

        self.ruta_pdf.write_bytes(contenido_original)

        resultado = exportar_factura_pdf(
            self.ruta_factura,
            self.ruta_pdf
        )

        self.assertFalse(resultado)
        self.assertTrue(self.ruta_pdf.is_file())

        self.assertEqual(
            self.ruta_pdf.read_bytes(),
            contenido_original
        )

        temporales = list(
            self.directorio.glob(".factura_*.pdf")
        )

        self.assertEqual(len(temporales), 0)

    def test_exportar_factura_pdf_proteger_origen(self):
        self.crear_factura_prueba()

        contenido_original = self.ruta_factura.read_bytes()

        resultado = exportar_factura_pdf(
            self.ruta_factura,
            self.ruta_factura
        )

        self.assertFalse(resultado)
        self.assertTrue(self.ruta_factura.is_file())

        self.assertEqual(
            self.ruta_factura.read_bytes(),
            contenido_original
        )

        temporales = list(
            self.directorio.glob(".factura_*.pdf")
        )

        self.assertEqual(len(temporales), 0)

    def test_exportar_factura_pdf_directorio_inexistente(self):
        self.crear_factura_prueba()

        destino = (
            self.directorio
            / "carpeta_inexistente"
            / "factura_1.pdf"
        )

        self.assertFalse(destino.parent.exists())

        resultado = exportar_factura_pdf(
            self.ruta_factura,
            destino
        )

        self.assertFalse(resultado)
        self.assertFalse(destino.exists())
        self.assertFalse(destino.parent.exists())

        temporales = list(
            self.directorio.rglob(".factura_*.pdf")
        )

        self.assertEqual(len(temporales), 0)

    def test_exportar_factura_pdf_error_permisos(self):
        self.crear_factura_prueba()

        with patch(
            "exportacion_pdf.tempfile.NamedTemporaryFile",
            side_effect=PermissionError(
                "Error de permisos simulado"
            )
        ) as simulacion:

            resultado = exportar_factura_pdf(
                self.ruta_factura,
                self.ruta_pdf
            )

        simulacion.assert_called_once()

        self.assertFalse(resultado)
        self.assertFalse(self.ruta_pdf.exists())

        temporales = list(
            self.directorio.glob(".factura_*.pdf")
        )

        self.assertEqual(len(temporales), 0)

    def test_exportar_factura_pdf_error_sincronizacion(self):
        self.crear_factura_prueba()

        with patch(
            "exportacion_pdf.os.fsync",
            side_effect=OSError(
                "Error de sincronización simulado"
            )
        ) as simulacion:

            resultado = exportar_factura_pdf(
                self.ruta_factura,
                self.ruta_pdf
            )

        simulacion.assert_called_once()

        self.assertFalse(resultado)
        self.assertFalse(self.ruta_pdf.exists())

        temporales = list(
            self.directorio.glob(".factura_*.pdf")
        )

        self.assertEqual(len(temporales), 0)

    def test_exportar_factura_pdf_error_generacion(self):
        from reportlab.platypus.doctemplate import LayoutError

        self.crear_factura_prueba()

        with patch(
            "exportacion_pdf.SimpleDocTemplate.build",
            side_effect=LayoutError(
                "Error de generación simulado"
            )
        ) as simulacion:

            resultado = exportar_factura_pdf(
                self.ruta_factura,
                self.ruta_pdf
            )

        simulacion.assert_called_once()

        self.assertFalse(resultado)
        self.assertFalse(self.ruta_pdf.exists())

        temporales = list(
            self.directorio.glob(".factura_*.pdf")
        )

        self.assertEqual(len(temporales), 0)

    def test_exportar_factura_pdf_conflicto_publicacion(self):
        self.crear_factura_prueba()

        operacion = (
            "exportacion_pdf.os.rename"
            if os.name == "nt"
            else "exportacion_pdf.os.link"
        )

        with patch(
            operacion,
            side_effect=FileExistsError(
                "Conflicto de publicación simulado"
            )
        ) as simulacion:

            resultado = exportar_factura_pdf(
                self.ruta_factura,
                self.ruta_pdf
            )

        simulacion.assert_called_once()

        self.assertFalse(resultado)
        self.assertFalse(self.ruta_pdf.exists())

        temporales = list(
            self.directorio.glob(".factura_*.pdf")
        )

        self.assertEqual(len(temporales), 0)

    def test_exportar_factura_pdf_conservar_archivo_competidor(self):
        self.crear_factura_prueba()

        contenido_competidor = b"Archivo competidor de prueba"

        operacion = (
            "exportacion_pdf.os.rename"
            if os.name == "nt"
            else "exportacion_pdf.os.link"
        )

        operacion_original = (
            os.rename if os.name == "nt" else os.link
        )

        def simular_conflicto(origen, destino):
            Path(destino).write_bytes(contenido_competidor)

            return operacion_original(origen, destino)

        with patch(
            operacion,
            side_effect=simular_conflicto
        ) as simulacion:

            resultado = exportar_factura_pdf(
                self.ruta_factura,
                self.ruta_pdf
            )

        simulacion.assert_called_once()

        self.assertFalse(resultado)
        self.assertTrue(self.ruta_pdf.is_file())

        self.assertEqual(
            self.ruta_pdf.read_bytes(),
            contenido_competidor
        )

        temporales = list(
            self.directorio.glob(".factura_*.pdf")
        )

        self.assertEqual(len(temporales), 0)

    def test_exportar_factura_pdf_multipagina(self):
        self.crear_factura_prueba()

        contenido = self.ruta_factura.read_text(
            encoding="utf-8"
        )

        producto_original = (
            "Producto: Cable HDMI\n"
            "Precio unitario: RD$ 250.75\n"
            "Cantidad: 2\n"
            "Descuento: 5%"
        )

        productos = "\n\n".join(
            producto_original.replace(
                "Cable HDMI",
                f"Producto de prueba {numero:02d}"
            )
            for numero in range(1, 51)
        )

        self.assertIn(producto_original, contenido)

        contenido = contenido.replace(
            producto_original,
            productos,
            1
        )

        self.ruta_factura.write_text(
            contenido,
            encoding="utf-8"
        )

        datos = preparar_datos_factura(
            self.ruta_factura
        )

        self.assertIsNotNone(datos)
        self.assertEqual(len(datos["productos"]), 50)

        self.assertEqual(
            datos["total"],
            Decimal("28109.00")
        )

        from reportlab.platypus import SimpleDocTemplate

        paginas_generadas = []

        build_original = SimpleDocTemplate.build

        def verificar_paginas(documento, *args, **kwargs):
            resultado_build = build_original(
                documento,
                *args,
                **kwargs
            )

            paginas_generadas.append(documento.page)

            return resultado_build

        with patch(
            "exportacion_pdf.SimpleDocTemplate.build",
            new=verificar_paginas
        ):
            resultado = exportar_factura_pdf(
                self.ruta_factura,
                self.ruta_pdf
            )

        self.assertEqual(paginas_generadas, [3])

        self.assertTrue(resultado)
        self.assertTrue(self.ruta_pdf.is_file())
        self.assertGreater(self.ruta_pdf.stat().st_size, 0)

        temporales = list(
            self.directorio.glob(".factura_*.pdf")
        )

        self.assertEqual(len(temporales), 0)