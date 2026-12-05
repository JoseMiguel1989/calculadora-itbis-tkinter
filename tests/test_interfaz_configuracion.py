import unittest

from copy import deepcopy
from unittest.mock import Mock, patch

from interfaz import CalculadoraITBIS
from configuracion import obtener_configuracion_predeterminada


# ==============================
# BASE DE PRUEBAS DE INTERFAZ
# ==============================

class BaseTestInterfazConfiguracion(unittest.TestCase):

    def setUp(self):

        self.app = CalculadoraITBIS.__new__(
            CalculadoraITBIS
        )

        self.app.root = Mock()

        self.app.configuracion = (
            obtener_configuracion_predeterminada()
        )

        self.app.configuracion_activa = True

        self.app.campos_configuracion = {}

        for seccion in (
            "negocio",
            "pdf",
            "exportacion",
            "general"
        ):

            self.app.campos_configuracion[seccion] = {}

            for clave, valor in (
                self.app.configuracion[seccion].items()
            ):

                variable = Mock()

                if type(valor) is int:
                    valor = str(valor)

                variable.get.return_value = valor

                variable.set.side_effect = (
                    lambda nuevo, var=variable,
                    es_texto=isinstance(valor, str):
                    setattr(
                        var.get,
                        "return_value",
                        str(nuevo) if es_texto else nuevo
                    )
                )

                self.app.campos_configuracion[
                    seccion
                ][clave] = variable

    def modificar_campo(self, seccion, clave, valor):

        self.app.campos_configuracion[
            seccion
        ][clave].get.return_value = valor

# ==============================
# DETECCION DE CAMBIOS
# ==============================

class TestDeteccionCambiosConfiguracion(
    BaseTestInterfazConfiguracion
):

    def test_configuracion_inactiva(self):

        self.app.configuracion_activa = False

        self.modificar_campo(
            "negocio", "nombre", "Negocio de prueba"
        )

        self.assertFalse(
            self.app.hay_cambios_configuracion()
        )

    def test_sin_cambios(self):

        self.assertFalse(
            self.app.hay_cambios_configuracion()
        )

    def test_cambio_datos_negocio(self):

        self.modificar_campo(
            "negocio", "nombre", "Negocio de prueba"
        )

        self.assertTrue(
            self.app.hay_cambios_configuracion()
        )

    def test_cambio_titulo_pdf(self):

        self.modificar_campo(
            "pdf", "titulo", "Factura personalizada"
        )

        self.assertTrue(
            self.app.hay_cambios_configuracion()
        )

    def test_cambio_booleano_pdf(self):

        self.modificar_campo(
            "pdf", "mostrar_datos_negocio", False
        )

        self.assertTrue(
            self.app.hay_cambios_configuracion()
        )

    def test_cambio_carpeta_exportacion(self):

        self.modificar_campo(
            "exportacion", "carpeta_pdf", "carpeta_prueba"
        )

        self.assertTrue(
            self.app.hay_cambios_configuracion()
        )

    def test_cambio_apertura_automatica(self):

        self.modificar_campo(
            "exportacion", "abrir_pdf_automaticamente", True
        )

        self.assertTrue(
            self.app.hay_cambios_configuracion()
        )

    def test_cambio_cantidad_inicial(self):

        self.modificar_campo(
            "general", "cantidad_inicial", "5"
        )

        self.assertTrue(
            self.app.hay_cambios_configuracion()
        )

    def test_cambio_descuento_inicial(self):

        self.modificar_campo(
            "general", "descuento_inicial", "10.50"
        )

        self.assertTrue(
            self.app.hay_cambios_configuracion()
        )

    def test_detectar_valores_invalidos(self):

        casos = [
            ("negocio", "rnc", "123"),
            ("negocio", "correo", "correo_invalido"),
            ("pdf", "titulo", ""),
            ("general", "cantidad_inicial", "abc"),
            ("general", "cantidad_inicial", "0"),
            ("general", "descuento_inicial", "101"),
            ("general", "descuento_inicial", "NaN")
        ]

        for seccion, clave, valor in casos:

            with self.subTest(
                seccion=seccion,
                clave=clave,
                valor=valor
            ):

                variable = (
                    self.app.campos_configuracion[seccion][clave]
                )

                original = variable.get()

                self.modificar_campo(
                    seccion, clave, valor
                )

                self.assertTrue(
                    self.app.hay_cambios_configuracion()
                )

                self.modificar_campo(
                    seccion, clave, original
                )

    def test_recuperar_valores_originales(self):

        self.modificar_campo(
            "negocio", "nombre", "Negocio temporal"
        )

        self.modificar_campo(
            "general", "cantidad_inicial", "10"
        )

        self.assertTrue(
            self.app.hay_cambios_configuracion()
        )

        self.modificar_campo(
            "negocio", "nombre", ""
        )

        self.assertTrue(
            self.app.hay_cambios_configuracion()
        )

        self.modificar_campo(
            "general", "cantidad_inicial", "1"
        )

        self.assertFalse(
            self.app.hay_cambios_configuracion()
        )

    def test_deteccion_sin_dialogos_ni_validacion(self):

        self.modificar_campo(
            "general", "cantidad_inicial", "abc"
        )

        with patch(
            "interfaz.messagebox.showwarning"
        ) as advertencia, patch(
            "interfaz.messagebox.showerror"
        ) as error, patch(
            "interfaz.messagebox.askyesno"
        ) as confirmacion, patch.object(
            self.app, "recopilar_configuracion"
        ) as recopilacion:

            self.assertTrue(
                self.app.hay_cambios_configuracion()
            )

            advertencia.assert_not_called()
            error.assert_not_called()
            confirmacion.assert_not_called()
            recopilacion.assert_not_called()

