import json
import tempfile
import unittest

from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

import configuracion

from configuracion import (
    obtener_configuracion_predeterminada,
    validar_texto,
    validar_datos_negocio,
    validar_preferencias_pdf,
    validar_formato_ruta,
    validar_directorio,
    validar_preferencias_exportacion,
    validar_preferencias_generales,
    validar_configuracion,
    detectar_claves_duplicadas,
    cargar_configuracion,
    guardar_configuracion,
    restaurar_configuracion
)


# ==============================
# CONFIGURACION PREDETERMINADA
# ==============================

class TestConfiguracionPredeterminada(unittest.TestCase):

    def setUp(self):
        self.configuracion = obtener_configuracion_predeterminada()

    def test_estructura_principal(self):
        self.assertIsInstance(self.configuracion, dict)

        self.assertEqual(
            set(self.configuracion),
            {
                "version_esquema",
                "negocio",
                "pdf",
                "exportacion",
                "general"
            }
        )

    def test_version_esquema(self):
        self.assertIs(
            type(self.configuracion["version_esquema"]),
            int
        )

        self.assertEqual(
            self.configuracion["version_esquema"],
            1
        )

    def test_datos_negocio_predeterminados(self):
        self.assertEqual(
            self.configuracion["negocio"],
            {
                "nombre": "",
                "rnc": "",
                "direccion": "",
                "telefono": "",
                "correo": ""
            }
        )

    def test_preferencias_pdf_predeterminadas(self):
        self.assertEqual(
            self.configuracion["pdf"],
            {
                "mostrar_datos_negocio": True,
                "titulo": "FACTURA DE ITBIS",
                "mensaje_pie": ""
            }
        )

    def test_preferencias_exportacion_predeterminadas(self):
        self.assertEqual(
            self.configuracion["exportacion"],
            {
                "carpeta_pdf": "",
                "carpeta_csv": "exportaciones/",
                "abrir_pdf_automaticamente": False
            }
        )

    def test_preferencias_generales_predeterminadas(self):
        self.assertEqual(
            self.configuracion["general"],
            {
                "cantidad_inicial": 1,
                "descuento_inicial": "0"
            }
        )

    def test_configuracion_predeterminada_valida(self):
        with tempfile.TemporaryDirectory() as temporal:
            with patch(
                "configuracion.DIRECTORIO_PROYECTO",
                Path(temporal)
            ):
                self.assertTrue(
                    validar_configuracion(self.configuracion)
                )

    def test_diccionarios_independientes(self):
        segunda = obtener_configuracion_predeterminada()

        self.assertEqual(self.configuracion, segunda)
        self.assertIsNot(self.configuracion, segunda)

        for seccion in ("negocio", "pdf", "exportacion", "general"):
            with self.subTest(seccion=seccion):
                self.assertIsNot(
                    self.configuracion[seccion],
                    segunda[seccion]
                )

        self.configuracion["negocio"]["nombre"] = "Negocio de prueba"
        self.configuracion["pdf"]["titulo"] = "FACTURA MODIFICADA"
        self.configuracion["exportacion"]["abrir_pdf_automaticamente"] = True
        self.configuracion["general"]["cantidad_inicial"] = 5

        self.assertEqual(
            segunda,
            obtener_configuracion_predeterminada()
        )


# ==============================
# VALIDACION DE TEXTOS
# ==============================

class TestValidarTexto(unittest.TestCase):

    def test_texto_valido(self):
        self.assertTrue(
            validar_texto("Negocio de prueba", 100)
        )

    def test_texto_vacio_opcional(self):
        self.assertTrue(
            validar_texto("", 100)
        )

    def test_texto_obligatorio_vacio(self):
        for valor in ("", " ", "   "):
            with self.subTest(valor=valor):
                self.assertFalse(
                    validar_texto(valor, 100, obligatorio=True)
                )

    def test_tipos_invalidos(self):
        for valor in (None, 123, 1.5, True, [], {}):
            with self.subTest(valor=valor):
                self.assertFalse(
                    validar_texto(valor, 100)
                )

    def test_longitud_maxima_permitida(self):
        self.assertTrue(
            validar_texto("A" * 100, 100)
        )

    def test_longitud_maxima_excedida(self):
        self.assertFalse(
            validar_texto("A" * 101, 100)
        )

    def test_caracteres_de_control_rechazados(self):
        for caracter in (
            "\x00", "\t", "\n", "\r",
            "\x1f", "\x7f", "\x85", "\x9f"
        ):
            with self.subTest(caracter=repr(caracter)):
                self.assertFalse(
                    validar_texto("Texto" + caracter, 100)
                )

    def test_caracteres_unicode(self):
        self.assertTrue(
            validar_texto("Jos\u00e9 Mu\u00f1oz", 100)
        )

        for caracter in ("\ud800", "\udfff"):
            with self.subTest(caracter=repr(caracter)):
                self.assertFalse(
                    validar_texto("Texto" + caracter, 100)
                )


# ==============================
# VALIDACION DE DATOS DEL NEGOCIO
# ==============================

class TestValidarDatosNegocio(unittest.TestCase):

    def setUp(self):
        self.negocio = obtener_configuracion_predeterminada()["negocio"]

    def test_datos_predeterminados_validos(self):
        self.assertTrue(
            validar_datos_negocio(self.negocio)
        )

    def test_datos_personalizados_validos(self):
        self.negocio.update({
            "nombre": "Comercial de prueba",
            "rnc": "123456789",
            "direccion": "Santo Domingo",
            "telefono": "809-555-0100",
            "correo": "contacto@example.com"
        })

        self.assertTrue(
            validar_datos_negocio(self.negocio)
        )

    def test_tipos_invalidos(self):
        for valor in (None, [], "", 123, True):
            with self.subTest(valor=valor):
                self.assertFalse(
                    validar_datos_negocio(valor)
                )

    def test_campos_faltantes(self):
        for campo in self.negocio:
            with self.subTest(campo=campo):
                negocio = deepcopy(self.negocio)
                del negocio[campo]

                self.assertFalse(
                    validar_datos_negocio(negocio)
                )

    def test_campos_adicionales(self):
        self.negocio["campo_desconocido"] = "Prueba"

        self.assertFalse(
            validar_datos_negocio(self.negocio)
        )

    def test_nombre_longitud_maxima(self):
        self.negocio["nombre"] = "A" * 100
        self.assertTrue(validar_datos_negocio(self.negocio))

        self.negocio["nombre"] = "A" * 101
        self.assertFalse(validar_datos_negocio(self.negocio))

    def test_rnc_valido(self):
        for rnc in ("", "123456789", "001234567"):
            with self.subTest(rnc=rnc):
                self.negocio["rnc"] = rnc

                self.assertTrue(
                    validar_datos_negocio(self.negocio)
                )

    def test_rnc_invalido(self):
        for rnc in (
            "12345678",
            "1234567890",
            "12345ABCD",
            "123-45678",
            "12345678 ",
            "\u0661" * 9,
            123456789
        ):
            with self.subTest(rnc=rnc):
                self.negocio["rnc"] = rnc

                self.assertFalse(
                    validar_datos_negocio(self.negocio)
                )

    def test_direccion_longitud_maxima(self):
        self.negocio["direccion"] = "A" * 200
        self.assertTrue(validar_datos_negocio(self.negocio))

        self.negocio["direccion"] = "A" * 201
        self.assertFalse(validar_datos_negocio(self.negocio))

    def test_telefono_longitud_maxima(self):
        self.negocio["telefono"] = "1" * 25
        self.assertTrue(validar_datos_negocio(self.negocio))

        self.negocio["telefono"] = "1" * 26
        self.assertFalse(validar_datos_negocio(self.negocio))

    def test_correo_electronico(self):
        for correo in ("", "contacto@example.com"):
            with self.subTest(correo=correo):
                self.negocio["correo"] = correo

                self.assertTrue(
                    validar_datos_negocio(self.negocio)
                )

        for correo in (
            "contacto",
            "contacto@",
            "@example.com",
            "contacto@example",
            "contacto@@example.com",
            "contacto prueba@example.com",
            "a" * 250 + "@example.com"
        ):
            with self.subTest(correo=correo):
                self.negocio["correo"] = correo

                self.assertFalse(
                    validar_datos_negocio(self.negocio)
                )

    def test_campos_con_contenido_invalido(self):
        for campo in self.negocio:
            for valor in (None, True, 123, "Texto\n", "\ud800"):
                with self.subTest(campo=campo, valor=repr(valor)):
                    negocio = deepcopy(self.negocio)
                    negocio[campo] = valor

                    self.assertFalse(
                        validar_datos_negocio(negocio)
                    )


# ==============================
# VALIDACION DE PREFERENCIAS PDF
# ==============================

class TestValidarPreferenciasPDF(unittest.TestCase):

    def setUp(self):
        self.pdf = obtener_configuracion_predeterminada()["pdf"]

    def test_preferencias_predeterminadas_validas(self):
        self.assertTrue(
            validar_preferencias_pdf(self.pdf)
        )

    def test_preferencias_personalizadas_validas(self):
        self.pdf.update({
            "mostrar_datos_negocio": False,
            "titulo": "FACTURA COMERCIAL",
            "mensaje_pie": "Gracias por su compra."
        })

        self.assertTrue(
            validar_preferencias_pdf(self.pdf)
        )

    def test_tipos_invalidos(self):
        for valor in (None, [], "", 123, True):
            with self.subTest(valor=valor):
                self.assertFalse(
                    validar_preferencias_pdf(valor)
                )

    def test_campos_faltantes(self):
        for campo in self.pdf:
            with self.subTest(campo=campo):
                pdf = deepcopy(self.pdf)
                del pdf[campo]

                self.assertFalse(
                    validar_preferencias_pdf(pdf)
                )

    def test_campos_adicionales(self):
        self.pdf["campo_desconocido"] = "Prueba"

        self.assertFalse(
            validar_preferencias_pdf(self.pdf)
        )

    def test_mostrar_datos_negocio_booleano(self):
        for valor in (True, False):
            with self.subTest(valor=valor):
                self.pdf["mostrar_datos_negocio"] = valor

                self.assertTrue(
                    validar_preferencias_pdf(self.pdf)
                )

    def test_mostrar_datos_negocio_invalido(self):
        for valor in (None, 0, 1, "True", "False", [], {}):
            with self.subTest(valor=valor):
                self.pdf["mostrar_datos_negocio"] = valor

                self.assertFalse(
                    validar_preferencias_pdf(self.pdf)
                )

    def test_titulo_obligatorio(self):
        for titulo in ("", " ", "   "):
            with self.subTest(titulo=titulo):
                self.pdf["titulo"] = titulo

                self.assertFalse(
                    validar_preferencias_pdf(self.pdf)
                )

    def test_titulo_longitud_maxima(self):
        self.pdf["titulo"] = "A" * 60
        self.assertTrue(validar_preferencias_pdf(self.pdf))

        self.pdf["titulo"] = "A" * 61
        self.assertFalse(validar_preferencias_pdf(self.pdf))

    def test_mensaje_pie_opcional(self):
        for mensaje in ("", "Gracias por su compra."):
            with self.subTest(mensaje=mensaje):
                self.pdf["mensaje_pie"] = mensaje

                self.assertTrue(
                    validar_preferencias_pdf(self.pdf)
                )

    def test_mensaje_pie_longitud_maxima(self):
        self.pdf["mensaje_pie"] = "A" * 200
        self.assertTrue(validar_preferencias_pdf(self.pdf))

        self.pdf["mensaje_pie"] = "A" * 201
        self.assertFalse(validar_preferencias_pdf(self.pdf))

    def test_campos_texto_invalidos(self):
        for campo in ("titulo", "mensaje_pie"):
            for valor in (
                None, True, 123, [],
                "Texto\n", "Texto\x00", "\ud800"
            ):
                with self.subTest(campo=campo, valor=repr(valor)):
                    pdf = deepcopy(self.pdf)
                    pdf[campo] = valor

                    self.assertFalse(
                        validar_preferencias_pdf(pdf)
                    )


