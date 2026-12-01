
import math
from decimal import Decimal, InvalidOperation


def obtener_decimal(mensaje, minimo, maximo=None,
                    minimo_inclusivo=True):

    minimo = Decimal(str(minimo))

    if maximo is not None:
        maximo = Decimal(str(maximo))

    while True:
        try:
            valor = input(mensaje).strip()
            numero = Decimal(valor)

            if not numero.is_finite():
                print("Error: introduce un número válido.")
                continue

            if minimo_inclusivo:
                if numero < minimo:
                    print(f"Error: el valor mínimo es {minimo}.")
                    continue
            else:
                if numero <= minimo:
                    print(f"Error: el valor debe ser mayor que {minimo}.")
                    continue

            if maximo is not None and numero > maximo:
                print(f"Error: el valor máximo es {maximo}.")
                continue

            return numero

        except (ValueError, InvalidOperation):
            print("Error: introduce un valor numérico válido.")


def obtener_numero(mensaje, minimo, maximo=None,
                   entero=False, minimo_inclusivo=True):

    while True:
        try:
            valor = input(mensaje).strip()

            if entero:
                numero = int(valor)
            else:
                numero = float(valor)

                if not math.isfinite(numero):
                    print("Error: introduce un número válido.")
                    continue

            if minimo_inclusivo:
                if numero < minimo:
                    print(f"Error: el valor mínimo es {minimo}.")
                    continue
            else:
                if numero <= minimo:
                    print(f"Error: el valor debe ser mayor que {minimo}.")
                    continue

            if maximo is not None and numero > maximo:
                print(f"Error: el valor máximo es {maximo}.")
                continue

            return numero

        except ValueError:
            print("Error: introduce un valor numérico válido.")

def validar_nombre_producto(nombre):

    if not isinstance(nombre, str):
        return False

    if not nombre.strip():
        return False

    if nombre.splitlines() != [nombre]:
        return False

    textos_reservados = (
        "DETALLE DE PRODUCTOS",
        "RESUMEN DE FACTURA"
    )

    for texto in textos_reservados:
        if texto in nombre:
            return False

    return True