# ==============================
# CONFIRMACION DE SALIDA
# ==============================

class TestConfirmacionSalidaConfiguracion(
    BaseTestInterfazConfiguracion
):

    def test_salida_con_configuracion_inactiva(self):

        self.app.configuracion_activa = False

        with patch(
            "interfaz.messagebox.askyesno"
        ) as dialogo:

            self.assertTrue(
                self.app.confirmar_salida_configuracion()
            )

            dialogo.assert_not_called()

    def test_salida_sin_cambios_pendientes(self):

        with patch(
            "interfaz.messagebox.askyesno"
        ) as dialogo:

            self.assertTrue(
                self.app.confirmar_salida_configuracion()
            )

            dialogo.assert_not_called()

    def test_salida_autorizada_con_cambios(self):

        self.modificar_campo(
            "negocio", "nombre", "Negocio pendiente"
        )

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=True
        ) as dialogo:

            self.assertTrue(
                self.app.confirmar_salida_configuracion()
            )

            dialogo.assert_called_once()

    def test_salida_rechazada_con_cambios(self):

        self.modificar_campo(
            "negocio", "nombre", "Negocio pendiente"
        )

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=False
        ) as dialogo:

            self.assertFalse(
                self.app.confirmar_salida_configuracion()
            )

            dialogo.assert_called_once()

    def test_dialogo_con_opcion_no_predeterminada(self):

        self.modificar_campo(
            "general", "cantidad_inicial", "5"
        )

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=False
        ) as dialogo:

            self.app.confirmar_salida_configuracion()

            dialogo.assert_called_once()

            self.assertEqual(
                dialogo.call_args.kwargs.get("default"),
                "no"
            )

    def test_dialogo_asociado_ventana_principal(self):

        self.modificar_campo(
            "general", "descuento_inicial", "10"
        )

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=False
        ) as dialogo:

            self.app.confirmar_salida_configuracion()

            dialogo.assert_called_once()

            self.assertIs(
                dialogo.call_args.kwargs.get("parent"),
                self.app.root
            )

    def test_confirmacion_con_valores_invalidos(self):

        self.modificar_campo(
            "general", "cantidad_inicial", "abc"
        )

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=False
        ) as dialogo, patch(
            "interfaz.messagebox.showwarning"
        ) as advertencia, patch.object(
            self.app, "recopilar_configuracion"
        ) as recopilacion:

            self.assertFalse(
                self.app.confirmar_salida_configuracion()
            )

            dialogo.assert_called_once()
            advertencia.assert_not_called()
            recopilacion.assert_not_called()

    def test_rechazar_salida_conserva_configuracion(self):

        configuracion_original = deepcopy(
            self.app.configuracion
        )

        self.modificar_campo(
            "negocio", "nombre", "Negocio pendiente"
        )

        self.modificar_campo(
            "general", "cantidad_inicial", "abc"
        )

        campos = self.app.campos_configuracion

        valores_pendientes = {
            seccion: {
                clave: variable.get()
                for clave, variable in variables.items()
            }
            for seccion, variables in campos.items()
        }

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=False
        ):

            self.assertFalse(
                self.app.confirmar_salida_configuracion()
            )

        self.assertEqual(
            self.app.configuracion,
            configuracion_original
        )

        self.assertTrue(
            self.app.configuracion_activa
        )

        self.assertTrue(
            self.app.hay_cambios_configuracion()
        )

        for seccion, variables in campos.items():

            for clave, variable in variables.items():

                self.assertEqual(
                    variable.get(),
                    valores_pendientes[seccion][clave]
                )

                variable.set.assert_not_called()

        self.app.root.destroy.assert_not_called()

# ==============================
# NAVEGACION DE CONFIGURACION
# ==============================

