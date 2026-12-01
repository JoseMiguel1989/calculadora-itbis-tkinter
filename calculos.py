
from decimal import Decimal, ROUND_HALF_UP

TASA_ITBIS = Decimal("0.18")
DOS_DECIMALES = Decimal("0.01")


def calcular_producto(producto):
    precio = producto["precio"]
    descuento_porcentaje = producto["descuento"]
    cantidad = producto["cantidad"]

    subtotal = precio * cantidad

    subtotal = subtotal.quantize(
        DOS_DECIMALES,
        rounding=ROUND_HALF_UP
    )

    descuento = subtotal * (
        descuento_porcentaje / Decimal("100")
    )

    descuento = descuento.quantize(
        DOS_DECIMALES,
        rounding=ROUND_HALF_UP
    )

    base_imponible = subtotal - descuento

    base_imponible = base_imponible.quantize(
        DOS_DECIMALES,
        rounding=ROUND_HALF_UP
    )

    itbis = base_imponible * TASA_ITBIS

    itbis = itbis.quantize(
        DOS_DECIMALES,
        rounding=ROUND_HALF_UP
    )

    total = base_imponible + itbis

    total = total.quantize(
        DOS_DECIMALES,
        rounding=ROUND_HALF_UP
    )

    resultado = {
        "nombre": producto["nombre"],
        "subtotal": subtotal,
        "descuento": descuento,
        "base_imponible": base_imponible,
        "itbis": itbis,
        "total": total
    }

    return resultado