# ==============================
# VALIDACION DEL FORMATO DE RUTAS
# ==============================

class TestValidarFormatoRuta(unittest.TestCase):

    def test_rutas_relativas_validas(self):
        for ruta in ("exportaciones/", "reportes", "datos/pdf"):
            with self.subTest(ruta=ruta):
                self.assertTrue(validar_formato_ruta(ruta))

    def test_ruta_absoluta_valida(self):
        ruta = str(Path.cwd())
        self.assertTrue(validar_formato_ruta(ruta))

    def test_ruta_vacia_permitida(self):
        self.assertTrue(
            validar_formato_ruta("", permitir_vacio=True)
        )

    def test_ruta_vacia_no_permitida(self):
        self.assertFalse(validar_formato_ruta(""))

    def test_rutas_con_solo_espacios(self):
        for ruta in (" ", "   "):
            with self.subTest(ruta=ruta):
                self.assertFalse(
                    validar_formato_ruta(ruta, permitir_vacio=True)
                )

    def test_tipos_invalidos(self):
        for ruta in (None, 123, True, [], {}, Path("reportes")):
            with self.subTest(ruta=ruta):
                self.assertFalse(validar_formato_ruta(ruta))

    def test_caracteres_prohibidos(self):
        for caracter in (
            "\x00", "\t", "\n", "\r",
            "\x1f", "\x7f", "\x85",
            "\ud800", "\udfff"
        ):
            with self.subTest(caracter=repr(caracter)):
                self.assertFalse(
                    validar_formato_ruta("reportes" + caracter)
                )

    def test_rutas_con_espacios_y_unicode(self):
        for ruta in (
            "Mis documentos",
            "Exportaci\u00f3n",
            "Facturas del a\u00f1o"
        ):
            with self.subTest(ruta=ruta):
                self.assertTrue(validar_formato_ruta(ruta))


# ==============================
# VALIDACION DE DIRECTORIOS
# ==============================

class TestValidarDirectorio(unittest.TestCase):

    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)

        self.directorio = Path(temporal.name)

        parche = patch(
            "configuracion.DIRECTORIO_PROYECTO",
            self.directorio
        )

        parche.start()
        self.addCleanup(parche.stop)

        self.carpeta = self.directorio / "reportes"
        self.carpeta.mkdir()

        self.archivo = self.directorio / "archivo.txt"
        self.archivo.write_text("Prueba", encoding="utf-8")

    def test_directorio_absoluto_existente(self):
        self.assertTrue(
            validar_directorio(str(self.carpeta))
        )

    def test_directorio_relativo_existente(self):
        self.assertTrue(
            validar_directorio("reportes")
        )

    def test_directorio_inexistente(self):
        ruta = self.directorio / "inexistente"

        self.assertFalse(
            validar_directorio(str(ruta))
        )

        self.assertFalse(ruta.exists())

    def test_archivo_no_es_directorio(self):
        self.assertFalse(
            validar_directorio(str(self.archivo))
        )

        self.assertEqual(
            self.archivo.read_text(encoding="utf-8"),
            "Prueba"
        )

    def test_directorio_vacio_permitido(self):
        self.assertTrue(
            validar_directorio("", permitir_vacio=True)
        )

    def test_directorio_vacio_no_permitido(self):
        self.assertFalse(validar_directorio(""))

    def test_formato_invalido(self):
        for ruta in (None, 123, True, " ", "ruta\x00"):
            with self.subTest(ruta=ruta):
                self.assertFalse(validar_directorio(ruta))

    def test_error_acceso_directorio(self):
        with patch(
            "configuracion.Path.is_dir",
            side_effect=OSError("Error simulado")
        ):
            self.assertFalse(
                validar_directorio(str(self.carpeta))
            )


# ==============================
# VALIDACION DE EXPORTACION
# ==============================

class TestValidarPreferenciasExportacion(unittest.TestCase):

    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)

        self.directorio = Path(temporal.name)

        parche = patch(
            "configuracion.DIRECTORIO_PROYECTO",
            self.directorio
        )

        parche.start()
        self.addCleanup(parche.stop)

        self.exportacion = (
            obtener_configuracion_predeterminada()["exportacion"]
        )

        self.carpeta_pdf = self.directorio / "pdf"
        self.carpeta_csv = self.directorio / "csv"

        self.carpeta_pdf.mkdir()
        self.carpeta_csv.mkdir()

    def test_preferencias_predeterminadas_validas(self):
        self.assertTrue(
            validar_preferencias_exportacion(self.exportacion)
        )

    def test_preferencias_personalizadas_validas(self):
        self.exportacion.update({
            "carpeta_pdf": str(self.carpeta_pdf),
            "carpeta_csv": str(self.carpeta_csv),
            "abrir_pdf_automaticamente": True
        })

        self.assertTrue(
            validar_preferencias_exportacion(self.exportacion)
        )

    def test_tipos_invalidos(self):
        for valor in (None, [], "", 123, True):
            with self.subTest(valor=valor):
                self.assertFalse(
                    validar_preferencias_exportacion(valor)
                )

    def test_campos_faltantes(self):
        for campo in self.exportacion:
            with self.subTest(campo=campo):
                exportacion = deepcopy(self.exportacion)
                del exportacion[campo]

                self.assertFalse(
                    validar_preferencias_exportacion(exportacion)
                )

    def test_campos_adicionales(self):
        self.exportacion["campo_desconocido"] = "Prueba"

        self.assertFalse(
            validar_preferencias_exportacion(self.exportacion)
        )

    def test_carpeta_pdf_vacia_permitida(self):
        self.exportacion["carpeta_pdf"] = ""

        self.assertTrue(
            validar_preferencias_exportacion(self.exportacion)
        )

    def test_carpeta_csv_vacia_rechazada(self):
        self.exportacion["carpeta_csv"] = ""

        self.assertFalse(
            validar_preferencias_exportacion(self.exportacion)
        )

    def test_rutas_relativas_existentes(self):
        self.exportacion["carpeta_pdf"] = "pdf"
        self.exportacion["carpeta_csv"] = "csv"

        self.assertTrue(
            validar_preferencias_exportacion(self.exportacion)
        )

    def test_carpeta_pdf_inexistente(self):
        self.exportacion["carpeta_pdf"] = "pdf_inexistente"

        self.assertFalse(
            validar_preferencias_exportacion(self.exportacion)
        )

    def test_carpeta_csv_inexistente(self):
        self.exportacion["carpeta_csv"] = "csv_inexistente"

        self.assertFalse(
            validar_preferencias_exportacion(self.exportacion)
        )

    def test_carpeta_csv_predeterminada_inexistente(self):
        ruta = self.directorio / "exportaciones"

        self.assertFalse(ruta.exists())

        self.assertTrue(
            validar_preferencias_exportacion(self.exportacion)
        )

        self.assertFalse(ruta.exists())

    def test_carpeta_csv_predeterminada_existente(self):
        ruta = self.directorio / "exportaciones"
        ruta.mkdir()

        self.assertTrue(
            validar_preferencias_exportacion(self.exportacion)
        )

    def test_carpeta_csv_predeterminada_es_archivo(self):
        ruta = self.directorio / "exportaciones"
        ruta.write_text("Prueba", encoding="utf-8")

        self.assertFalse(
            validar_preferencias_exportacion(self.exportacion)
        )

        self.assertEqual(
            ruta.read_text(encoding="utf-8"),
            "Prueba"
        )

    def test_apertura_automatica_pdf(self):
        for valor in (True, False):
            with self.subTest(valor=valor):
                self.exportacion["abrir_pdf_automaticamente"] = valor

                self.assertTrue(
                    validar_preferencias_exportacion(self.exportacion)
                )

        for valor in (None, 0, 1, "True", [], {}):
            with self.subTest(valor=valor):
                self.exportacion["abrir_pdf_automaticamente"] = valor

                self.assertFalse(
                    validar_preferencias_exportacion(self.exportacion)
                )

    def test_validacion_sin_verificar_directorios(self):
        self.exportacion["carpeta_pdf"] = "pdf_inexistente"
        self.exportacion["carpeta_csv"] = "csv_inexistente"

        self.assertTrue(
            validar_preferencias_exportacion(
                self.exportacion,
                verificar_directorios=False
            )
        )

        self.assertFalse(
            validar_preferencias_exportacion(
                self.exportacion,
                verificar_directorios=True
            )
        )

    def test_rutas_invalidas_en_ambos_modos(self):
        for campo in ("carpeta_pdf", "carpeta_csv"):
            for valor in (None, True, 123, " ", "ruta\x00", "\ud800"):
                for verificar in (True, False):
                    with self.subTest(
                        campo=campo,
                        valor=repr(valor),
                        verificar=verificar
                    ):
                        exportacion = deepcopy(self.exportacion)
                        exportacion[campo] = valor

                        self.assertFalse(
                            validar_preferencias_exportacion(
                                exportacion,
                                verificar_directorios=verificar
                            )
                        )


# ==============================
# VALIDACION DE PREFERENCIAS GENERALES
# ==============================