class TestNavegacionConfiguracion(
    BaseTestInterfazConfiguracion
):

    def test_navegacion_con_configuracion_inactiva(self):

        self.app.configuracion_activa = False

        comando = Mock()

        with patch(
            "interfaz.messagebox.askyesno"
        ) as dialogo:

            self.app.navegar_seccion(comando)

            comando.assert_called_once_with()
            dialogo.assert_not_called()

    def test_navegacion_sin_cambios_pendientes(self):

        comando = Mock()

        with patch(
            "interfaz.messagebox.askyesno"
        ) as dialogo:

            self.app.navegar_seccion(comando)

            comando.assert_called_once_with()
            dialogo.assert_not_called()

    def test_navegacion_autorizada_con_cambios(self):

        self.modificar_campo(
            "negocio", "nombre", "Negocio pendiente"
        )

        comando = Mock()

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=True
        ) as dialogo:

            self.app.navegar_seccion(comando)

            dialogo.assert_called_once()
            comando.assert_called_once_with()

    def test_navegacion_rechazada_con_cambios(self):

        self.modificar_campo(
            "negocio", "nombre", "Negocio pendiente"
        )

        comando = Mock()

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=False
        ) as dialogo:

            self.app.navegar_seccion(comando)

            dialogo.assert_called_once()
            comando.assert_not_called()

    def test_navegacion_rechazada_con_valores_invalidos(self):

        self.modificar_campo(
            "general", "cantidad_inicial", "abc"
        )

        comando = Mock()

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=False
        ) as dialogo, patch(
            "interfaz.messagebox.showwarning"
        ) as advertencia, patch.object(
            self.app, "recopilar_configuracion"
        ) as recopilacion:

            self.app.navegar_seccion(comando)

            dialogo.assert_called_once()
            comando.assert_not_called()
            advertencia.assert_not_called()
            recopilacion.assert_not_called()

    def test_navegacion_rechazada_conserva_formulario(self):

        configuracion_original = deepcopy(
            self.app.configuracion
        )

        self.modificar_campo(
            "negocio", "nombre", "Negocio pendiente"
        )

        self.modificar_campo(
            "general", "cantidad_inicial", "005"
        )

        self.modificar_campo(
            "general", "descuento_inicial", "101"
        )

        campos = self.app.campos_configuracion

        valores_pendientes = {
            seccion: {
                clave: variable.get()
                for clave, variable in variables.items()
            }
            for seccion, variables in campos.items()
        }

        comando = Mock()

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=False
        ):

            self.app.navegar_seccion(comando)

        comando.assert_not_called()

        self.assertTrue(
            self.app.configuracion_activa
        )

        self.assertTrue(
            self.app.hay_cambios_configuracion()
        )

        self.assertEqual(
            self.app.configuracion,
            configuracion_original
        )

        self.assertIs(
            self.app.campos_configuracion,
            campos
        )

        for seccion, variables in campos.items():

            for clave, variable in variables.items():

                self.assertEqual(
                    variable.get(),
                    valores_pendientes[seccion][clave]
                )

                variable.set.assert_not_called()

    def test_confirmacion_antes_de_ejecutar_comando(self):

        self.modificar_campo(
            "negocio", "nombre", "Negocio pendiente"
        )

        eventos = Mock()

        eventos.confirmacion.return_value = True

        with patch(
            "interfaz.messagebox.askyesno",
            side_effect=eventos.confirmacion
        ):

            self.app.navegar_seccion(
                eventos.comando
            )

        self.assertEqual(
            len(eventos.mock_calls),
            2
        )

        self.assertEqual(
            eventos.mock_calls[0][0],
            "confirmacion"
        )

        self.assertEqual(
            eventos.mock_calls[1][0],
            "comando"
        )

        eventos.comando.assert_called_once_with()

    def test_proteccion_de_todas_las_secciones(self):

        self.modificar_campo(
            "negocio", "nombre", "Negocio pendiente"
        )

        secciones = [
            "mostrar_inicio",
            "mostrar_nueva_factura",
            "mostrar_facturas",
            "mostrar_busqueda",
            "mostrar_exportacion",
            "mostrar_configuracion"
        ]

        for seccion in secciones:

            for autorizada in (False, True):

                with self.subTest(
                    seccion=seccion,
                    autorizada=autorizada
                ):

                    with patch.object(
                        self.app, seccion
                    ) as comando, patch(
                        "interfaz.messagebox.askyesno",
                        return_value=autorizada
                    ) as dialogo:

                        self.app.navegar_seccion(
                            getattr(self.app, seccion)
                        )

                        dialogo.assert_called_once()

                        if autorizada:
                            comando.assert_called_once_with()
                        else:
                            comando.assert_not_called()

# ==============================
# CIERRE DE LA APLICACION
# ==============================

