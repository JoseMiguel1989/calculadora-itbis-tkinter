
import unittest
from decimal import Decimal
from unittest.mock import patch

from validaciones import obtener_decimal, obtener_numero


class TestObtenerDecimal(unittest.TestCase):

    def test_rechaza_precio_negativo(self):

        with patch("builtins.input", side_effect=["-150", "5000"]):

            resultado = obtener_decimal(
                "Precio: ",
                minimo="0",
                minimo_inclusivo=False
            )

        self.assertEqual(resultado, Decimal("5000"))

    def test_rechaza_precio_cero(self):

        with patch("builtins.input", side_effect=["0", "2500"]):

            resultado = obtener_decimal(
                "Precio: ",
                minimo="0",
                minimo_inclusivo=False
            )

        self.assertEqual(resultado, Decimal("2500"))

    def test_rechaza_descuento_superior_al_maximo(self):

        with patch("builtins.input", side_effect=["101", "25"]):

            resultado = obtener_decimal(
                "Descuento: ",
                minimo="0",
                maximo="100"
            )

        self.assertEqual(resultado, Decimal("25"))

    def test_rechaza_valores_no_finitos(self):

        with patch(
            "builtins.input",
            side_effect=["NaN", "Infinity", "25"]
        ):

            resultado = obtener_decimal(
                "Descuento: ",
                minimo="0",
                maximo="100"
            )

        self.assertEqual(resultado, Decimal("25"))

    def test_rechaza_descuento_negativo(self):

        with patch(
            "builtins.input",
            side_effect=["-5", "25"]
        ):

            resultado = obtener_decimal(
                "Descuento: ",
                minimo="0",
                maximo="100"
            )

        self.assertEqual(resultado, Decimal("25"))

    def test_acepta_limites_del_descuento(self):

        with patch("builtins.input", return_value="0"):
            resultado_cero = obtener_decimal(
                "Descuento: ",
                minimo="0",
                maximo="100"
            )

        with patch("builtins.input", return_value="100"):
            resultado_cien = obtener_decimal(
                "Descuento: ",
                minimo="0",
                maximo="100"
            )

        self.assertEqual(resultado_cero, Decimal("0"))
        self.assertEqual(resultado_cien, Decimal("100"))

    def test_rechaza_texto_en_precio(self):

        with patch(
            "builtins.input",
            side_effect=["abc", "2500"]
        ):

            resultado = obtener_decimal(
                "Precio: ",
                minimo="0",
                minimo_inclusivo=False
            )

        self.assertEqual(resultado, Decimal("2500"))


class TestObtenerNumero(unittest.TestCase):

    def test_rechaza_cantidad_decimal(self):

        with patch(
            "builtins.input",
            side_effect=["2.5", "2"]
        ):

            resultado = obtener_numero(
                "Cantidad: ",
                minimo=1,
                entero=True
            )

        self.assertEqual(resultado, 2)

    def test_rechaza_cantidad_cero(self):

        with patch(
            "builtins.input",
            side_effect=["0", "1"]
        ):

            resultado = obtener_numero(
                "Cantidad: ",
                minimo=1,
                entero=True
            )

        self.assertEqual(resultado, 1)

    def test_rechaza_cantidad_negativa(self):

        with patch(
            "builtins.input",
            side_effect=["-2", "1"]
        ):

            resultado = obtener_numero(
                "Cantidad: ",
                minimo=1,
                entero=True
            )

        self.assertEqual(resultado, 1)

    def test_rechaza_texto_en_cantidad(self):

        with patch(
            "builtins.input",
            side_effect=["abc", "3"]
        ):

            resultado = obtener_numero(
                "Cantidad: ",
                minimo=1,
                entero=True
            )

        self.assertEqual(resultado, 3)


if __name__ == "__main__":
    unittest.main()


