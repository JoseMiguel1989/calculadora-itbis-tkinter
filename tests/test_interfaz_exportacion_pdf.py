import unittest

from copy import deepcopy
from unittest.mock import Mock, patch

from configuracion import (
    obtener_configuracion_predeterminada
)

from interfaz import CalculadoraITBIS


class TestInterfazExportacionPDF(unittest.TestCase):

    def setUp(self):
        self.app = Mock()

        self.app.root = Mock()
        self.app.tabla_facturas = Mock()

        self.app.configuracion = (
            obtener_configuracion_predeterminada()
        )

        self.nombre_archivo = "factura_1.txt"
        self.ruta_destino = "factura_prueba.pdf"

        self.app.tabla_facturas.selection.return_value = (
            "factura_seleccionada",
        )

        self.app.tabla_facturas.item.return_value = (
            self.nombre_archivo,
        )

    def preparar_simulaciones(
        self,
        destino=None,
        archivo_existente=False,
        resultado_exportacion=True
    ):
        if destino is None:
            destino = self.ruta_destino

        simulaciones = {
            "dialogo": patch(
                "interfaz.filedialog.asksaveasfilename",
                return_value=destino
            ),
            "existe": patch(
                "interfaz.Path.exists",
                return_value=archivo_existente
            ),
            "exportador": patch(
                "interfaz.exportar_factura_pdf",
                return_value=resultado_exportacion
            ),
            "advertencia": patch(
                "interfaz.messagebox.showwarning"
            ),
            "error": patch(
                "interfaz.messagebox.showerror"
            ),
            "informacion": patch(
                "interfaz.messagebox.showinfo"
            )
        }

        componentes = {}

        for nombre, simulacion in simulaciones.items():
            componentes[nombre] = simulacion.start()
            self.addCleanup(simulacion.stop)

        return componentes

    def ejecutar_exportacion(self):
        CalculadoraITBIS.exportar_factura_pdf_seleccionada(
            self.app
        )

    def test_exportar_pdf_sin_factura_seleccionada(self):
        self.app.tabla_facturas.selection.return_value = ()

        simulaciones = self.preparar_simulaciones()

        self.ejecutar_exportacion()

        self.app.tabla_facturas.selection.assert_called_once_with()
        self.app.tabla_facturas.item.assert_not_called()

        simulaciones["advertencia"].assert_called_once_with(
            "Exportar PDF",
            "Selecciona una factura para exportar."
        )

        simulaciones["dialogo"].assert_not_called()
        simulaciones["existe"].assert_not_called()
        simulaciones["exportador"].assert_not_called()
        simulaciones["error"].assert_not_called()
        simulaciones["informacion"].assert_not_called()

    def test_exportar_pdf_cancelar_dialogo(self):
        simulaciones = self.preparar_simulaciones(
            destino=""
        )

        self.ejecutar_exportacion()

        self.app.tabla_facturas.selection.assert_called_once_with()

        self.app.tabla_facturas.item.assert_called_once_with(
            "factura_seleccionada",
            "values"
        )

        simulaciones["dialogo"].assert_called_once()

        simulaciones["existe"].assert_not_called()
        simulaciones["exportador"].assert_not_called()
        simulaciones["advertencia"].assert_not_called()
        simulaciones["error"].assert_not_called()
        simulaciones["informacion"].assert_not_called()

    def test_exportar_pdf_archivo_existente(self):
        simulaciones = self.preparar_simulaciones(
            archivo_existente=True
        )

        self.ejecutar_exportacion()

        simulaciones["dialogo"].assert_called_once()
        simulaciones["existe"].assert_called_once_with()

        simulaciones["advertencia"].assert_called_once_with(
            "Archivo existente",
            "Ya existe un archivo con ese nombre.\n"
            "Selecciona un nombre diferente para evitar sobrescribirlo.",
            parent=self.app.root
        )

        simulaciones["exportador"].assert_not_called()
        simulaciones["error"].assert_not_called()
        simulaciones["informacion"].assert_not_called()

    def test_exportar_pdf_resultado_fallido(self):
        simulaciones = self.preparar_simulaciones(
            resultado_exportacion=False
        )

        self.ejecutar_exportacion()

        simulaciones["dialogo"].assert_called_once()
        simulaciones["existe"].assert_called_once_with()

        simulaciones["exportador"].assert_called_once_with(
            self.nombre_archivo,
            self.ruta_destino,
            configuracion=self.app.configuracion
        )

        simulaciones["error"].assert_called_once_with(
            "Error de exportación",
            "No fue posible generar el documento PDF.",
            parent=self.app.root
        )

        simulaciones["advertencia"].assert_not_called()
        simulaciones["informacion"].assert_not_called()

    def test_exportar_pdf_resultado_exitoso(self):
        simulaciones = self.preparar_simulaciones(
            resultado_exportacion=True
        )

        self.ejecutar_exportacion()

        simulaciones["dialogo"].assert_called_once_with(
            parent=self.app.root,
            title="Guardar factura en PDF",
            initialfile="factura_1.pdf",
            defaultextension=".pdf",
            confirmoverwrite=False,
            filetypes=[("Documentos PDF", "*.pdf")]
        )

        simulaciones["existe"].assert_called_once_with()

        simulaciones["exportador"].assert_called_once_with(
            self.nombre_archivo,
            self.ruta_destino,
            configuracion=self.app.configuracion
        )

        simulaciones["informacion"].assert_called_once_with(
            "Exportación completada",
            f"El PDF se generó correctamente:\n{self.ruta_destino}",
            parent=self.app.root
        )

        simulaciones["advertencia"].assert_not_called()
        simulaciones["error"].assert_not_called()

    def test_exportar_pdf_configuracion_activa(self):
        self.app.configuracion["negocio"].update({
            "nombre": "Comercial Ejemplo SRL",
            "rnc": "123456789",
            "direccion": "Santo Domingo",
            "telefono": "809-555-0100",
            "correo": "contacto@example.com"
        })

        self.app.configuracion["pdf"][
            "mostrar_datos_negocio"
        ] = True

        simulaciones = self.preparar_simulaciones()

        self.ejecutar_exportacion()

        simulaciones["exportador"].assert_called_once_with(
            self.nombre_archivo,
            self.ruta_destino,
            configuracion=self.app.configuracion
        )

        configuracion_recibida = (
            simulaciones["exportador"]
            .call_args.kwargs["configuracion"]
        )

        self.assertIs(
            configuracion_recibida,
            self.app.configuracion
        )

        self.assertEqual(
            configuracion_recibida["negocio"],
            {
                "nombre": "Comercial Ejemplo SRL",
                "rnc": "123456789",
                "direccion": "Santo Domingo",
                "telefono": "809-555-0100",
                "correo": "contacto@example.com"
            }
        )

        self.assertTrue(
            configuracion_recibida["pdf"][
                "mostrar_datos_negocio"
            ]
        )

        simulaciones["informacion"].assert_called_once()
        simulaciones["advertencia"].assert_not_called()
        simulaciones["error"].assert_not_called()

    def test_exportar_pdf_datos_negocio_desactivados(self):
        self.app.configuracion["negocio"].update({
            "nombre": "Comercial Ejemplo SRL",
            "rnc": "123456789",
            "direccion": "Santo Domingo",
            "telefono": "809-555-0100",
            "correo": "contacto@example.com"
        })

        self.app.configuracion["pdf"][
            "mostrar_datos_negocio"
        ] = False

        simulaciones = self.preparar_simulaciones()

        self.ejecutar_exportacion()

        simulaciones["exportador"].assert_called_once_with(
            self.nombre_archivo,
            self.ruta_destino,
            configuracion=self.app.configuracion
        )

        configuracion_recibida = (
            simulaciones["exportador"]
            .call_args.kwargs["configuracion"]
        )

        self.assertIs(
            configuracion_recibida,
            self.app.configuracion
        )

        self.assertIs(
            configuracion_recibida["pdf"][
                "mostrar_datos_negocio"
            ],
            False
        )

        self.assertEqual(
            configuracion_recibida["negocio"],
            {
                "nombre": "Comercial Ejemplo SRL",
                "rnc": "123456789",
                "direccion": "Santo Domingo",
                "telefono": "809-555-0100",
                "correo": "contacto@example.com"
            }
        )

        simulaciones["informacion"].assert_called_once()
        simulaciones["advertencia"].assert_not_called()
        simulaciones["error"].assert_not_called()

    def test_exportar_pdf_conservar_configuracion_original(self):
        self.app.configuracion["negocio"].update({
            "nombre": "Comercial Ejemplo SRL",
            "rnc": "123456789",
            "direccion": "Santo Domingo",
            "telefono": "809-555-0100",
            "correo": "contacto@example.com"
        })

        self.app.configuracion["pdf"][
            "mostrar_datos_negocio"
        ] = True

        referencia_original = self.app.configuracion

        configuracion_original = deepcopy(
            self.app.configuracion
        )

        simulaciones = self.preparar_simulaciones()

        self.ejecutar_exportacion()

        simulaciones["exportador"].assert_called_once_with(
            self.nombre_archivo,
            self.ruta_destino,
            configuracion=referencia_original
        )

        self.assertIs(
            self.app.configuracion,
            referencia_original
        )

        self.assertEqual(
            self.app.configuracion,
            configuracion_original
        )

        self.assertIs(
            simulaciones["exportador"]
            .call_args.kwargs["configuracion"],
            referencia_original
        )

        simulaciones["informacion"].assert_called_once()
        simulaciones["advertencia"].assert_not_called()
        simulaciones["error"].assert_not_called()