class TestCierreAplicacion(
    BaseTestInterfazConfiguracion
):

    def test_cierre_con_configuracion_inactiva(self):

        self.app.configuracion_activa = False

        with patch(
            "interfaz.messagebox.askyesno"
        ) as dialogo:

            self.app.cerrar_aplicacion()

            dialogo.assert_not_called()

            self.app.root.destroy.assert_called_once_with()

    def test_cierre_sin_cambios_pendientes(self):

        with patch(
            "interfaz.messagebox.askyesno"
        ) as dialogo:

            self.app.cerrar_aplicacion()

            dialogo.assert_not_called()

            self.app.root.destroy.assert_called_once_with()

    def test_cierre_autorizado_con_cambios(self):

        self.modificar_campo(
            "negocio", "nombre", "Negocio pendiente"
        )

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=True
        ) as dialogo:

            self.app.cerrar_aplicacion()

            dialogo.assert_called_once()

            self.app.root.destroy.assert_called_once_with()

    def test_cierre_rechazado_con_cambios(self):

        self.modificar_campo(
            "negocio", "nombre", "Negocio pendiente"
        )

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=False
        ) as dialogo:

            self.app.cerrar_aplicacion()

            dialogo.assert_called_once()

            self.app.root.destroy.assert_not_called()

    def test_cierre_con_valores_invalidos(self):

        self.modificar_campo(
            "general", "cantidad_inicial", "abc"
        )

        self.modificar_campo(
            "general", "descuento_inicial", "101"
        )

        for autorizado in (False, True):

            with self.subTest(autorizado=autorizado):

                self.app.root.destroy.reset_mock()

                with patch(
                    "interfaz.messagebox.askyesno",
                    return_value=autorizado
                ) as dialogo, patch(
                    "interfaz.messagebox.showwarning"
                ) as advertencia, patch.object(
                    self.app, "recopilar_configuracion"
                ) as recopilacion:

                    self.app.cerrar_aplicacion()

                    dialogo.assert_called_once()
                    advertencia.assert_not_called()
                    recopilacion.assert_not_called()

                    if autorizado:
                        self.app.root.destroy.assert_called_once_with()
                    else:
                        self.app.root.destroy.assert_not_called()

    def test_cierre_rechazado_conserva_formulario(self):

        configuracion_original = deepcopy(
            self.app.configuracion
        )

        self.modificar_campo(
            "negocio", "nombre", "Negocio pendiente"
        )

        self.modificar_campo(
            "general", "cantidad_inicial", "005"
        )

        self.modificar_campo(
            "general", "descuento_inicial", "101"
        )

        campos = self.app.campos_configuracion

        valores_pendientes = {
            seccion: {
                clave: variable.get()
                for clave, variable in variables.items()
            }
            for seccion, variables in campos.items()
        }

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=False
        ):

            self.app.cerrar_aplicacion()

        self.app.root.destroy.assert_not_called()

        self.assertTrue(
            self.app.configuracion_activa
        )

        self.assertTrue(
            self.app.hay_cambios_configuracion()
        )

        self.assertEqual(
            self.app.configuracion,
            configuracion_original
        )

        self.assertIs(
            self.app.campos_configuracion,
            campos
        )

        for seccion, variables in campos.items():

            for clave, variable in variables.items():

                self.assertEqual(
                    variable.get(),
                    valores_pendientes[seccion][clave]
                )

                variable.set.assert_not_called()

    def test_confirmacion_antes_de_destruir_ventana(self):

        self.modificar_campo(
            "negocio", "nombre", "Negocio pendiente"
        )

        eventos = Mock()

        eventos.confirmacion.return_value = True

        self.app.root.destroy = eventos.destruir

        with patch(
            "interfaz.messagebox.askyesno",
            side_effect=eventos.confirmacion
        ):

            self.app.cerrar_aplicacion()

        self.assertEqual(
            len(eventos.mock_calls),
            2
        )

        self.assertEqual(
            eventos.mock_calls[0][0],
            "confirmacion"
        )

        self.assertEqual(
            eventos.mock_calls[1][0],
            "destruir"
        )

        eventos.destruir.assert_called_once_with()

    def test_cierre_no_guarda_ni_restaura_configuracion(self):

        self.modificar_campo(
            "negocio", "nombre", "Negocio pendiente"
        )

        configuracion_original = deepcopy(
            self.app.configuracion
        )

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=True
        ), patch(
            "interfaz.guardar_configuracion"
        ) as guardado, patch(
            "interfaz.restaurar_configuracion"
        ) as restauracion, patch.object(
            self.app, "guardar_configuracion_interfaz"
        ) as guardado_interfaz, patch.object(
            self.app, "restaurar_configuracion_interfaz"
        ) as restauracion_interfaz:

            self.app.cerrar_aplicacion()

            guardado.assert_not_called()
            restauracion.assert_not_called()
            guardado_interfaz.assert_not_called()
            restauracion_interfaz.assert_not_called()

        self.assertEqual(
            self.app.configuracion,
            configuracion_original
        )

        self.app.root.destroy.assert_called_once_with()

# ==============================
# SINCRONIZACION DE CONFIGURACION
# ==============================

