
import unittest
from decimal import Decimal

from calculos import calcular_producto


class TestCalcularProducto(unittest.TestCase):

    def test_calculo_producto_con_descuento(self):

        producto = {
            "nombre": "Monitor",
            "precio": Decimal("5000.00"),
            "cantidad": 1,
            "descuento": Decimal("10")
        }

        resultado = calcular_producto(producto)

        self.assertEqual(resultado["subtotal"], Decimal("5000.00"))
        self.assertEqual(resultado["descuento"], Decimal("500.00"))
        self.assertEqual(resultado["base_imponible"], Decimal("4500.00"))
        self.assertEqual(resultado["itbis"], Decimal("810.00"))
        self.assertEqual(resultado["total"], Decimal("5310.00"))

    def test_calculo_producto_con_descuento_total(self):

        producto = {
            "nombre": "Teclado",
            "precio": Decimal("5000.00"),
            "cantidad": 1,
            "descuento": Decimal("100")
        }

        resultado = calcular_producto(producto)

        self.assertEqual(resultado["subtotal"], Decimal("5000.00"))
        self.assertEqual(resultado["descuento"], Decimal("5000.00"))
        self.assertEqual(resultado["base_imponible"], Decimal("0.00"))
        self.assertEqual(resultado["itbis"], Decimal("0.00"))
        self.assertEqual(resultado["total"], Decimal("0.00"))

    
    def test_calculo_producto_con_cantidad_multiple(self):

        producto = {
            "nombre": "Mouse",
            "precio": Decimal("1500.00"),
            "cantidad": 2,
            "descuento": Decimal("0")
        }

        resultado = calcular_producto(producto)

        self.assertEqual(resultado["subtotal"], Decimal("3000.00"))
        self.assertEqual(resultado["descuento"], Decimal("0.00"))
        self.assertEqual(resultado["base_imponible"], Decimal("3000.00"))
        self.assertEqual(resultado["itbis"], Decimal("540.00"))
        self.assertEqual(resultado["total"], Decimal("3540.00"))

    
    def test_calculo_producto_con_decimales(self):

        producto = {
            "nombre": "Cable HDMI",
            "precio": Decimal("250.75"),
            "cantidad": 2,
            "descuento": Decimal("5")
        }

        resultado = calcular_producto(producto)

        self.assertEqual(resultado["subtotal"], Decimal("501.50"))
        self.assertEqual(resultado["descuento"], Decimal("25.08"))
        self.assertEqual(resultado["base_imponible"], Decimal("476.42"))
        self.assertEqual(resultado["itbis"], Decimal("85.76"))
        self.assertEqual(resultado["total"], Decimal("562.18"))

    
    def test_calculo_producto_sin_descuento(self):

        producto = {
            "nombre": "Teclado",
            "precio": Decimal("2000.00"),
            "cantidad": 1,
            "descuento": Decimal("0")
        }

        resultado = calcular_producto(producto)

        self.assertEqual(resultado["subtotal"], Decimal("2000.00"))
        self.assertEqual(resultado["descuento"], Decimal("0.00"))
        self.assertEqual(resultado["base_imponible"], Decimal("2000.00"))
        self.assertEqual(resultado["itbis"], Decimal("360.00"))
        self.assertEqual(resultado["total"], Decimal("2360.00"))    

if __name__ == "__main__":
    unittest.main()