class TestValidarPreferenciasGenerales(unittest.TestCase):

    def setUp(self):
        self.general = (
            obtener_configuracion_predeterminada()["general"]
        )

    def test_preferencias_predeterminadas_validas(self):
        self.assertTrue(
            validar_preferencias_generales(self.general)
        )

    def test_preferencias_personalizadas_validas(self):
        self.general.update({
            "cantidad_inicial": 5,
            "descuento_inicial": "12.50"
        })

        self.assertTrue(
            validar_preferencias_generales(self.general)
        )

    def test_tipos_invalidos(self):
        for valor in (None, [], "", 123, True):
            with self.subTest(valor=valor):
                self.assertFalse(
                    validar_preferencias_generales(valor)
                )

    def test_campos_faltantes(self):
        for campo in self.general:
            with self.subTest(campo=campo):
                general = deepcopy(self.general)
                del general[campo]

                self.assertFalse(
                    validar_preferencias_generales(general)
                )

    def test_campos_adicionales(self):
        self.general["campo_desconocido"] = "Prueba"

        self.assertFalse(
            validar_preferencias_generales(self.general)
        )

    def test_cantidad_inicial_valida(self):
        for cantidad in (1, 2, 10, 100, 1000):
            with self.subTest(cantidad=cantidad):
                self.general["cantidad_inicial"] = cantidad

                self.assertTrue(
                    validar_preferencias_generales(self.general)
                )

    def test_cantidad_cero_o_negativa(self):
        for cantidad in (0, -1, -10):
            with self.subTest(cantidad=cantidad):
                self.general["cantidad_inicial"] = cantidad

                self.assertFalse(
                    validar_preferencias_generales(self.general)
                )

    def test_cantidad_tipo_invalido(self):
        for cantidad in (None, True, False, 1.0, 2.5, "1", [], {}):
            with self.subTest(cantidad=cantidad):
                self.general["cantidad_inicial"] = cantidad

                self.assertFalse(
                    validar_preferencias_generales(self.general)
                )

    def test_descuento_limites_validos(self):
        for descuento in ("0", "0.00", "100", "100.00"):
            with self.subTest(descuento=descuento):
                self.general["descuento_inicial"] = descuento

                self.assertTrue(
                    validar_preferencias_generales(self.general)
                )

    def test_descuentos_decimales_validos(self):
        for descuento in (
            "0.01", "5", "5.25", "12.50", "99.99"
        ):
            with self.subTest(descuento=descuento):
                self.general["descuento_inicial"] = descuento

                self.assertTrue(
                    validar_preferencias_generales(self.general)
                )

    def test_descuento_fuera_de_rango(self):
        for descuento in (
            "-1", "-0.01", "100.01", "101", "999"
        ):
            with self.subTest(descuento=descuento):
                self.general["descuento_inicial"] = descuento

                self.assertFalse(
                    validar_preferencias_generales(self.general)
                )

    def test_descuento_tipo_invalido(self):
        for descuento in (None, True, False, 0, 5, 5.5, [], {}):
            with self.subTest(descuento=descuento):
                self.general["descuento_inicial"] = descuento

                self.assertFalse(
                    validar_preferencias_generales(self.general)
                )

    def test_descuento_formato_invalido(self):
        for descuento in (
            "", " ", " 5", "5 ", "5,25",
            "5%", "+5", "1e1", ".5", "5.",
            "5\n", "\u0665", "\ud800"
        ):
            with self.subTest(descuento=repr(descuento)):
                self.general["descuento_inicial"] = descuento

                self.assertFalse(
                    validar_preferencias_generales(self.general)
                )

    def test_descuento_no_finito(self):
        for descuento in (
            "NaN", "sNaN", "Infinity",
            "-Infinity", "inf", "-inf"
        ):
            with self.subTest(descuento=descuento):
                self.general["descuento_inicial"] = descuento

                self.assertFalse(
                    validar_preferencias_generales(self.general)
                )


# ==============================
# VALIDACION DE CONFIGURACION COMPLETA
# ==============================

class TestValidarConfiguracion(unittest.TestCase):

    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)

        self.directorio = Path(temporal.name)
        self.ruta = self.directorio / "configuracion.json"

        for campo, valor in (
            ("DIRECTORIO_PROYECTO", self.directorio),
            ("RUTA_CONFIGURACION", self.ruta)
        ):
            parche = patch.object(configuracion, campo, valor)
            parche.start()
            self.addCleanup(parche.stop)

        self.configuracion = obtener_configuracion_predeterminada()

    def test_configuracion_predeterminada_valida(self):
        self.assertTrue(
            validar_configuracion(self.configuracion)
        )

    def test_configuracion_personalizada_valida(self):
        carpeta_pdf = self.directorio / "pdf"
        carpeta_csv = self.directorio / "csv"

        carpeta_pdf.mkdir()
        carpeta_csv.mkdir()

        self.configuracion["negocio"].update({
            "nombre": "Comercial de prueba",
            "rnc": "123456789",
            "correo": "contacto@example.com"
        })

        self.configuracion["pdf"].update({
            "titulo": "FACTURA COMERCIAL",
            "mensaje_pie": "Gracias por su compra."
        })

        self.configuracion["exportacion"].update({
            "carpeta_pdf": str(carpeta_pdf),
            "carpeta_csv": str(carpeta_csv),
            "abrir_pdf_automaticamente": True
        })

        self.configuracion["general"].update({
            "cantidad_inicial": 5,
            "descuento_inicial": "10.50"
        })

        self.assertTrue(
            validar_configuracion(self.configuracion)
        )

    def test_tipos_invalidos(self):
        for valor in (None, [], "", 123, True):
            with self.subTest(valor=valor):
                self.assertFalse(
                    validar_configuracion(valor)
                )

    def test_campos_principales_faltantes(self):
        for campo in self.configuracion:
            with self.subTest(campo=campo):
                datos = deepcopy(self.configuracion)
                del datos[campo]

                self.assertFalse(
                    validar_configuracion(datos)
                )

    def test_campos_principales_adicionales(self):
        self.configuracion["campo_desconocido"] = "Prueba"

        self.assertFalse(
            validar_configuracion(self.configuracion)
        )

    def test_version_esquema_incompatible(self):
        for version in (0, -1, 2, 999):
            with self.subTest(version=version):
                self.configuracion["version_esquema"] = version

                self.assertFalse(
                    validar_configuracion(self.configuracion)
                )

    def test_version_esquema_tipo_invalido(self):
        for version in (None, True, False, "1", 1.0, [], {}):
            with self.subTest(version=version):
                self.configuracion["version_esquema"] = version

                self.assertFalse(
                    validar_configuracion(self.configuracion)
                )

    def test_secciones_con_tipos_invalidos(self):
        for seccion in ("negocio", "pdf", "exportacion", "general"):
            for valor in (None, [], "", 123, True):
                with self.subTest(seccion=seccion, valor=valor):
                    datos = deepcopy(self.configuracion)
                    datos[seccion] = valor

                    self.assertFalse(
                        validar_configuracion(datos)
                    )

    def test_datos_negocio_invalidos(self):
        self.configuracion["negocio"]["rnc"] = "123"

        self.assertFalse(
            validar_configuracion(self.configuracion)
        )

    def test_preferencias_pdf_invalidas(self):
        self.configuracion["pdf"]["titulo"] = ""

        self.assertFalse(
            validar_configuracion(self.configuracion)
        )

    def test_preferencias_exportacion_invalidas(self):
        self.configuracion["exportacion"]["carpeta_csv"] = ""

        for verificar in (True, False):
            with self.subTest(verificar=verificar):
                self.assertFalse(
                    validar_configuracion(
                        self.configuracion,
                        verificar_directorios=verificar
                    )
                )

    def test_preferencias_generales_invalidas(self):
        for campo, valor in (
            ("cantidad_inicial", 0),
            ("cantidad_inicial", True),
            ("descuento_inicial", "101"),
            ("descuento_inicial", "NaN")
        ):
            with self.subTest(campo=campo, valor=valor):
                datos = deepcopy(self.configuracion)
                datos["general"][campo] = valor

                self.assertFalse(
                    validar_configuracion(datos)
                )

    def test_modos_de_validacion(self):
        self.configuracion["exportacion"].update({
            "carpeta_pdf": "pdf_inexistente",
            "carpeta_csv": "csv_inexistente"
        })

        self.assertTrue(
            validar_configuracion(
                self.configuracion,
                verificar_directorios=False
            )
        )

        self.assertFalse(
            validar_configuracion(
                self.configuracion,
                verificar_directorios=True
            )
        )

    def test_validacion_sin_efectos_secundarios(self):
        original = deepcopy(self.configuracion)

        self.assertFalse(self.ruta.exists())

        self.assertTrue(
            validar_configuracion(self.configuracion)
        )

        self.assertTrue(
            validar_configuracion(
                self.configuracion,
                verificar_directorios=False
            )
        )

        self.assertEqual(self.configuracion, original)
        self.assertFalse(self.ruta.exists())

        self.assertEqual(
            list(self.directorio.iterdir()),
            []
        )


# ==============================
# DETECCION DE CLAVES JSON DUPLICADAS
# ==============================

class TestDetectarClavesDuplicadas(unittest.TestCase):

    def test_pares_vacios(self):
        self.assertEqual(
            detectar_claves_duplicadas([]),
            {}
        )

    def test_claves_unicas(self):
        pares = [
            ("nombre", "Negocio de prueba"),
            ("version", 1)
        ]

        self.assertEqual(
            detectar_claves_duplicadas(pares),
            {
                "nombre": "Negocio de prueba",
                "version": 1
            }
        )

    def test_claves_duplicadas_valores_diferentes(self):
        pares = [
            ("nombre", "Negocio A"),
            ("nombre", "Negocio B")
        ]

        with self.assertRaises(ValueError):
            detectar_claves_duplicadas(pares)

    def test_claves_duplicadas_valores_iguales(self):
        pares = [
            ("version", 1),
            ("version", 1)
        ]

        with self.assertRaises(ValueError):
            detectar_claves_duplicadas(pares)

    def test_json_claves_principales_duplicadas(self):
        contenido = '{"version": 1, "version": 2}'

        with self.assertRaises(ValueError):
            json.loads(
                contenido,
                object_pairs_hook=detectar_claves_duplicadas
            )

    def test_json_claves_internas_duplicadas(self):
        contenido = (
            '{"negocio": {"nombre": "A", "nombre": "B"}}'
        )

        with self.assertRaises(ValueError):
            json.loads(
                contenido,
                object_pairs_hook=detectar_claves_duplicadas
            )

    def test_json_claves_duplicadas_en_lista(self):
        contenido = '[{"nombre": "A", "nombre": "B"}]'

        with self.assertRaises(ValueError):
            json.loads(
                contenido,
                object_pairs_hook=detectar_claves_duplicadas
            )

    def test_json_misma_clave_en_objetos_diferentes(self):
        contenido = (
            '{"objeto_a": {"nombre": "A"}, '
            '"objeto_b": {"nombre": "B"}}'
        )

        resultado = json.loads(
            contenido,
            object_pairs_hook=detectar_claves_duplicadas
        )

        self.assertEqual(
            resultado,
            {
                "objeto_a": {"nombre": "A"},
                "objeto_b": {"nombre": "B"}
            }
        )


# ==============================
# CARGA DE CONFIGURACION JSON
# ==============================