class TestSincronizacionConfiguracion(
    BaseTestInterfazConfiguracion
):

    def test_sincronizar_datos_negocio(self):

        self.app.configuracion["negocio"]["nombre"] = (
            "Negocio personalizado"
        )

        self.app.sincronizar_campos_configuracion()

        variable = self.app.campos_configuracion[
            "negocio"
        ]["nombre"]

        variable.set.assert_called_once_with(
            "Negocio personalizado"
        )

        self.assertEqual(
            variable.get(),
            "Negocio personalizado"
        )

    def test_sincronizar_preferencias_pdf(self):

        self.app.configuracion["pdf"]["titulo"] = (
            "Factura personalizada"
        )

        self.app.configuracion["pdf"][
            "mostrar_datos_negocio"
        ] = False

        self.app.sincronizar_campos_configuracion()

        campos = self.app.campos_configuracion["pdf"]

        self.assertEqual(
            campos["titulo"].get(),
            "Factura personalizada"
        )

        self.assertIs(
            campos["mostrar_datos_negocio"].get(),
            False
        )

    def test_sincronizar_preferencias_exportacion(self):

        self.app.configuracion["exportacion"][
            "carpeta_pdf"
        ] = "carpeta_prueba"

        self.app.configuracion["exportacion"][
            "abrir_pdf_automaticamente"
        ] = True

        self.app.sincronizar_campos_configuracion()

        campos = self.app.campos_configuracion[
            "exportacion"
        ]

        self.assertEqual(
            campos["carpeta_pdf"].get(),
            "carpeta_prueba"
        )

        self.assertIs(
            campos["abrir_pdf_automaticamente"].get(),
            True
        )

    def test_sincronizar_preferencias_generales(self):

        self.app.configuracion["general"][
            "cantidad_inicial"
        ] = 5

        self.app.configuracion["general"][
            "descuento_inicial"
        ] = "10.50"

        self.app.sincronizar_campos_configuracion()

        campos = self.app.campos_configuracion["general"]

        self.assertEqual(
            campos["cantidad_inicial"].get(),
            "5"
        )

        self.assertEqual(
            campos["descuento_inicial"].get(),
            "10.50"
        )

    def test_normalizar_cantidad_con_ceros_iniciales(self):

        self.modificar_campo(
            "general", "cantidad_inicial", "005"
        )

        self.app.configuracion["general"][
            "cantidad_inicial"
        ] = 5

        self.assertTrue(
            self.app.hay_cambios_configuracion()
        )

        self.app.sincronizar_campos_configuracion()

        self.assertEqual(
            self.app.campos_configuracion[
                "general"
            ]["cantidad_inicial"].get(),
            "5"
        )

        self.assertFalse(
            self.app.hay_cambios_configuracion()
        )

    def test_sincronizar_todos_los_campos(self):

        self.app.sincronizar_campos_configuracion()

        for seccion, campos in (
            self.app.campos_configuracion.items()
        ):

            for clave, variable in campos.items():

                with self.subTest(
                    seccion=seccion,
                    clave=clave
                ):

                    valor = self.app.configuracion[
                        seccion
                    ][clave]

                    variable.set.assert_called_once_with(
                        valor
                    )

                    esperado = (
                        str(valor)
                        if type(valor) is int
                        else valor
                    )

                    self.assertEqual(
                        variable.get(),
                        esperado
                    )

    def test_sincronizacion_elimina_cambios_pendientes(self):

        self.modificar_campo(
            "negocio", "nombre", "Negocio pendiente"
        )

        self.modificar_campo(
            "pdf", "mostrar_datos_negocio", False
        )

        self.modificar_campo(
            "general", "cantidad_inicial", "abc"
        )

        self.modificar_campo(
            "general", "descuento_inicial", "101"
        )

        self.assertTrue(
            self.app.hay_cambios_configuracion()
        )

        self.app.sincronizar_campos_configuracion()

        self.assertFalse(
            self.app.hay_cambios_configuracion()
        )

    def test_sincronizacion_sin_efectos_secundarios(self):

        configuracion_original = deepcopy(
            self.app.configuracion
        )

        with patch(
            "interfaz.guardar_configuracion"
        ) as guardado, patch(
            "interfaz.restaurar_configuracion"
        ) as restauracion, patch(
            "interfaz.messagebox.askyesno"
        ) as confirmacion, patch(
            "interfaz.messagebox.showwarning"
        ) as advertencia, patch(
            "interfaz.messagebox.showerror"
        ) as error, patch(
            "interfaz.messagebox.showinfo"
        ) as informacion:

            self.app.sincronizar_campos_configuracion()

            guardado.assert_not_called()
            restauracion.assert_not_called()
            confirmacion.assert_not_called()
            advertencia.assert_not_called()
            error.assert_not_called()
            informacion.assert_not_called()

        self.assertEqual(
            self.app.configuracion,
            configuracion_original
        )

        self.assertTrue(
            self.app.configuracion_activa
        )

        self.app.root.destroy.assert_not_called()

# ==============================
# GUARDADO DE CONFIGURACION
# ==============================

