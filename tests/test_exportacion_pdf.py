import os
import tempfile
import unittest

from copy import deepcopy
from pathlib import Path
from decimal import Decimal
from unittest.mock import patch

from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    Paragraph
)

from configuracion import (
    obtener_configuracion_predeterminada
)

from exportacion_pdf import (
    preparar_datos_factura,
    exportar_factura_pdf,
    crear_estilos_pdf,
    crear_bloque_datos_negocio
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


class TestBloqueDatosNegocio(unittest.TestCase):

    def setUp(self):
        self.configuracion = obtener_configuracion_predeterminada()
        self.estilos = crear_estilos_pdf()
        self.ancho_disponible = 500

    def crear_bloque(self):
        return crear_bloque_datos_negocio(
            self.configuracion,
            self.estilos,
            self.ancho_disponible
        )

    def test_bloque_sin_datos_negocio(self):
        bloque = self.crear_bloque()

        self.assertIsNone(bloque)

    def test_bloque_visualizacion_desactivada(self):
        self.configuracion["negocio"]["nombre"] = (
            "Comercial Ejemplo SRL"
        )

        self.configuracion["negocio"]["rnc"] = "123456789"

        self.configuracion["pdf"]["mostrar_datos_negocio"] = False

        bloque = self.crear_bloque()

        self.assertIsNone(bloque)

    def test_bloque_campos_con_espacios(self):
        self.configuracion["negocio"]["nombre"] = "   "
        self.configuracion["negocio"]["direccion"] = "    "
        self.configuracion["negocio"]["telefono"] = "  "

        bloque = self.crear_bloque()

        self.assertIsNone(bloque)

    def test_bloque_datos_negocio_parciales(self):
        self.configuracion["negocio"]["nombre"] = (
            "Comercial Ejemplo SRL"
        )

        self.configuracion["negocio"]["rnc"] = "123456789"

        bloque = self.crear_bloque()

        self.assertIsNotNone(bloque)

        contenido = bloque._cellvalues[0][0]

        textos = [
            parrafo.getPlainText()
            for parrafo in contenido
        ]

        self.assertEqual(
            textos,
            [
                "DATOS DEL NEGOCIO",
                "Nombre: Comercial Ejemplo SRL",
                "RNC: 123456789"
            ]
        )

    def test_bloque_datos_negocio_completos(self):
        self.configuracion["negocio"].update({
            "nombre": "Comercial Ejemplo SRL",
            "rnc": "123456789",
            "direccion": "Santo Domingo",
            "telefono": "809-555-0100",
            "correo": "contacto@example.com"
        })

        bloque = self.crear_bloque()

        self.assertIsNotNone(bloque)

        contenido = bloque._cellvalues[0][0]

        textos = [
            parrafo.getPlainText()
            for parrafo in contenido
        ]

        self.assertEqual(
            textos,
            [
                "DATOS DEL NEGOCIO",
                "Nombre: Comercial Ejemplo SRL",
                "RNC: 123456789",
                "Dirección: Santo Domingo",
                "Teléfono: 809-555-0100",
                "Correo: contacto@example.com"
            ]
        )

    def test_bloque_caracteres_especiales(self):
        self.configuracion["negocio"]["nombre"] = (
            "Comercial A & B <SRL>"
        )

        self.configuracion["negocio"]["direccion"] = (
            "Plaza <Central> & Local 5"
        )

        bloque = self.crear_bloque()

        self.assertIsNotNone(bloque)

        contenido = bloque._cellvalues[0][0]

        textos = [
            parrafo.getPlainText()
            for parrafo in contenido
        ]

        self.assertEqual(
            textos,
            [
                "DATOS DEL NEGOCIO",
                "Nombre: Comercial A & B <SRL>",
                "Dirección: Plaza <Central> & Local 5"
            ]
        )

    def test_bloque_textos_longitud_maxima(self):
        nombre = "N" * 100
        direccion = "D" * 200
        correo = "a" * 242 + "@example.com"

        self.configuracion["negocio"].update({
            "nombre": nombre,
            "direccion": direccion,
            "correo": correo
        })

        bloque = self.crear_bloque()

        self.assertIsNotNone(bloque)

        ancho, alto = bloque.wrap(
            self.ancho_disponible,
            700
        )

        self.assertGreater(ancho, 0)
        self.assertLessEqual(ancho, self.ancho_disponible)
        self.assertGreater(alto, 0)
        self.assertLessEqual(alto, 700)

        contenido = bloque._cellvalues[0][0]

        textos = [
            parrafo.getPlainText()
            for parrafo in contenido
        ]

        self.assertEqual(
            textos,
            [
                "DATOS DEL NEGOCIO",
                f"Nombre: {nombre}",
                f"Dirección: {direccion}",
                f"Correo: {correo}"
            ]
        )

    def test_bloque_conservar_configuracion_original(self):
        self.configuracion["negocio"].update({
            "nombre": "  Comercial Ejemplo SRL  ",
            "rnc": "123456789",
            "direccion": "  Santo Domingo  ",
            "telefono": "809-555-0100",
            "correo": "contacto@example.com"
        })

        configuracion_original = deepcopy(
            self.configuracion
        )

        bloque = self.crear_bloque()

        self.assertIsNotNone(bloque)

        self.assertEqual(
            self.configuracion,
            configuracion_original
        )

        contenido = bloque._cellvalues[0][0]

        textos = [
            parrafo.getPlainText()
            for parrafo in contenido
        ]

        self.assertEqual(
            textos,
            [
                "DATOS DEL NEGOCIO",
                "Nombre: Comercial Ejemplo SRL",
                "RNC: 123456789",
                "Dirección: Santo Domingo",
                "Teléfono: 809-555-0100",
                "Correo: contacto@example.com"
            ]
        )


class TestConfiguracionExportacionPDF(unittest.TestCase):

    def setUp(self):
        TestExportacionPDF.setUp(self)

        self.configuracion = (
            obtener_configuracion_predeterminada()
        )

    def crear_factura_prueba(self):
        TestExportacionPDF.crear_factura_prueba(self)

    def comprobar_pdf_generado(self):
        self.assertTrue(self.ruta_pdf.is_file())

        contenido = self.ruta_pdf.read_bytes()

        self.assertTrue(contenido.startswith(b"%PDF-"))
        self.assertTrue(contenido.rstrip().endswith(b"%%EOF"))

        self.comprobar_sin_temporales()

    def comprobar_sin_temporales(self):
        temporales = list(
            self.directorio.glob(".factura_*.pdf")
        )

        self.assertEqual(len(temporales), 0)

    def test_exportar_pdf_sin_configuracion(self):
        self.crear_factura_prueba()

        contenido_original = self.ruta_factura.read_bytes()

        resultado = exportar_factura_pdf(
            self.ruta_factura,
            self.ruta_pdf
        )

        self.assertTrue(resultado)

        self.comprobar_pdf_generado()

        self.assertEqual(
            self.ruta_factura.read_bytes(),
            contenido_original
        )

    def test_exportar_pdf_configuracion_predeterminada(self):
        self.crear_factura_prueba()

        contenido_original = self.ruta_factura.read_bytes()

        resultado = exportar_factura_pdf(
            self.ruta_factura,
            self.ruta_pdf,
            configuracion=self.configuracion
        )

        self.assertTrue(resultado)

        self.comprobar_pdf_generado()

        self.assertEqual(
            self.ruta_factura.read_bytes(),
            contenido_original
        )

    def test_exportar_pdf_configuracion_comercial_valida(self):
        self.crear_factura_prueba()

        contenido_original = self.ruta_factura.read_bytes()

        self.configuracion["negocio"].update({
            "nombre": "Comercial Ejemplo SRL",
            "rnc": "123456789",
            "direccion": "Santo Domingo",
            "telefono": "809-555-0100",
            "correo": "contacto@example.com"
        })

        self.configuracion["pdf"]["mostrar_datos_negocio"] = True

        resultado = exportar_factura_pdf(
            self.ruta_factura,
            self.ruta_pdf,
            configuracion=self.configuracion
        )

        self.assertTrue(resultado)

        self.comprobar_pdf_generado()

        self.assertEqual(
            self.ruta_factura.read_bytes(),
            contenido_original
        )

    def test_exportar_pdf_configuracion_rnc_invalido(self):
        self.crear_factura_prueba()

        contenido_original = self.ruta_factura.read_bytes()

        self.configuracion["negocio"]["nombre"] = (
            "Comercial Ejemplo SRL"
        )

        self.configuracion["negocio"]["rnc"] = "123ABC789"

        resultado = exportar_factura_pdf(
            self.ruta_factura,
            self.ruta_pdf,
            configuracion=self.configuracion
        )

        self.assertFalse(resultado)

        self.assertFalse(self.ruta_pdf.exists())

        self.comprobar_sin_temporales()

        self.assertEqual(
            self.ruta_factura.read_bytes(),
            contenido_original
        )

    def test_exportar_pdf_configuracion_incompleta(self):
        self.crear_factura_prueba()

        contenido_original = self.ruta_factura.read_bytes()

        del self.configuracion["negocio"]

        resultado = exportar_factura_pdf(
            self.ruta_factura,
            self.ruta_pdf,
            configuracion=self.configuracion
        )

        self.assertFalse(resultado)

        self.assertFalse(self.ruta_pdf.exists())

        self.comprobar_sin_temporales()

        self.assertEqual(
            self.ruta_factura.read_bytes(),
            contenido_original
        )

    def test_exportar_pdf_directorio_csv_inexistente(self):
        self.crear_factura_prueba()

        contenido_original = self.ruta_factura.read_bytes()

        carpeta_csv = self.directorio / "csv_inexistente"

        self.assertFalse(carpeta_csv.exists())

        self.configuracion["exportacion"]["carpeta_csv"] = (
            str(carpeta_csv)
        )

        resultado = exportar_factura_pdf(
            self.ruta_factura,
            self.ruta_pdf,
            configuracion=self.configuracion
        )

        self.assertTrue(resultado)

        self.comprobar_pdf_generado()

        self.assertFalse(carpeta_csv.exists())

        self.assertEqual(
            self.ruta_factura.read_bytes(),
            contenido_original
        )

    def test_exportar_pdf_conservar_configuracion_original(self):
        self.crear_factura_prueba()

        contenido_original = self.ruta_factura.read_bytes()

        self.configuracion["negocio"].update({
            "nombre": "  Comercial Ejemplo SRL  ",
            "rnc": "123456789",
            "direccion": "  Santo Domingo  ",
            "telefono": "809-555-0100",
            "correo": "contacto@example.com"
        })

        self.configuracion["pdf"]["mostrar_datos_negocio"] = True

        configuracion_original = deepcopy(self.configuracion)

        resultado = exportar_factura_pdf(
            self.ruta_factura,
            self.ruta_pdf,
            configuracion=self.configuracion
        )

        self.assertTrue(resultado)

        self.comprobar_pdf_generado()

        self.assertEqual(
            self.configuracion,
            configuracion_original
        )

        self.assertEqual(
            self.ruta_factura.read_bytes(),
            contenido_original
        )

    def test_exportar_pdf_independencia_json_local(self):
        self.crear_factura_prueba()

        contenido_original = self.ruta_factura.read_bytes()

        with patch(
            "configuracion.json.load",
            side_effect=AssertionError(
                "El exportador no debe leer el archivo JSON"
            )
        ) as cargar_json:

            with patch(
                "exportacion_pdf.obtener_configuracion_predeterminada",
                wraps=obtener_configuracion_predeterminada
            ) as obtener_predeterminada:

                resultado = exportar_factura_pdf(
                    self.ruta_factura,
                    self.ruta_pdf
                )

                obtener_predeterminada.assert_called_once_with()

            cargar_json.assert_not_called()

        self.assertTrue(resultado)

        self.comprobar_pdf_generado()

        self.assertEqual(
            self.ruta_factura.read_bytes(),
            contenido_original
        )


class TestIntegracionDatosNegocioPDF(unittest.TestCase):

    def setUp(self):
        TestExportacionPDF.setUp(self)

        self.configuracion = (
            obtener_configuracion_predeterminada()
        )

    def crear_factura_prueba(self):
        TestExportacionPDF.crear_factura_prueba(self)

    def exportar_y_capturar_elementos(self):
        elementos_capturados = []
        paginas_generadas = []

        construir_original = SimpleDocTemplate.build

        def capturar_construccion(
            documento,
            elementos,
            *args,
            **kwargs
        ):
            elementos_capturados.extend(elementos)

            resultado = construir_original(
                documento,
                elementos,
                *args,
                **kwargs
            )

            paginas_generadas.append(documento.page)

            return resultado

        with patch.object(
            SimpleDocTemplate,
            "build",
            new=capturar_construccion
        ):
            resultado = exportar_factura_pdf(
                self.ruta_factura,
                self.ruta_pdf,
                configuracion=self.configuracion
            )

        self.assertTrue(resultado)
        self.assertEqual(len(paginas_generadas), 1)
        self.assertGreater(len(elementos_capturados), 0)

        return elementos_capturados, paginas_generadas[0]

    def obtener_bloques_negocio(self, elementos):
        bloques_encontrados = []

        for indice, elemento in enumerate(elementos):

            if not isinstance(elemento, Table):
                continue

            celdas = elemento._cellvalues

            if not celdas or not celdas[0]:
                continue

            contenido = celdas[0][0]

            if not isinstance(contenido, (list, tuple)):
                continue

            if not contenido:
                continue

            if not all(
                isinstance(parrafo, Paragraph)
                for parrafo in contenido
            ):
                continue

            textos = [
                parrafo.getPlainText()
                for parrafo in contenido
            ]

            if textos[0] == "DATOS DEL NEGOCIO":
                bloques_encontrados.append(
                    (indice, textos)
                )

        return bloques_encontrados

    def comprobar_pdf_generado(self):
        self.assertTrue(self.ruta_pdf.is_file())

        contenido = self.ruta_pdf.read_bytes()

        self.assertTrue(contenido.startswith(b"%PDF-"))

        self.assertTrue(
            contenido.rstrip().endswith(b"%%EOF")
        )

        temporales = list(
            self.directorio.glob(".factura_*.pdf")
        )

        self.assertEqual(len(temporales), 0)

    def test_integracion_sin_datos_negocio(self):
        self.crear_factura_prueba()

        contenido_original = self.ruta_factura.read_bytes()

        elementos, paginas = (
            self.exportar_y_capturar_elementos()
        )

        bloques = self.obtener_bloques_negocio(elementos)

        self.assertEqual(bloques, [])

        self.assertEqual(paginas, 1)

        self.comprobar_pdf_generado()

        self.assertEqual(
            self.ruta_factura.read_bytes(),
            contenido_original
        )

    def test_integracion_visualizacion_desactivada(self):
        self.crear_factura_prueba()

        contenido_original = self.ruta_factura.read_bytes()

        self.configuracion["negocio"].update({
            "nombre": "Comercial Ejemplo SRL",
            "rnc": "123456789",
            "direccion": "Santo Domingo",
            "telefono": "809-555-0100",
            "correo": "contacto@example.com"
        })

        self.configuracion["pdf"]["mostrar_datos_negocio"] = False

        configuracion_original = deepcopy(self.configuracion)

        elementos, paginas = (
            self.exportar_y_capturar_elementos()
        )

        bloques = self.obtener_bloques_negocio(elementos)

        self.assertEqual(bloques, [])

        self.assertEqual(paginas, 1)

        self.comprobar_pdf_generado()

        self.assertEqual(
            self.configuracion,
            configuracion_original
        )

        self.assertEqual(
            self.ruta_factura.read_bytes(),
            contenido_original
        )

    def test_integracion_datos_negocio_parciales(self):
        self.crear_factura_prueba()

        contenido_original = self.ruta_factura.read_bytes()

        self.configuracion["negocio"].update({
            "nombre": "Comercial Ejemplo SRL",
            "rnc": "123456789"
        })

        self.configuracion["pdf"]["mostrar_datos_negocio"] = True

        configuracion_original = deepcopy(self.configuracion)

        elementos, paginas = (
            self.exportar_y_capturar_elementos()
        )

        bloques = self.obtener_bloques_negocio(elementos)

        self.assertEqual(len(bloques), 1)

        indice, textos = bloques[0]

        self.assertEqual(
            textos,
            [
                "DATOS DEL NEGOCIO",
                "Nombre: Comercial Ejemplo SRL",
                "RNC: 123456789"
            ]
        )

        self.assertEqual(paginas, 1)

        self.comprobar_pdf_generado()

        self.assertEqual(
            self.configuracion,
            configuracion_original
        )

        self.assertEqual(
            self.ruta_factura.read_bytes(),
            contenido_original
        )

    def test_integracion_datos_negocio_completos(self):
        self.crear_factura_prueba()

        contenido_original = self.ruta_factura.read_bytes()

        self.configuracion["negocio"].update({
            "nombre": "Comercial Ejemplo SRL",
            "rnc": "123456789",
            "direccion": "Santo Domingo",
            "telefono": "809-555-0100",
            "correo": "contacto@example.com"
        })

        self.configuracion["pdf"]["mostrar_datos_negocio"] = True

        configuracion_original = deepcopy(self.configuracion)

        elementos, paginas = (
            self.exportar_y_capturar_elementos()
        )

        bloques = self.obtener_bloques_negocio(elementos)

        self.assertEqual(len(bloques), 1)

        indice, textos = bloques[0]

        self.assertEqual(
            textos,
            [
                "DATOS DEL NEGOCIO",
                "Nombre: Comercial Ejemplo SRL",
                "RNC: 123456789",
                "Dirección: Santo Domingo",
                "Teléfono: 809-555-0100",
                "Correo: contacto@example.com"
            ]
        )

        self.assertEqual(paginas, 1)

        self.comprobar_pdf_generado()

        self.assertEqual(
            self.configuracion,
            configuracion_original
        )

        self.assertEqual(
            self.ruta_factura.read_bytes(),
            contenido_original
        )

    def test_integracion_ubicacion_bloque_negocio(self):
        self.crear_factura_prueba()

        contenido_original = self.ruta_factura.read_bytes()

        self.configuracion["negocio"].update({
            "nombre": "Comercial Ejemplo SRL",
            "rnc": "123456789"
        })

        self.configuracion["pdf"]["mostrar_datos_negocio"] = True

        configuracion_original = deepcopy(self.configuracion)

        elementos, paginas = (
            self.exportar_y_capturar_elementos()
        )

        bloques = self.obtener_bloques_negocio(elementos)

        self.assertEqual(len(bloques), 1)

        indice_negocio, textos = bloques[0]

        indices_encabezado = []
        indices_identificacion = []

        for indice, elemento in enumerate(elementos):

            if not isinstance(elemento, Table):
                continue

            for fila in elemento._cellvalues:
                for celda in fila:

                    if isinstance(celda, (list, tuple)):
                        contenido = celda
                    else:
                        contenido = [celda]

                    for parrafo in contenido:

                        if not isinstance(parrafo, Paragraph):
                            continue

                        texto = parrafo.getPlainText()

                        if texto == "FACTURA DE ITBIS":
                            indices_encabezado.append(indice)

                        if "factura_1" in texto:
                            indices_identificacion.append(indice)

        self.assertEqual(len(indices_encabezado), 1)
        self.assertEqual(len(indices_identificacion), 1)

        self.assertLess(
            indices_encabezado[0],
            indice_negocio
        )

        self.assertLess(
            indice_negocio,
            indices_identificacion[0]
        )

        self.assertEqual(paginas, 1)

        self.comprobar_pdf_generado()

        self.assertEqual(
            self.configuracion,
            configuracion_original
        )

        self.assertEqual(
            self.ruta_factura.read_bytes(),
            contenido_original
        )

    def test_integracion_caracteres_especiales(self):
        self.crear_factura_prueba()

        contenido_original = self.ruta_factura.read_bytes()

        self.configuracion["negocio"].update({
            "nombre": "Comercial A & B <SRL>",
            "direccion": "Plaza <Central> & Local 5"
        })

        self.configuracion["pdf"]["mostrar_datos_negocio"] = True

        configuracion_original = deepcopy(self.configuracion)

        elementos, paginas = (
            self.exportar_y_capturar_elementos()
        )

        bloques = self.obtener_bloques_negocio(elementos)

        self.assertEqual(len(bloques), 1)

        indice, textos = bloques[0]

        self.assertEqual(
            textos,
            [
                "DATOS DEL NEGOCIO",
                "Nombre: Comercial A & B <SRL>",
                "Dirección: Plaza <Central> & Local 5"
            ]
        )

        self.assertEqual(paginas, 1)

        self.comprobar_pdf_generado()

        self.assertEqual(
            self.configuracion,
            configuracion_original
        )

        self.assertEqual(
            self.ruta_factura.read_bytes(),
            contenido_original
        )

    def test_integracion_textos_longitud_maxima(self):
        self.crear_factura_prueba()

        contenido_original = self.ruta_factura.read_bytes()

        nombre = "N" * 100
        rnc = "123456789"
        direccion = "D" * 200
        telefono = "8" * 25
        correo = "a" * 242 + "@example.com"

        self.configuracion["negocio"].update({
            "nombre": nombre,
            "rnc": rnc,
            "direccion": direccion,
            "telefono": telefono,
            "correo": correo
        })

        self.configuracion["pdf"]["mostrar_datos_negocio"] = True

        configuracion_original = deepcopy(self.configuracion)

        elementos, paginas = (
            self.exportar_y_capturar_elementos()
        )

        bloques = self.obtener_bloques_negocio(elementos)

        self.assertEqual(len(bloques), 1)

        indice, textos = bloques[0]

        self.assertEqual(
            textos,
            [
                "DATOS DEL NEGOCIO",
                f"Nombre: {nombre}",
                f"RNC: {rnc}",
                f"Dirección: {direccion}",
                f"Teléfono: {telefono}",
                f"Correo: {correo}"
            ]
        )

        self.assertGreaterEqual(paginas, 1)

        self.comprobar_pdf_generado()

        self.assertEqual(
            self.configuracion,
            configuracion_original
        )

        self.assertEqual(
            self.ruta_factura.read_bytes(),
            contenido_original
        )

    def test_integracion_factura_multipagina(self):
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

        contenido_original = self.ruta_factura.read_bytes()

        datos = preparar_datos_factura(
            self.ruta_factura
        )

        self.assertIsNotNone(datos)

        self.assertEqual(
            len(datos["productos"]),
            50
        )

        self.assertEqual(
            datos["total"],
            Decimal("28109.00")
        )

        self.configuracion["negocio"].update({
            "nombre": "Comercial Ejemplo SRL",
            "rnc": "123456789",
            "direccion": "Santo Domingo",
            "telefono": "809-555-0100",
            "correo": "contacto@example.com"
        })

        self.configuracion["pdf"]["mostrar_datos_negocio"] = True

        configuracion_original = deepcopy(self.configuracion)

        elementos, paginas = (
            self.exportar_y_capturar_elementos()
        )

        bloques = self.obtener_bloques_negocio(elementos)

        self.assertEqual(len(bloques), 1)

        indice, textos = bloques[0]

        self.assertEqual(
            textos,
            [
                "DATOS DEL NEGOCIO",
                "Nombre: Comercial Ejemplo SRL",
                "RNC: 123456789",
                "Dirección: Santo Domingo",
                "Teléfono: 809-555-0100",
                "Correo: contacto@example.com"
            ]
        )

        self.assertGreaterEqual(paginas, 3)

        self.comprobar_pdf_generado()

        self.assertEqual(
            self.configuracion,
            configuracion_original
        )

        self.assertEqual(
            self.ruta_factura.read_bytes(),
            contenido_original
        )