class TestCargarConfiguracion(unittest.TestCase):

    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)

        self.directorio = Path(temporal.name)
        self.ruta = self.directorio / "configuracion.json"

        for campo, valor in (
            ("DIRECTORIO_PROYECTO", self.directorio),
            ("RUTA_CONFIGURACION", self.ruta)
        ):
            parche = patch.object(configuracion, campo, valor)
            parche.start()
            self.addCleanup(parche.stop)

        self.predeterminada = obtener_configuracion_predeterminada()

    def escribir_json(self, datos):
        self.ruta.write_text(
            json.dumps(
                datos,
                ensure_ascii=False,
                indent=4
            ),
            encoding="utf-8"
        )

    def test_cargar_archivo_predeterminado(self):
        self.escribir_json(self.predeterminada)

        datos, advertencia = cargar_configuracion(self.ruta)

        self.assertEqual(datos, self.predeterminada)
        self.assertIsNone(advertencia)

    def test_cargar_archivo_personalizado(self):
        personalizada = deepcopy(self.predeterminada)

        personalizada["negocio"].update({
            "nombre": "Comercial de prueba",
            "rnc": "123456789",
            "correo": "contacto@example.com"
        })

        personalizada["pdf"]["titulo"] = "FACTURA COMERCIAL"
        personalizada["general"]["cantidad_inicial"] = 5
        personalizada["general"]["descuento_inicial"] = "12.50"

        self.escribir_json(personalizada)

        datos, advertencia = cargar_configuracion(self.ruta)

        self.assertEqual(datos, personalizada)
        self.assertIsNone(advertencia)

    def test_cargar_archivo_con_unicode(self):
        personalizada = deepcopy(self.predeterminada)

        personalizada["negocio"]["nombre"] = (
            "Comercial Mu\u00f1oz"
        )

        personalizada["negocio"]["direccion"] = (
            "Rep\u00fablica Dominicana"
        )

        personalizada["pdf"]["mensaje_pie"] = (
            "Gracias por su atenci\u00f3n."
        )

        self.escribir_json(personalizada)

        datos, advertencia = cargar_configuracion(self.ruta)

        self.assertEqual(datos, personalizada)
        self.assertIsNone(advertencia)

    def test_cargar_ruta_como_texto(self):
        self.escribir_json(self.predeterminada)

        datos, advertencia = cargar_configuracion(str(self.ruta))

        self.assertEqual(datos, self.predeterminada)
        self.assertIsNone(advertencia)

    def test_cargar_ruta_predeterminada(self):
        self.escribir_json(self.predeterminada)

        datos, advertencia = cargar_configuracion()

        self.assertEqual(datos, self.predeterminada)
        self.assertIsNone(advertencia)

    def test_archivo_inexistente(self):
        self.assertFalse(self.ruta.exists())

        datos, advertencia = cargar_configuracion(self.ruta)

        self.assertEqual(datos, self.predeterminada)
        self.assertIsNone(advertencia)
        self.assertFalse(self.ruta.exists())

    def test_ruta_predeterminada_inexistente(self):
        datos, advertencia = cargar_configuracion()

        self.assertEqual(datos, self.predeterminada)
        self.assertIsNone(advertencia)
        self.assertFalse(self.ruta.exists())

    def test_cargas_independientes_sin_archivo(self):
        primera, advertencia_1 = cargar_configuracion()
        segunda, advertencia_2 = cargar_configuracion()

        self.assertIsNone(advertencia_1)
        self.assertIsNone(advertencia_2)

        self.assertEqual(primera, segunda)
        self.assertIsNot(primera, segunda)

        primera["negocio"]["nombre"] = "Modificado"
        primera["general"]["cantidad_inicial"] = 10

        self.assertEqual(segunda, self.predeterminada)
        self.assertFalse(self.ruta.exists())

    def test_carga_preserva_contenido_original(self):
        self.escribir_json(self.predeterminada)

        contenido_original = self.ruta.read_bytes()

        datos, advertencia = cargar_configuracion()

        self.assertEqual(datos, self.predeterminada)
        self.assertIsNone(advertencia)

        self.assertEqual(
            self.ruta.read_bytes(),
            contenido_original
        )

    def test_carga_no_genera_archivos_adicionales(self):
        self.escribir_json(self.predeterminada)

        datos, advertencia = cargar_configuracion()

        self.assertEqual(datos, self.predeterminada)
        self.assertIsNone(advertencia)

        self.assertEqual(
            list(self.directorio.iterdir()),
            [self.ruta]
        )

    def comprobar_carga_invalida(self):
        contenido_original = self.ruta.read_bytes()

        datos, advertencia = cargar_configuracion()

        self.assertEqual(datos, self.predeterminada)
        self.assertIsInstance(advertencia, str)
        self.assertTrue(advertencia.strip())

        self.assertEqual(
            self.ruta.read_bytes(),
            contenido_original
        )

        self.assertEqual(
            list(self.directorio.iterdir()),
            [self.ruta]
        )

    def test_archivo_vacio(self):
        self.ruta.write_text("", encoding="utf-8")
        self.comprobar_carga_invalida()

    def test_json_malformado(self):
        for contenido in (
            "{",
            '{"negocio":',
            '{"version_esquema": 1,}',
            "Contenido invalido"
        ):
            with self.subTest(contenido=contenido):
                self.ruta.write_text(
                    contenido,
                    encoding="utf-8"
                )

                self.comprobar_carga_invalida()

    def test_json_con_contenido_adicional(self):
        contenido = json.dumps(self.predeterminada)

        self.ruta.write_text(
            contenido + "\nContenido adicional",
            encoding="utf-8"
        )

        self.comprobar_carga_invalida()

    def test_archivo_utf8_invalido(self):
        self.ruta.write_bytes(b"\xff\xfe\xff")

        self.comprobar_carga_invalida()

    def test_json_clave_principal_duplicada(self):
        contenido = json.dumps(self.predeterminada)

        contenido = (
            '{"version_esquema": 1, ' + contenido[1:]
        )

        self.ruta.write_text(contenido, encoding="utf-8")

        self.comprobar_carga_invalida()

    def test_json_clave_interna_duplicada(self):
        contenido = json.dumps(self.predeterminada)

        contenido = contenido.replace(
            '"nombre": ""',
            '"nombre": "", "nombre": "Duplicado"',
            1
        )

        self.ruta.write_text(contenido, encoding="utf-8")

        self.comprobar_carga_invalida()

    def test_version_esquema_incompatible(self):
        for version in (0, -1, 2, 999):
            with self.subTest(version=version):
                datos = deepcopy(self.predeterminada)
                datos["version_esquema"] = version

                self.escribir_json(datos)
                self.comprobar_carga_invalida()

    def test_version_esquema_tipo_invalido(self):
        for version in (None, True, False, "1", 1.0):
            with self.subTest(version=version):
                datos = deepcopy(self.predeterminada)
                datos["version_esquema"] = version

                self.escribir_json(datos)
                self.comprobar_carga_invalida()

    def test_estructura_json_invalida(self):
        for datos in (None, [], "", 123, True, {}):
            with self.subTest(datos=datos):
                self.escribir_json(datos)
                self.comprobar_carga_invalida()

    def test_configuracion_con_campos_faltantes(self):
        for campo in self.predeterminada:
            with self.subTest(campo=campo):
                datos = deepcopy(self.predeterminada)
                del datos[campo]

                self.escribir_json(datos)
                self.comprobar_carga_invalida()

    def test_configuracion_con_campos_adicionales(self):
        datos = deepcopy(self.predeterminada)
        datos["campo_desconocido"] = "Prueba"

        self.escribir_json(datos)
        self.comprobar_carga_invalida()

    def test_configuracion_con_valores_invalidos(self):
        for seccion, campo, valor in (
            ("negocio", "rnc", "123"),
            ("negocio", "correo", "correo_invalido"),
            ("pdf", "titulo", ""),
            ("pdf", "mostrar_datos_negocio", 1),
            ("exportacion", "carpeta_csv", ""),
            ("general", "cantidad_inicial", 0),
            ("general", "descuento_inicial", "101"),
            ("general", "descuento_inicial", "NaN")
        ):
            with self.subTest(
                seccion=seccion,
                campo=campo,
                valor=valor
            ):
                datos = deepcopy(self.predeterminada)
                datos[seccion][campo] = valor

                self.escribir_json(datos)
                self.comprobar_carga_invalida()

    def comprobar_directorios_no_disponibles(self, personalizada):
        self.escribir_json(personalizada)

        contenido_original = self.ruta.read_bytes()
        archivos_originales = set(self.directorio.iterdir())

        datos, advertencia = cargar_configuracion()

        self.assertEqual(datos, personalizada)
        self.assertIsInstance(advertencia, str)
        self.assertIn("directorios", advertencia.lower())

        self.assertEqual(
            self.ruta.read_bytes(),
            contenido_original
        )

        self.assertEqual(
            set(self.directorio.iterdir()),
            archivos_originales
        )

    def test_directorio_pdf_no_disponible(self):
        personalizada = deepcopy(self.predeterminada)

        carpeta = self.directorio / "pdf_inexistente"

        personalizada["exportacion"]["carpeta_pdf"] = str(carpeta)

        self.comprobar_directorios_no_disponibles(personalizada)

        self.assertFalse(carpeta.exists())

    def test_directorio_csv_no_disponible(self):
        personalizada = deepcopy(self.predeterminada)

        carpeta = self.directorio / "csv_inexistente"

        personalizada["exportacion"]["carpeta_csv"] = str(carpeta)

        self.comprobar_directorios_no_disponibles(personalizada)

        self.assertFalse(carpeta.exists())

    def test_ambos_directorios_no_disponibles(self):
        personalizada = deepcopy(self.predeterminada)

        carpeta_pdf = self.directorio / "pdf_inexistente"
        carpeta_csv = self.directorio / "csv_inexistente"

        personalizada["exportacion"]["carpeta_pdf"] = str(carpeta_pdf)
        personalizada["exportacion"]["carpeta_csv"] = str(carpeta_csv)

        personalizada["negocio"]["nombre"] = "Comercial de prueba"
        personalizada["general"]["cantidad_inicial"] = 5

        self.comprobar_directorios_no_disponibles(personalizada)

        self.assertFalse(carpeta_pdf.exists())
        self.assertFalse(carpeta_csv.exists())

    def test_directorio_pdf_es_archivo(self):
        personalizada = deepcopy(self.predeterminada)

        archivo = self.directorio / "archivo_pdf.txt"
        archivo.write_text("Contenido original", encoding="utf-8")

        personalizada["exportacion"]["carpeta_pdf"] = str(archivo)

        self.comprobar_directorios_no_disponibles(personalizada)

        self.assertEqual(
            archivo.read_text(encoding="utf-8"),
            "Contenido original"
        )

    def test_directorio_csv_es_archivo(self):
        personalizada = deepcopy(self.predeterminada)

        archivo = self.directorio / "archivo_csv.txt"
        archivo.write_text("Contenido original", encoding="utf-8")

        personalizada["exportacion"]["carpeta_csv"] = str(archivo)

        self.comprobar_directorios_no_disponibles(personalizada)

        self.assertEqual(
            archivo.read_text(encoding="utf-8"),
            "Contenido original"
        )

    def test_directorio_csv_predeterminado_es_archivo(self):
        archivo = self.directorio / "exportaciones"
        archivo.write_text("Contenido original", encoding="utf-8")

        self.comprobar_directorios_no_disponibles(
            self.predeterminada
        )

        self.assertEqual(
            archivo.read_text(encoding="utf-8"),
            "Contenido original"
        )

    def test_error_permiso_lectura(self):
        self.escribir_json(self.predeterminada)
        contenido_original = self.ruta.read_bytes()

        with patch.object(
            configuracion.Path,
            "open",
            side_effect=PermissionError("Acceso denegado")
        ):
            datos, advertencia = cargar_configuracion()

        self.assertEqual(datos, self.predeterminada)
        self.assertIsInstance(advertencia, str)
        self.assertTrue(advertencia.strip())
        self.assertEqual(self.ruta.read_bytes(), contenido_original)
        self.assertEqual(list(self.directorio.iterdir()), [self.ruta])

    def test_error_lectura_sistema(self):
        self.escribir_json(self.predeterminada)
        contenido_original = self.ruta.read_bytes()

        with patch.object(
            configuracion.Path,
            "open",
            side_effect=OSError("Error de lectura")
        ):
            datos, advertencia = cargar_configuracion()

        self.assertEqual(datos, self.predeterminada)
        self.assertIsInstance(advertencia, str)
        self.assertTrue(advertencia.strip())
        self.assertEqual(self.ruta.read_bytes(), contenido_original)
        self.assertEqual(list(self.directorio.iterdir()), [self.ruta])

    def test_json_con_surrogado_unicode(self):
        personalizada = deepcopy(self.predeterminada)
        personalizada["negocio"]["nombre"] = "\ud800"

        self.ruta.write_text(
            json.dumps(personalizada, ensure_ascii=True),
            encoding="utf-8"
        )

        self.comprobar_carga_invalida()

    def test_json_con_constantes_no_finitas(self):
        for valor in (
            float("nan"),
            float("inf"),
            float("-inf")
        ):
            with self.subTest(valor=valor):
                personalizada = deepcopy(self.predeterminada)

                personalizada["general"]["descuento_inicial"] = valor

                self.escribir_json(personalizada)
                self.comprobar_carga_invalida()

    def test_recuperacion_archivo_danado(self):
        self.ruta.write_text("{", encoding="utf-8")

        self.comprobar_carga_invalida()

        personalizada = deepcopy(self.predeterminada)
        personalizada["negocio"]["nombre"] = "Negocio recuperado"

        self.escribir_json(personalizada)

        datos, advertencia = cargar_configuracion()

        self.assertEqual(datos, personalizada)
        self.assertIsNone(advertencia)

    def test_recuperacion_directorios_disponibles(self):
        personalizada = deepcopy(self.predeterminada)

        carpeta_pdf = self.directorio / "pdf"
        carpeta_csv = self.directorio / "csv"

        personalizada["exportacion"]["carpeta_pdf"] = str(carpeta_pdf)
        personalizada["exportacion"]["carpeta_csv"] = str(carpeta_csv)

        self.comprobar_directorios_no_disponibles(personalizada)

        contenido_original = self.ruta.read_bytes()

        carpeta_pdf.mkdir()
        carpeta_csv.mkdir()

        datos, advertencia = cargar_configuracion()

        self.assertEqual(datos, personalizada)
        self.assertIsNone(advertencia)
        self.assertEqual(self.ruta.read_bytes(), contenido_original)

    def test_cargas_independientes_con_archivo(self):
        self.escribir_json(self.predeterminada)
        contenido_original = self.ruta.read_bytes()

        primera, advertencia_1 = cargar_configuracion()
        segunda, advertencia_2 = cargar_configuracion()

        self.assertIsNone(advertencia_1)
        self.assertIsNone(advertencia_2)
        self.assertIsNot(primera, segunda)

        primera["negocio"]["nombre"] = "Modificado"
        primera["general"]["cantidad_inicial"] = 20

        self.assertEqual(segunda, self.predeterminada)
        self.assertEqual(self.ruta.read_bytes(), contenido_original)

    def test_carga_preserva_archivos_ajenos(self):
        factura = self.directorio / "factura_1.txt"
        factura.write_bytes(b"Factura de prueba")

        archivo = self.directorio / "otro_archivo.txt"
        archivo.write_bytes(b"Contenido independiente")

        self.escribir_json(self.predeterminada)

        originales = {
            ruta.name: ruta.read_bytes()
            for ruta in self.directorio.iterdir()
        }

        datos, advertencia = cargar_configuracion()

        self.assertEqual(datos, self.predeterminada)
        self.assertIsNone(advertencia)

        actuales = {
            ruta.name: ruta.read_bytes()
            for ruta in self.directorio.iterdir()
        }

        self.assertEqual(actuales, originales)