class TestGuardadoConfiguracionInterfaz(
    BaseTestInterfazConfiguracion
):

    def setUp(self):

        super().setUp()

        self.configuracion_original = deepcopy(
            self.app.configuracion
        )

        self.modificar_campo(
            "negocio", "nombre", "Negocio personalizado"
        )

        self.modificar_campo(
            "pdf", "titulo", "Factura personalizada"
        )

        self.modificar_campo(
            "pdf", "mostrar_datos_negocio", False
        )

        self.modificar_campo(
            "exportacion",
            "abrir_pdf_automaticamente",
            True
        )

        self.modificar_campo(
            "general", "cantidad_inicial", "005"
        )

        self.modificar_campo(
            "general", "descuento_inicial", "15.50"
        )

        self.valores_pendientes = {
            seccion: {
                clave: variable.get()
                for clave, variable in campos.items()
            }
            for seccion, campos in (
                self.app.campos_configuracion.items()
            )
        }

        self.configuracion_esperada = deepcopy(
            self.configuracion_original
        )

        for seccion, valores in (
            self.valores_pendientes.items()
        ):

            self.configuracion_esperada[seccion].update(
                valores
            )

        self.configuracion_esperada["general"][
            "cantidad_inicial"
        ] = 5

    def verificar_cambios_conservados(self):

        self.assertEqual(
            self.app.configuracion,
            self.configuracion_original
        )

        self.assertTrue(
            self.app.configuracion_activa
        )

        self.assertTrue(
            self.app.hay_cambios_configuracion()
        )

        for seccion, campos in (
            self.app.campos_configuracion.items()
        ):

            for clave, variable in campos.items():

                self.assertEqual(
                    variable.get(),
                    self.valores_pendientes[seccion][clave]
                )

                variable.set.assert_not_called()

    def test_guardado_exitoso_actualiza_configuracion(self):

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=True
        ) as confirmacion, patch(
            "interfaz.guardar_configuracion",
            return_value=(True, None)
        ) as guardado, patch(
            "interfaz.messagebox.showinfo"
        ) as informacion, patch(
            "interfaz.messagebox.showerror"
        ) as error, patch(
            "interfaz.messagebox.showwarning"
        ) as advertencia:

            self.app.guardar_configuracion_interfaz()

            confirmacion.assert_called_once()

            guardado.assert_called_once_with(
                self.configuracion_esperada
            )

            informacion.assert_called_once()
            error.assert_not_called()
            advertencia.assert_not_called()

        self.assertEqual(
            self.app.configuracion,
            self.configuracion_esperada
        )

        self.assertTrue(
            self.app.configuracion_activa
        )

    def test_guardado_exitoso_sincroniza_formulario(self):

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=True
        ), patch(
            "interfaz.guardar_configuracion",
            return_value=(True, None)
        ), patch(
            "interfaz.messagebox.showinfo"
        ):

            self.app.guardar_configuracion_interfaz()

        for seccion, campos in (
            self.app.campos_configuracion.items()
        ):

            for clave, variable in campos.items():

                valor = self.configuracion_esperada[
                    seccion
                ][clave]

                variable.set.assert_called_once_with(
                    valor
                )

                esperado = (
                    str(valor)
                    if type(valor) is int
                    else valor
                )

                self.assertEqual(
                    variable.get(),
                    esperado
                )

    def test_guardado_exitoso_elimina_cambios_pendientes(self):

        self.assertTrue(
            self.app.hay_cambios_configuracion()
        )

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=True
        ), patch(
            "interfaz.guardar_configuracion",
            return_value=(True, None)
        ), patch(
            "interfaz.messagebox.showinfo"
        ):

            self.app.guardar_configuracion_interfaz()

        self.assertFalse(
            self.app.hay_cambios_configuracion()
        )

        self.assertEqual(
            self.app.campos_configuracion[
                "general"
            ]["cantidad_inicial"].get(),
            "5"
        )

        with patch(
            "interfaz.messagebox.askyesno"
        ) as dialogo:

            self.assertTrue(
                self.app.confirmar_salida_configuracion()
            )

            dialogo.assert_not_called()

    def test_guardado_cancelado_conserva_cambios(self):

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=False
        ) as confirmacion, patch(
            "interfaz.guardar_configuracion"
        ) as guardado, patch(
            "interfaz.messagebox.showinfo"
        ) as informacion, patch(
            "interfaz.messagebox.showerror"
        ) as error, patch(
            "interfaz.messagebox.showwarning"
        ) as advertencia:

            self.app.guardar_configuracion_interfaz()

            confirmacion.assert_called_once()
            guardado.assert_not_called()
            informacion.assert_not_called()
            error.assert_not_called()
            advertencia.assert_not_called()

        self.verificar_cambios_conservados()

    def test_error_guardado_conserva_cambios(self):

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=True
        ) as confirmacion, patch(
            "interfaz.guardar_configuracion",
            return_value=(
                False,
                "Error de permisos simulado"
            )
        ) as guardado, patch(
            "interfaz.messagebox.showerror"
        ) as error, patch(
            "interfaz.messagebox.showinfo"
        ) as informacion, patch(
            "interfaz.messagebox.showwarning"
        ) as advertencia:

            self.app.guardar_configuracion_interfaz()

            confirmacion.assert_called_once()

            guardado.assert_called_once_with(
                self.configuracion_esperada
            )

            error.assert_called_once()
            informacion.assert_not_called()
            advertencia.assert_not_called()

        self.verificar_cambios_conservados()

    def test_guardado_con_cantidad_invalida(self):

        self.modificar_campo(
            "general", "cantidad_inicial", "abc"
        )

        self.valores_pendientes["general"][
            "cantidad_inicial"
        ] = "abc"

        with patch(
            "interfaz.messagebox.askyesno"
        ) as confirmacion, patch(
            "interfaz.guardar_configuracion"
        ) as guardado, patch(
            "interfaz.messagebox.showwarning"
        ) as advertencia, patch(
            "interfaz.messagebox.showinfo"
        ) as informacion, patch(
            "interfaz.messagebox.showerror"
        ) as error:

            self.app.guardar_configuracion_interfaz()

            advertencia.assert_called_once()
            confirmacion.assert_not_called()
            guardado.assert_not_called()
            informacion.assert_not_called()
            error.assert_not_called()

        self.verificar_cambios_conservados()

    def test_guardado_con_descuento_invalido(self):

        self.modificar_campo(
            "general", "descuento_inicial", "101"
        )

        self.valores_pendientes["general"][
            "descuento_inicial"
        ] = "101"

        with patch(
            "interfaz.messagebox.askyesno"
        ) as confirmacion, patch(
            "interfaz.guardar_configuracion"
        ) as guardado, patch(
            "interfaz.messagebox.showwarning"
        ) as advertencia, patch(
            "interfaz.messagebox.showinfo"
        ) as informacion, patch(
            "interfaz.messagebox.showerror"
        ) as error:

            self.app.guardar_configuracion_interfaz()

            advertencia.assert_called_once()
            confirmacion.assert_not_called()
            guardado.assert_not_called()
            informacion.assert_not_called()
            error.assert_not_called()

        self.verificar_cambios_conservados()

    def test_error_guardado_mantiene_proteccion_salida(self):

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=True
        ), patch(
            "interfaz.guardar_configuracion",
            return_value=(False, "Error simulado")
        ), patch(
            "interfaz.messagebox.showerror"
        ):

            self.app.guardar_configuracion_interfaz()

        self.verificar_cambios_conservados()

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=False
        ) as dialogo:

            self.assertFalse(
                self.app.confirmar_salida_configuracion()
            )

            dialogo.assert_called_once()

            self.assertEqual(
                dialogo.call_args.kwargs.get("default"),
                "no"
            )

        self.verificar_cambios_conservados()