# ==============================
# GUARDADO DE CONFIGURACION JSON
# ==============================

class TestGuardarConfiguracion(unittest.TestCase):

    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)

        self.directorio = Path(temporal.name)
        self.ruta = self.directorio / "configuracion.json"

        for campo, valor in (
            ("DIRECTORIO_PROYECTO", self.directorio),
            ("RUTA_CONFIGURACION", self.ruta)
        ):
            parche = patch.object(configuracion, campo, valor)
            parche.start()
            self.addCleanup(parche.stop)

        self.predeterminada = obtener_configuracion_predeterminada()

    def leer_json(self):
        return json.loads(
            self.ruta.read_text(encoding="utf-8")
        )

    def test_guardar_configuracion_predeterminada(self):
        self.assertFalse(self.ruta.exists())

        resultado, error = guardar_configuracion(
            self.predeterminada,
            self.ruta
        )

        self.assertTrue(resultado)
        self.assertIsNone(error)
        self.assertTrue(self.ruta.is_file())
        self.assertEqual(self.leer_json(), self.predeterminada)

    def test_guardar_configuracion_personalizada(self):
        personalizada = deepcopy(self.predeterminada)

        personalizada["negocio"].update({
            "nombre": "Comercial de prueba",
            "rnc": "123456789",
            "correo": "contacto@example.com"
        })

        personalizada["pdf"]["titulo"] = "FACTURA COMERCIAL"
        personalizada["general"]["cantidad_inicial"] = 5
        personalizada["general"]["descuento_inicial"] = "12.50"

        resultado, error = guardar_configuracion(
            personalizada,
            self.ruta
        )

        self.assertTrue(resultado)
        self.assertIsNone(error)
        self.assertEqual(self.leer_json(), personalizada)

    def test_guardar_ruta_predeterminada(self):
        resultado, error = guardar_configuracion(
            self.predeterminada
        )

        self.assertTrue(resultado)
        self.assertIsNone(error)
        self.assertTrue(self.ruta.is_file())
        self.assertEqual(self.leer_json(), self.predeterminada)

    def test_guardar_ruta_como_texto(self):
        resultado, error = guardar_configuracion(
            self.predeterminada,
            str(self.ruta)
        )

        self.assertTrue(resultado)
        self.assertIsNone(error)
        self.assertEqual(self.leer_json(), self.predeterminada)

    def test_guardar_configuracion_unicode(self):
        personalizada = deepcopy(self.predeterminada)

        personalizada["negocio"]["nombre"] = (
            "Comercial Mu\u00f1oz"
        )

        personalizada["negocio"]["direccion"] = (
            "Rep\u00fablica Dominicana"
        )

        resultado, error = guardar_configuracion(personalizada)

        self.assertTrue(resultado)
        self.assertIsNone(error)
        self.assertEqual(self.leer_json(), personalizada)

        contenido = self.ruta.read_bytes()

        self.assertIn(
            "Comercial Mu\u00f1oz".encode("utf-8"),
            contenido
        )

        self.assertIn(
            "Rep\u00fablica Dominicana".encode("utf-8"),
            contenido
        )

    def test_guardar_formato_json(self):
        resultado, error = guardar_configuracion(
            self.predeterminada
        )

        self.assertTrue(resultado)
        self.assertIsNone(error)

        contenido = self.ruta.read_text(encoding="utf-8")

        esperado = json.dumps(
            self.predeterminada,
            ensure_ascii=False,
            indent=4,
            allow_nan=False
        ) + "\n"

        self.assertEqual(contenido, esperado)

    def test_guardar_no_modifica_diccionario_original(self):
        original = deepcopy(self.predeterminada)

        resultado, error = guardar_configuracion(
            self.predeterminada
        )

        self.assertTrue(resultado)
        self.assertIsNone(error)
        self.assertEqual(self.predeterminada, original)

    def test_guardar_no_deja_archivos_temporales(self):
        resultado, error = guardar_configuracion(
            self.predeterminada
        )

        self.assertTrue(resultado)
        self.assertIsNone(error)

        self.assertEqual(
            list(self.directorio.iterdir()),
            [self.ruta]
        )

    def test_guardar_no_crea_directorio_exportaciones(self):
        carpeta = self.directorio / "exportaciones"

        self.assertFalse(carpeta.exists())

        resultado, error = guardar_configuracion(
            self.predeterminada
        )

        self.assertTrue(resultado)
        self.assertIsNone(error)
        self.assertFalse(carpeta.exists())

    def test_guardar_y_cargar_configuracion(self):
        personalizada = deepcopy(self.predeterminada)

        personalizada["negocio"]["nombre"] = "Negocio de prueba"
        personalizada["general"]["cantidad_inicial"] = 3
        personalizada["general"]["descuento_inicial"] = "7.25"

        resultado, error = guardar_configuracion(personalizada)

        self.assertTrue(resultado)
        self.assertIsNone(error)

        datos, advertencia = cargar_configuracion()

        self.assertEqual(datos, personalizada)
        self.assertIsNone(advertencia)

    def preparar_archivo_existente(self):
        resultado, error = guardar_configuracion(
            self.predeterminada
        )

        self.assertTrue(resultado)
        self.assertIsNone(error)

        return self.ruta.read_bytes()

    def test_actualizar_datos_negocio(self):
        contenido_original = self.preparar_archivo_existente()

        personalizada = deepcopy(self.predeterminada)

        personalizada["negocio"].update({
            "nombre": "Comercial actualizado",
            "rnc": "123456789",
            "direccion": "Santo Domingo",
            "telefono": "809-555-0100",
            "correo": "ventas@example.com"
        })

        resultado, error = guardar_configuracion(personalizada)

        self.assertTrue(resultado)
        self.assertIsNone(error)
        self.assertEqual(self.leer_json(), personalizada)
        self.assertNotEqual(
            self.ruta.read_bytes(),
            contenido_original
        )

    def test_actualizar_preferencias_pdf(self):
        self.preparar_archivo_existente()

        personalizada = deepcopy(self.predeterminada)

        personalizada["pdf"].update({
            "mostrar_datos_negocio": False,
            "titulo": "FACTURA COMERCIAL",
            "mensaje_pie": "Gracias por su compra."
        })

        resultado, error = guardar_configuracion(personalizada)

        self.assertTrue(resultado)
        self.assertIsNone(error)
        self.assertEqual(self.leer_json(), personalizada)

    def test_actualizar_preferencias_exportacion(self):
        self.preparar_archivo_existente()

        carpeta_pdf = self.directorio / "pdf"
        carpeta_csv = self.directorio / "csv"

        carpeta_pdf.mkdir()
        carpeta_csv.mkdir()

        personalizada = deepcopy(self.predeterminada)

        personalizada["exportacion"].update({
            "carpeta_pdf": str(carpeta_pdf),
            "carpeta_csv": str(carpeta_csv),
            "abrir_pdf_automaticamente": True
        })

        resultado, error = guardar_configuracion(personalizada)

        self.assertTrue(resultado)
        self.assertIsNone(error)
        self.assertEqual(self.leer_json(), personalizada)

        self.assertTrue(carpeta_pdf.is_dir())
        self.assertTrue(carpeta_csv.is_dir())

    def test_actualizar_preferencias_generales(self):
        self.preparar_archivo_existente()

        personalizada = deepcopy(self.predeterminada)

        personalizada["general"].update({
            "cantidad_inicial": 10,
            "descuento_inicial": "15.75"
        })

        resultado, error = guardar_configuracion(personalizada)

        self.assertTrue(resultado)
        self.assertIsNone(error)
        self.assertEqual(self.leer_json(), personalizada)

    def test_actualizaciones_consecutivas(self):
        self.preparar_archivo_existente()

        for numero in range(1, 6):
            with self.subTest(numero=numero):
                personalizada = deepcopy(self.predeterminada)

                personalizada["negocio"]["nombre"] = (
                    f"Negocio {numero}"
                )

                personalizada["general"]["cantidad_inicial"] = numero

                resultado, error = guardar_configuracion(
                    personalizada
                )

                self.assertTrue(resultado)
                self.assertIsNone(error)
                self.assertEqual(self.leer_json(), personalizada)

                self.assertEqual(
                    list(self.directorio.iterdir()),
                    [self.ruta]
                )

    def test_actualizar_con_configuracion_identica(self):
        contenido_original = self.preparar_archivo_existente()

        resultado, error = guardar_configuracion(
            self.predeterminada
        )

        self.assertTrue(resultado)
        self.assertIsNone(error)

        self.assertEqual(
            self.ruta.read_bytes(),
            contenido_original
        )

    def test_actualizar_con_configuracion_mas_corta(self):
        personalizada = deepcopy(self.predeterminada)

        personalizada["negocio"]["nombre"] = "A" * 100
        personalizada["negocio"]["direccion"] = "B" * 200
        personalizada["pdf"]["mensaje_pie"] = "C" * 200

        resultado, error = guardar_configuracion(personalizada)

        self.assertTrue(resultado)
        self.assertIsNone(error)

        tamano_original = self.ruta.stat().st_size

        resultado, error = guardar_configuracion(
            self.predeterminada
        )

        self.assertTrue(resultado)
        self.assertIsNone(error)
        self.assertEqual(self.leer_json(), self.predeterminada)

        self.assertLess(
            self.ruta.stat().st_size,
            tamano_original
        )

    def test_actualizar_y_cargar_ultima_configuracion(self):
        self.preparar_archivo_existente()

        personalizada = deepcopy(self.predeterminada)

        personalizada["negocio"]["nombre"] = "Negocio actualizado"
        personalizada["pdf"]["titulo"] = "FACTURA ACTUALIZADA"
        personalizada["general"]["cantidad_inicial"] = 8

        resultado, error = guardar_configuracion(personalizada)

        self.assertTrue(resultado)
        self.assertIsNone(error)

        datos, advertencia = cargar_configuracion()

        self.assertEqual(datos, personalizada)
        self.assertIsNone(advertencia)

        self.assertEqual(
            list(self.directorio.iterdir()),
            [self.ruta]
        )

    def comprobar_guardado_rechazado(self, datos, ruta=None):
        originales = {
            archivo.name: archivo.read_bytes()
            for archivo in self.directorio.iterdir()
            if archivo.is_file()
        }

        elementos_originales = set(self.directorio.iterdir())

        resultado, error = guardar_configuracion(datos, ruta)

        self.assertFalse(resultado)
        self.assertIsInstance(error, str)
        self.assertTrue(error.strip())

        actuales = {
            archivo.name: archivo.read_bytes()
            for archivo in self.directorio.iterdir()
            if archivo.is_file()
        }

        self.assertEqual(actuales, originales)

        self.assertEqual(
            set(self.directorio.iterdir()),
            elementos_originales
        )

    def test_rechazar_estructura_invalida_sin_archivo(self):
        for datos in (None, [], "", 123, True, {}):
            with self.subTest(datos=datos):
                self.comprobar_guardado_rechazado(datos)
                self.assertFalse(self.ruta.exists())

    def test_rechazar_estructura_invalida_con_archivo(self):
        self.preparar_archivo_existente()

        for datos in (None, [], "", 123, True, {}):
            with self.subTest(datos=datos):
                self.comprobar_guardado_rechazado(datos)

    def test_rechazar_version_esquema_invalida(self):
        self.preparar_archivo_existente()

        for version in (0, 2, 999, True, "1", 1.0):
            with self.subTest(version=version):
                datos = deepcopy(self.predeterminada)
                datos["version_esquema"] = version

                self.comprobar_guardado_rechazado(datos)

    def test_rechazar_campos_faltantes(self):
        self.preparar_archivo_existente()

        for campo in self.predeterminada:
            with self.subTest(campo=campo):
                datos = deepcopy(self.predeterminada)
                del datos[campo]

                self.comprobar_guardado_rechazado(datos)

    def test_rechazar_campos_adicionales(self):
        self.preparar_archivo_existente()

        datos = deepcopy(self.predeterminada)
        datos["campo_desconocido"] = "Prueba"

        self.comprobar_guardado_rechazado(datos)

    def test_rechazar_valores_invalidos_sin_archivo(self):
        for seccion, campo, valor in (
            ("negocio", "rnc", "123"),
            ("negocio", "correo", "correo_invalido"),
            ("pdf", "titulo", ""),
            ("general", "cantidad_inicial", 0),
            ("general", "descuento_inicial", "101")
        ):
            with self.subTest(seccion=seccion, campo=campo):
                datos = deepcopy(self.predeterminada)
                datos[seccion][campo] = valor

                self.comprobar_guardado_rechazado(datos)
                self.assertFalse(self.ruta.exists())

    def test_rechazar_valores_invalidos_con_archivo(self):
        self.preparar_archivo_existente()

        for seccion, campo, valor in (
            ("negocio", "nombre", "A" * 101),
            ("negocio", "rnc", "123"),
            ("negocio", "correo", "correo_invalido"),
            ("pdf", "titulo", ""),
            ("pdf", "mostrar_datos_negocio", 1),
            ("exportacion", "carpeta_csv", ""),
            ("general", "cantidad_inicial", True),
            ("general", "descuento_inicial", "NaN"),
            ("general", "descuento_inicial", "101")
        ):
            with self.subTest(seccion=seccion, campo=campo):
                datos = deepcopy(self.predeterminada)
                datos[seccion][campo] = valor

                self.comprobar_guardado_rechazado(datos)

    def test_rechazar_directorios_exportacion_inexistentes(self):
        self.preparar_archivo_existente()

        for campo in ("carpeta_pdf", "carpeta_csv"):
            with self.subTest(campo=campo):
                datos = deepcopy(self.predeterminada)

                carpeta = self.directorio / "inexistente"

                datos["exportacion"][campo] = str(carpeta)

                self.comprobar_guardado_rechazado(datos)
                self.assertFalse(carpeta.exists())

    def test_rechazar_directorio_exportacion_es_archivo(self):
        self.preparar_archivo_existente()

        archivo = self.directorio / "archivo.txt"
        archivo.write_bytes(b"Contenido original")

        for campo in ("carpeta_pdf", "carpeta_csv"):
            with self.subTest(campo=campo):
                datos = deepcopy(self.predeterminada)

                datos["exportacion"][campo] = str(archivo)

                self.comprobar_guardado_rechazado(datos)

    def test_rechazar_ruta_padre_inexistente(self):
        carpeta = self.directorio / "inexistente"
        destino = carpeta / "configuracion.json"

        self.comprobar_guardado_rechazado(
            self.predeterminada,
            destino
        )

        self.assertFalse(carpeta.exists())
        self.assertFalse(destino.exists())

    def test_rechazar_extensiones_invalidas(self):
        self.preparar_archivo_existente()

        for nombre in (
            "configuracion.txt",
            "configuracion.csv",
            "configuracion.pdf",
            "configuracion"
        ):
            with self.subTest(nombre=nombre):
                destino = self.directorio / nombre

                self.comprobar_guardado_rechazado(
                    self.predeterminada,
                    destino
                )

                self.assertFalse(destino.exists())

    def test_rechazar_ruta_con_tipo_invalido(self):
        self.preparar_archivo_existente()

        for ruta in (123, True, [], {}):
            with self.subTest(ruta=ruta):
                self.comprobar_guardado_rechazado(
                    self.predeterminada,
                    ruta
                )

    def test_fallo_creacion_archivo_temporal(self):
        self.preparar_archivo_existente()

        contenido_original = self.ruta.read_bytes()

        with patch.object(
            configuracion.tempfile,
            "NamedTemporaryFile",
            side_effect=OSError("Error de creacion")
        ):
            resultado, error = guardar_configuracion(
                self.predeterminada
            )

        self.assertFalse(resultado)
        self.assertIsInstance(error, str)
        self.assertTrue(error.strip())

        self.assertEqual(
            self.ruta.read_bytes(),
            contenido_original
        )

        self.assertEqual(
            list(self.directorio.iterdir()),
            [self.ruta]
        )

    def test_fallo_escritura_json(self):
        self.preparar_archivo_existente()

        contenido_original = self.ruta.read_bytes()

        with patch.object(
            configuracion.json,
            "dump",
            side_effect=OSError("Error de escritura")
        ):
            resultado, error = guardar_configuracion(
                self.predeterminada
            )

        self.assertFalse(resultado)
        self.assertIsInstance(error, str)
        self.assertTrue(error.strip())

        self.assertEqual(
            self.ruta.read_bytes(),
            contenido_original
        )

        self.assertEqual(
            list(self.directorio.iterdir()),
            [self.ruta]
        )

    def test_fallo_escritura_salto_linea(self):
        self.preparar_archivo_existente()

        contenido_original = self.ruta.read_bytes()

        clase_temporal = configuracion.tempfile.NamedTemporaryFile

        with patch.object(
            configuracion.tempfile,
            "NamedTemporaryFile",
            wraps=clase_temporal
        ) as temporal:

            with patch.object(
                configuracion.os,
                "fsync",
                side_effect=OSError("Error de sincronizacion")
            ):
                resultado, error = guardar_configuracion(
                    self.predeterminada
                )

        self.assertFalse(resultado)
        self.assertIsInstance(error, str)
        self.assertTrue(error.strip())

        self.assertEqual(
            self.ruta.read_bytes(),
            contenido_original
        )

        self.assertEqual(
            list(self.directorio.iterdir()),
            [self.ruta]
        )

    def test_fallo_flush(self):
        self.preparar_archivo_existente()

        contenido_original = self.ruta.read_bytes()

        fabrica_original = (
            configuracion.tempfile.NamedTemporaryFile
        )

        class TemporalConFlushFallido:

            def __init__(self, *args, **kwargs):
                self.temporal = fabrica_original(
                    *args,
                    **kwargs
                )

                self.name = self.temporal.name

            def __enter__(self):
                self.temporal.__enter__()
                return self

            def __exit__(self, *args):
                return self.temporal.__exit__(*args)

            def write(self, contenido):
                return self.temporal.write(contenido)

            def fileno(self):
                return self.temporal.fileno()

            def flush(self):
                raise OSError("Error de flush")

        with patch.object(
            configuracion.tempfile,
            "NamedTemporaryFile",
            side_effect=TemporalConFlushFallido
        ):
            resultado, error = guardar_configuracion(
                self.predeterminada
            )

        self.assertFalse(resultado)
        self.assertIsInstance(error, str)
        self.assertTrue(error.strip())

        self.assertEqual(
            self.ruta.read_bytes(),
            contenido_original
        )

        self.assertEqual(
            list(self.directorio.iterdir()),
            [self.ruta]
        )
    def test_fallo_fsync(self):
        self.preparar_archivo_existente()

        contenido_original = self.ruta.read_bytes()

        with patch.object(
            configuracion.os,
            "fsync",
            side_effect=OSError("Error fsync")
        ):
            resultado, error = guardar_configuracion(
                self.predeterminada
            )

        self.assertFalse(resultado)
        self.assertIsInstance(error, str)
        self.assertTrue(error.strip())

        self.assertEqual(
            self.ruta.read_bytes(),
            contenido_original
        )

        self.assertEqual(
            list(self.directorio.iterdir()),
            [self.ruta]
        )

    def test_fallo_os_replace(self):
        self.preparar_archivo_existente()

        contenido_original = self.ruta.read_bytes()

        with patch.object(
            configuracion.os,
            "replace",
            side_effect=OSError("Error de reemplazo")
        ):
            resultado, error = guardar_configuracion(
                self.predeterminada
            )

        self.assertFalse(resultado)
        self.assertIsInstance(error, str)
        self.assertTrue(error.strip())

        self.assertEqual(
            self.ruta.read_bytes(),
            contenido_original
        )

        self.assertEqual(
            list(self.directorio.iterdir()),
            [self.ruta]
        )

    def test_fallo_reemplazo_sin_archivo_original(self):
        self.assertFalse(self.ruta.exists())

        with patch.object(
            configuracion.os,
            "replace",
            side_effect=OSError("Error de reemplazo")
        ):
            resultado, error = guardar_configuracion(
                self.predeterminada
            )

        self.assertFalse(resultado)
        self.assertIsInstance(error, str)
        self.assertTrue(error.strip())

        self.assertFalse(self.ruta.exists())

        self.assertEqual(
            list(self.directorio.iterdir()),
            []
        )

    def test_fallo_reemplazo_conserva_archivos_ajenos(self):
        self.preparar_archivo_existente()

        factura = self.directorio / "factura_1.txt"
        factura.write_bytes(b"Factura original")

        contenido_original = self.ruta.read_bytes()

        with patch.object(
            configuracion.os,
            "replace",
            side_effect=OSError("Error de reemplazo")
        ):
            resultado, error = guardar_configuracion(
                self.predeterminada
            )

        self.assertFalse(resultado)
        self.assertIsInstance(error, str)

        self.assertEqual(
            self.ruta.read_bytes(),
            contenido_original
        )

        self.assertEqual(
            factura.read_bytes(),
            b"Factura original"
        )

        self.assertEqual(
            {archivo.name for archivo in self.directorio.iterdir()},
            {"configuracion.json", "factura_1.txt"}
        )

    def test_conservar_temporales_ajenos_tras_guardado(self):
        temporal_ajeno = (
            self.directorio / ".configuracion_ajeno.tmp"
        )

        temporal_ajeno.write_text(
            "Temporal ajeno",
            encoding="utf-8"
        )

        resultado, error = guardar_configuracion(
            self.predeterminada
        )

        self.assertTrue(resultado)
        self.assertIsNone(error)
        self.assertTrue(self.ruta.is_file())
        self.assertTrue(temporal_ajeno.is_file())

        self.assertEqual(
            temporal_ajeno.read_text(encoding="utf-8"),
            "Temporal ajeno"
        )

        self.assertEqual(
            {archivo.name for archivo in self.directorio.iterdir()},
            {"configuracion.json", ".configuracion_ajeno.tmp"}
        )

    def test_conservar_temporales_ajenos_tras_fallo(self):
        self.preparar_archivo_existente()

        temporal_ajeno = (
            self.directorio / ".configuracion_anterior.tmp"
        )

        temporal_ajeno.write_text(
            "Temporal anterior",
            encoding="utf-8"
        )

        contenido_original = self.ruta.read_bytes()

        with patch.object(
            configuracion.os,
            "replace",
            side_effect=OSError("Error de reemplazo")
        ):
            resultado, error = guardar_configuracion(
                self.predeterminada
            )

        self.assertFalse(resultado)
        self.assertIsInstance(error, str)

        self.assertEqual(
            self.ruta.read_bytes(),
            contenido_original
        )

        self.assertTrue(temporal_ajeno.is_file())

        self.assertEqual(
            temporal_ajeno.read_text(encoding="utf-8"),
            "Temporal anterior"
        )

        self.assertEqual(
            {archivo.name for archivo in self.directorio.iterdir()},
            {"configuracion.json", ".configuracion_anterior.tmp"}
        )

    def test_fallo_limpieza_temporal_registra_advertencia(self):
        self.preparar_archivo_existente()

        contenido_original = self.ruta.read_bytes()

        unlink_original = configuracion.Path.unlink

        def fallar_limpieza(ruta, missing_ok=False):
            if (
                ruta.name.startswith(configuracion.PREFIJO_TEMPORAL)
                and ruta.name.endswith(configuracion.SUFIJO_TEMPORAL)
            ):
                raise OSError("Error de limpieza")

            return unlink_original(
                ruta,
                missing_ok=missing_ok
            )

        with patch.object(
            configuracion.os,
            "replace",
            side_effect=OSError("Error de reemplazo")
        ):
            with patch.object(
                configuracion.Path,
                "unlink",
                autospec=True,
                side_effect=fallar_limpieza
            ):
                with patch("builtins.print") as imprimir:
                    resultado, error = guardar_configuracion(
                        self.predeterminada
                    )

        self.assertFalse(resultado)
        self.assertIsInstance(error, str)
        self.assertTrue(error.strip())

        self.assertEqual(
            self.ruta.read_bytes(),
            contenido_original
        )

        temporales = [
            archivo
            for archivo in self.directorio.iterdir()
            if (
                archivo.name.startswith(configuracion.PREFIJO_TEMPORAL)
                and archivo.name.endswith(configuracion.SUFIJO_TEMPORAL)
            )
        ]

        self.assertEqual(len(temporales), 1)

        imprimir.assert_called_once()

        mensaje = str(imprimir.call_args)

        self.assertIn("No se pudo eliminar", mensaje)
        self.assertIn("Error de limpieza", mensaje)

        unlink_original(temporales[0], missing_ok=True)

        self.assertEqual(
            list(self.directorio.iterdir()),
            [self.ruta]
        )


# ==============================
# RESTAURACION DE CONFIGURACION
# ==============================

class TestRestaurarConfiguracion(unittest.TestCase):

    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)

        self.directorio = Path(temporal.name)
        self.ruta = self.directorio / "configuracion.json"

        for campo, valor in (
            ("DIRECTORIO_PROYECTO", self.directorio),
            ("RUTA_CONFIGURACION", self.ruta)
        ):
            parche = patch.object(configuracion, campo, valor)
            parche.start()
            self.addCleanup(parche.stop)

        self.predeterminada = obtener_configuracion_predeterminada()

    def leer_json(self):
        return json.loads(
            self.ruta.read_text(encoding="utf-8")
        )

    def test_restauracion_basica(self):
        resultado, datos, error = restaurar_configuracion()

        self.assertTrue(resultado)
        self.assertIsNone(error)
        self.assertEqual(datos, self.predeterminada)
        self.assertTrue(self.ruta.is_file())
        self.assertEqual(self.leer_json(), self.predeterminada)

    def test_restaurar_configuracion_personalizada(self):
        personalizada = deepcopy(self.predeterminada)

        personalizada["negocio"]["nombre"] = "Negocio personalizado"
        personalizada["general"]["cantidad_inicial"] = 15

        guardado, error = guardar_configuracion(personalizada)

        self.assertTrue(guardado)
        self.assertIsNone(error)

        resultado, datos, error = restaurar_configuracion()

        self.assertTrue(resultado)
        self.assertIsNone(error)
        self.assertEqual(datos, self.predeterminada)
        self.assertEqual(self.leer_json(), self.predeterminada)
        self.assertNotEqual(datos, personalizada)

    def test_restaurar_sin_archivo_existente(self):
        self.assertFalse(self.ruta.exists())

        resultado, datos, error = restaurar_configuracion()

        self.assertTrue(resultado)
        self.assertIsNone(error)
        self.assertEqual(datos, self.predeterminada)
        self.assertTrue(self.ruta.is_file())
        self.assertEqual(self.leer_json(), self.predeterminada)

    def test_restaurar_archivo_existente(self):
        self.ruta.write_text(
            json.dumps(
                {
                    "configuracion_anterior": True
                }
            ),
            encoding="utf-8"
        )

        resultado, datos, error = restaurar_configuracion()

        self.assertTrue(resultado)
        self.assertIsNone(error)
        self.assertEqual(datos, self.predeterminada)
        self.assertEqual(self.leer_json(), self.predeterminada)
        self.assertNotIn(
            "configuracion_anterior",
            self.leer_json()
        )

    def test_restaurar_conserva_archivos_ajenos(self):
        factura = self.directorio / "factura_1.txt"
        factura.write_bytes(b"Factura original")

        otro_archivo = self.directorio / "reporte.csv"
        otro_archivo.write_bytes(b"Reporte original")

        resultado, datos, error = restaurar_configuracion()

        self.assertTrue(resultado)
        self.assertIsNone(error)
        self.assertEqual(datos, self.predeterminada)

        self.assertEqual(
            factura.read_bytes(),
            b"Factura original"
        )

        self.assertEqual(
            otro_archivo.read_bytes(),
            b"Reporte original"
        )

        self.assertEqual(
            {archivo.name for archivo in self.directorio.iterdir()},
            {
                "configuracion.json",
                "factura_1.txt",
                "reporte.csv"
            }
        )

    def test_restauracion_error_guardado(self):
        personalizada = deepcopy(self.predeterminada)
        personalizada["negocio"]["nombre"] = "Configuracion anterior"

        resultado, error = guardar_configuracion(personalizada)

        self.assertTrue(resultado)
        self.assertIsNone(error)

        contenido_original = self.ruta.read_bytes()

        with patch.object(
            configuracion,
            "guardar_configuracion",
            return_value=(False, "Error simulado")
        ):
            resultado, datos, error = restaurar_configuracion()

        self.assertFalse(resultado)
        self.assertIsNone(datos)
        self.assertEqual(error, "Error simulado")
        self.assertEqual(self.ruta.read_bytes(), contenido_original)

    def test_restauracion_error_reemplazo(self):
        personalizada = deepcopy(self.predeterminada)
        personalizada["negocio"]["nombre"] = "Configuracion anterior"

        resultado, error = guardar_configuracion(personalizada)

        self.assertTrue(resultado)
        self.assertIsNone(error)

        contenido_original = self.ruta.read_bytes()

        with patch.object(
            configuracion.os,
            "replace",
            side_effect=OSError("Error de reemplazo")
        ):
            resultado, datos, error = restaurar_configuracion()

        self.assertFalse(resultado)
        self.assertIsNone(datos)
        self.assertIsInstance(error, str)
        self.assertTrue(error.strip())

        self.assertEqual(
            self.ruta.read_bytes(),
            contenido_original
        )

        self.assertEqual(
            list(self.directorio.iterdir()),
            [self.ruta]
        )

    def test_restauracion_carga_posterior(self):
        personalizada = deepcopy(self.predeterminada)
        personalizada["negocio"]["nombre"] = "Negocio personalizado"

        resultado, error = guardar_configuracion(personalizada)

        self.assertTrue(resultado)
        self.assertIsNone(error)

        resultado, datos, error = restaurar_configuracion()

        self.assertTrue(resultado)
        self.assertIsNone(error)

        recuperada, advertencia = cargar_configuracion()

        self.assertIsNone(advertencia)
        self.assertEqual(recuperada, self.predeterminada)
        self.assertEqual(datos, recuperada)

    def test_restauracion_sin_archivos_temporales(self):
        resultado, datos, error = restaurar_configuracion()

        self.assertTrue(resultado)
        self.assertIsNone(error)

        self.assertEqual(
            list(self.directorio.iterdir()),
            [self.ruta]
        )

    def test_restauraciones_independientes(self):
        primera_resultado, primera, primer_error = (
            restaurar_configuracion()
        )

        segunda_resultado, segunda, segundo_error = (
            restaurar_configuracion()
        )

        self.assertTrue(primera_resultado)
        self.assertTrue(segunda_resultado)
        self.assertIsNone(primer_error)
        self.assertIsNone(segundo_error)

        self.assertEqual(primera, segunda)
        self.assertIsNot(primera, segunda)

        primera["negocio"]["nombre"] = "Modificado"

        self.assertEqual(
            segunda,
            self.predeterminada
        )

        self.assertEqual(
            self.leer_json(),
            self.predeterminada
        )