# ==============================
# RESTAURACION DE CONFIGURACION
# ==============================

class TestRestauracionConfiguracionInterfaz(
    BaseTestInterfazConfiguracion
):

    def setUp(self):

        super().setUp()

        self.configuracion_predeterminada = (
            obtener_configuracion_predeterminada()
        )

        self.app.configuracion["negocio"]["nombre"] = (
            "Negocio personalizado"
        )

        self.app.configuracion["pdf"]["titulo"] = (
            "Factura personalizada"
        )

        self.app.configuracion["pdf"][
            "mostrar_datos_negocio"
        ] = False

        self.app.configuracion["exportacion"][
            "abrir_pdf_automaticamente"
        ] = True

        self.app.configuracion["general"][
            "cantidad_inicial"
        ] = 5

        self.app.configuracion["general"][
            "descuento_inicial"
        ] = "15.50"

        self.app.sincronizar_campos_configuracion()

        for campos in self.app.campos_configuracion.values():

            for variable in campos.values():

                variable.set.reset_mock()

        self.configuracion_original = deepcopy(
            self.app.configuracion
        )

        self.modificar_campo(
            "negocio", "nombre", "Negocio pendiente"
        )

        self.modificar_campo(
            "pdf", "titulo", "Titulo pendiente"
        )

        self.modificar_campo(
            "pdf", "mostrar_datos_negocio", True
        )

        self.modificar_campo(
            "exportacion",
            "abrir_pdf_automaticamente",
            False
        )

        self.modificar_campo(
            "general", "cantidad_inicial", "abc"
        )

        self.modificar_campo(
            "general", "descuento_inicial", "101"
        )

        self.valores_pendientes = {
            seccion: {
                clave: variable.get()
                for clave, variable in campos.items()
            }
            for seccion, campos in (
                self.app.campos_configuracion.items()
            )
        }

    def verificar_cambios_conservados(self):

        self.assertEqual(
            self.app.configuracion,
            self.configuracion_original
        )

        self.assertTrue(
            self.app.configuracion_activa
        )

        self.assertTrue(
            self.app.hay_cambios_configuracion()
        )

        for seccion, campos in (
            self.app.campos_configuracion.items()
        ):

            for clave, variable in campos.items():

                self.assertEqual(
                    variable.get(),
                    self.valores_pendientes[seccion][clave]
                )

                variable.set.assert_not_called()

    def test_restauracion_exitosa_actualiza_configuracion(self):

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=True
        ) as confirmacion, patch(
            "interfaz.restaurar_configuracion",
            return_value=(
                True,
                deepcopy(self.configuracion_predeterminada),
                None
            )
        ) as restauracion, patch(
            "interfaz.messagebox.showinfo"
        ) as informacion, patch(
            "interfaz.messagebox.showerror"
        ) as error, patch(
            "interfaz.messagebox.showwarning"
        ) as advertencia:

            self.app.restaurar_configuracion_interfaz()

            confirmacion.assert_called_once()
            restauracion.assert_called_once_with()
            informacion.assert_called_once()
            error.assert_not_called()
            advertencia.assert_not_called()

        self.assertEqual(
            self.app.configuracion,
            self.configuracion_predeterminada
        )

        self.assertTrue(
            self.app.configuracion_activa
        )

    def test_restauracion_exitosa_sincroniza_formulario(self):

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=True
        ), patch(
            "interfaz.restaurar_configuracion",
            return_value=(
                True,
                deepcopy(self.configuracion_predeterminada),
                None
            )
        ), patch(
            "interfaz.messagebox.showinfo"
        ):

            self.app.restaurar_configuracion_interfaz()

        for seccion, campos in (
            self.app.campos_configuracion.items()
        ):

            for clave, variable in campos.items():

                valor = self.configuracion_predeterminada[
                    seccion
                ][clave]

                variable.set.assert_called_once_with(
                    valor
                )

                esperado = (
                    str(valor)
                    if type(valor) is int
                    else valor
                )

                self.assertEqual(
                    variable.get(),
                    esperado
                )

    def test_restauracion_elimina_cambios_pendientes(self):

        self.assertTrue(
            self.app.hay_cambios_configuracion()
        )

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=True
        ), patch(
            "interfaz.restaurar_configuracion",
            return_value=(
                True,
                deepcopy(self.configuracion_predeterminada),
                None
            )
        ), patch(
            "interfaz.messagebox.showinfo"
        ):

            self.app.restaurar_configuracion_interfaz()

        self.assertFalse(
            self.app.hay_cambios_configuracion()
        )

        with patch(
            "interfaz.messagebox.askyesno"
        ) as dialogo:

            self.assertTrue(
                self.app.confirmar_salida_configuracion()
            )

            dialogo.assert_not_called()

    def test_restauracion_cancelada_conserva_cambios(self):

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=False
        ) as confirmacion, patch(
            "interfaz.restaurar_configuracion"
        ) as restauracion, patch(
            "interfaz.messagebox.showinfo"
        ) as informacion, patch(
            "interfaz.messagebox.showerror"
        ) as error, patch(
            "interfaz.messagebox.showwarning"
        ) as advertencia:

            self.app.restaurar_configuracion_interfaz()

            confirmacion.assert_called_once()
            restauracion.assert_not_called()
            informacion.assert_not_called()
            error.assert_not_called()
            advertencia.assert_not_called()

        self.verificar_cambios_conservados()

    def test_error_restauracion_conserva_cambios(self):

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=True
        ) as confirmacion, patch(
            "interfaz.restaurar_configuracion",
            return_value=(
                False,
                None,
                "Error de permisos simulado"
            )
        ) as restauracion, patch(
            "interfaz.messagebox.showerror"
        ) as error, patch(
            "interfaz.messagebox.showinfo"
        ) as informacion, patch(
            "interfaz.messagebox.showwarning"
        ) as advertencia:

            self.app.restaurar_configuracion_interfaz()

            confirmacion.assert_called_once()
            restauracion.assert_called_once_with()
            error.assert_called_once()
            informacion.assert_not_called()
            advertencia.assert_not_called()

        self.verificar_cambios_conservados()

    def test_restauracion_con_valores_invalidos(self):

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=True
        ), patch(
            "interfaz.restaurar_configuracion",
            return_value=(
                True,
                deepcopy(self.configuracion_predeterminada),
                None
            )
        ) as restauracion, patch(
            "interfaz.messagebox.showinfo"
        ), patch(
            "interfaz.messagebox.showwarning"
        ) as advertencia, patch.object(
            self.app, "recopilar_configuracion"
        ) as recopilacion:

            self.app.restaurar_configuracion_interfaz()

            restauracion.assert_called_once_with()
            advertencia.assert_not_called()
            recopilacion.assert_not_called()

        campos = self.app.campos_configuracion["general"]

        self.assertEqual(
            campos["cantidad_inicial"].get(),
            "1"
        )

        self.assertEqual(
            campos["descuento_inicial"].get(),
            "0"
        )

        self.assertFalse(
            self.app.hay_cambios_configuracion()
        )

    def test_cancelacion_mantiene_proteccion_salida(self):

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=False
        ), patch(
            "interfaz.restaurar_configuracion"
        ) as restauracion:

            self.app.restaurar_configuracion_interfaz()

            restauracion.assert_not_called()

        self.verificar_cambios_conservados()

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=False
        ) as dialogo:

            self.assertFalse(
                self.app.confirmar_salida_configuracion()
            )

            dialogo.assert_called_once()

            self.assertEqual(
                dialogo.call_args.kwargs.get("default"),
                "no"
            )

        self.verificar_cambios_conservados()

    def test_error_restauracion_mantiene_proteccion_salida(self):

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=True
        ), patch(
            "interfaz.restaurar_configuracion",
            return_value=(
                False,
                None,
                "Error simulado"
            )
        ), patch(
            "interfaz.messagebox.showerror"
        ):

            self.app.restaurar_configuracion_interfaz()

        self.verificar_cambios_conservados()

        with patch(
            "interfaz.messagebox.askyesno",
            return_value=False
        ) as dialogo:

            self.assertFalse(
                self.app.confirmar_salida_configuracion()
            )

            dialogo.assert_called_once()

            self.assertEqual(
                dialogo.call_args.kwargs.get("default"),
                "no"
            )

        self.verificar_cambios_conservados()