# ==============================
# INTEGRACION DE CONFIGURACION
# ==============================

class TestIntegracionConfiguracion(unittest.TestCase):

    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)

        self.directorio = Path(temporal.name)
        self.ruta = self.directorio / "configuracion.json"

        for campo, valor in (
            ("DIRECTORIO_PROYECTO", self.directorio),
            ("RUTA_CONFIGURACION", self.ruta)
        ):
            parche = patch.object(configuracion, campo, valor)
            parche.start()
            self.addCleanup(parche.stop)

        self.predeterminada = obtener_configuracion_predeterminada()

    def test_cargar_modificar_guardar_y_recuperar(self):
        datos, advertencia = cargar_configuracion()

        self.assertIsNone(advertencia)
        self.assertEqual(datos, self.predeterminada)

        datos["negocio"]["nombre"] = "Negocio integrado"
        datos["general"]["cantidad_inicial"] = 12

        resultado, error = guardar_configuracion(datos)

        self.assertTrue(resultado)
        self.assertIsNone(error)

        recuperada, advertencia = cargar_configuracion()

        self.assertIsNone(advertencia)
        self.assertEqual(recuperada, datos)

    def test_restaurar_y_volver_a_cargar(self):
        personalizada = deepcopy(self.predeterminada)
        personalizada["negocio"]["nombre"] = "Negocio personalizado"

        resultado, error = guardar_configuracion(personalizada)

        self.assertTrue(resultado)
        self.assertIsNone(error)

        resultado, restaurada, error = restaurar_configuracion()

        self.assertTrue(resultado)
        self.assertIsNone(error)
        self.assertEqual(restaurada, self.predeterminada)

        recuperada, advertencia = cargar_configuracion()

        self.assertIsNone(advertencia)
        self.assertEqual(recuperada, self.predeterminada)

    def test_guardar_cargar_y_restaurar_consecutivamente(self):
        personalizada = deepcopy(self.predeterminada)
        personalizada["negocio"]["nombre"] = "Primera configuracion"

        resultado, error = guardar_configuracion(personalizada)

        self.assertTrue(resultado)
        self.assertIsNone(error)

        cargada, advertencia = cargar_configuracion()

        self.assertIsNone(advertencia)
        self.assertEqual(cargada, personalizada)

        resultado, restaurada, error = restaurar_configuracion()

        self.assertTrue(resultado)
        self.assertIsNone(error)
        self.assertEqual(restaurada, self.predeterminada)

        final, advertencia = cargar_configuracion()

        self.assertIsNone(advertencia)
        self.assertEqual(final, self.predeterminada)

    def test_ciclo_completo_conserva_archivos_ajenos(self):
        factura = self.directorio / "factura_1.txt"
        factura.write_bytes(b"Factura original")

        reporte = self.directorio / "reporte.csv"
        reporte.write_bytes(b"Reporte original")

        resultado, error = guardar_configuracion(
            self.predeterminada
        )

        self.assertTrue(resultado)
        self.assertIsNone(error)

        datos, advertencia = cargar_configuracion()

        self.assertIsNone(advertencia)
        self.assertEqual(datos, self.predeterminada)

        resultado, restaurada, error = restaurar_configuracion()

        self.assertTrue(resultado)
        self.assertIsNone(error)
        self.assertEqual(restaurada, self.predeterminada)

        self.assertEqual(factura.read_bytes(), b"Factura original")
        self.assertEqual(reporte.read_bytes(), b"Reporte original")

        self.assertEqual(
            {archivo.name for archivo in self.directorio.iterdir()},
            {"configuracion.json", "factura_1.txt", "reporte.csv"}
        )

    def test_recuperacion_de_configuracion_danada(self):
        self.ruta.write_text("{", encoding="utf-8")

        datos, advertencia = cargar_configuracion()

        self.assertEqual(datos, self.predeterminada)
        self.assertIsInstance(advertencia, str)
        self.assertTrue(advertencia.strip())

        resultado, restaurada, error = restaurar_configuracion()

        self.assertTrue(resultado)
        self.assertIsNone(error)
        self.assertEqual(restaurada, self.predeterminada)

        recuperada, advertencia = cargar_configuracion()

        self.assertIsNone(advertencia)
        self.assertEqual(recuperada, self.predeterminada)

    def test_fallo_guardado_conserva_configuracion_anterior(self):
        anterior = deepcopy(self.predeterminada)
        anterior["negocio"]["nombre"] = "Configuracion anterior"

        resultado, error = guardar_configuracion(anterior)

        self.assertTrue(resultado)
        self.assertIsNone(error)

        contenido_original = self.ruta.read_bytes()

        nueva = deepcopy(self.predeterminada)
        nueva["negocio"]["nombre"] = "Configuracion nueva"

        with patch.object(
            configuracion.os,
            "replace",
            side_effect=OSError("Error de reemplazo")
        ):
            resultado, error = guardar_configuracion(nueva)

        self.assertFalse(resultado)
        self.assertIsInstance(error, str)

        self.assertEqual(
            self.ruta.read_bytes(),
            contenido_original
        )

        recuperada, advertencia = cargar_configuracion()

        self.assertIsNone(advertencia)
        self.assertEqual(recuperada, anterior)

        self.assertEqual(
            list(self.directorio.iterdir()),
            [self.ruta]
        )

    def test_configuraciones_cargadas_son_independientes(self):
        resultado, error = guardar_configuracion(
            self.predeterminada
        )

        self.assertTrue(resultado)
        self.assertIsNone(error)

        primera, advertencia_1 = cargar_configuracion()
        segunda, advertencia_2 = cargar_configuracion()

        self.assertIsNone(advertencia_1)
        self.assertIsNone(advertencia_2)
        self.assertIsNot(primera, segunda)

        primera["negocio"]["nombre"] = "Primera modificada"
        primera["general"]["cantidad_inicial"] = 25

        self.assertEqual(segunda, self.predeterminada)

        recuperada, advertencia = cargar_configuracion()

        self.assertIsNone(advertencia)
        self.assertEqual(recuperada, self.predeterminada)

    def test_ciclo_completo_sin_archivos_temporales(self):
        personalizada = deepcopy(self.predeterminada)
        personalizada["negocio"]["nombre"] = "Negocio de prueba"

        resultado, error = guardar_configuracion(personalizada)

        self.assertTrue(resultado)
        self.assertIsNone(error)

        datos, advertencia = cargar_configuracion()

        self.assertIsNone(advertencia)
        self.assertEqual(datos, personalizada)

        resultado, restaurada, error = restaurar_configuracion()

        self.assertTrue(resultado)
        self.assertIsNone(error)
        self.assertEqual(restaurada, self.predeterminada)

        self.assertEqual(
            list(self.directorio.iterdir()),
            [self.ruta]
        )



# ==============================
# INTEGRACION DE CONFIGURACION
