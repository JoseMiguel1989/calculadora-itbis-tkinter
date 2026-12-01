
from decimal import Decimal

from validaciones import obtener_decimal, obtener_numero
from calculos import calcular_producto
from archivos import (
  generar_texto_factura,
  guardar_factura,
  obtener_nombre_factura,
  listar_facturas,
  leer_factura,
  leer_productos_factura,
  eliminar_factura,
  buscar_factura,
  obtener_detalles_factura,
  exportar_factura_csv,
  exportar_reporte_csv
)

def consultar_facturas():
    facturas = listar_facturas()

    if not facturas:
        print("\nNo hay facturas guardadas.")
        return

    print("\n========== FACTURAS GUARDADAS ==========")

    for indice, nombre_archivo in enumerate(facturas, start=1):
        print(f"{indice}. {nombre_archivo}")

    print("========================================")

    seleccion = obtener_numero(
      "\nSelecciona el número de la factura que deseas consultar: ",
      minimo=1,
      entero=True
    )

    while seleccion > len(facturas):
        print("Número de factura no válido.")
        seleccion = obtener_numero(
        "Selecciona un número de la lista: ",
        minimo=1,
        entero=True
)

    nombre_archivo = facturas[seleccion - 1]
    contenido = leer_factura(nombre_archivo)

    if contenido is None:
        print("\nNo se pudo leer la factura.")
    elif not contenido.strip():
        print("\nLa factura está vacía.")
    else:
        print("\n" + contenido)

def eliminar_factura_guardada():
    facturas = listar_facturas()

    if not facturas:
        print("\nNo hay facturas guardadas para eliminar.")
        return

    print("\n========== ELIMINAR FACTURA ==========")

    for indice, nombre_archivo in enumerate(facturas, start=1):
        print(f"{indice}. {nombre_archivo}")

    print("======================================")

    seleccion = obtener_numero(
        "\nSelecciona el número de la factura que deseas eliminar: ",
        minimo=1,
        entero=True
    )

    while seleccion > len(facturas):
        print("Número de factura no válido.")

        seleccion = obtener_numero(
            "Selecciona un número de la lista: ",
            minimo=1,
            entero=True
        )

    nombre_archivo = facturas[seleccion - 1]

    print(f"\nFactura seleccionada: {nombre_archivo}")

    confirmacion = input(
        "¿Estás seguro de que deseas eliminar esta factura? (s/n): "
    ).strip().lower()

    while confirmacion not in ("s", "n"):
        print("Respuesta inválida. Escribe s o n.")

        confirmacion = input(
            "¿Confirmas la eliminación? (s/n): "
        ).strip().lower()

    if confirmacion == "s":
        eliminada = eliminar_factura(nombre_archivo)

        if eliminada:
            print("\nFactura eliminada correctamente.")
        else:
            print("\nNo se pudo eliminar la factura.")
    else:
        print("\nEliminación cancelada.")

def buscar_factura_guardada():
    print("\n========== BUSCAR FACTURA ==========")

    termino = input(
        "Introduce el número o nombre de la factura que deseas buscar: "
    ).strip()

    while not termino:
        print("La búsqueda no puede estar vacía.")

        termino = input(
            "Introduce un número o nombre válido: "
        ).strip()

    resultados = buscar_factura(termino)

    if not resultados:
        print("\nNo se encontraron facturas.")
        return

    print("\n========== RESULTADOS DE BÚSQUEDA ==========")

    for indice, nombre_archivo in enumerate(resultados, start=1):
        print(f"{indice}. {nombre_archivo}")

    print("============================================")

def editar_factura_guardada():
    facturas = listar_facturas()

    if not facturas:
        print("\nNo hay facturas guardadas.")
        return

    print("\n========== EDITAR FACTURA ==========")

    for indice, nombre_archivo in enumerate(facturas, start=1):
        print(f"{indice}. {nombre_archivo}")

    print("====================================")

    seleccion = obtener_numero(
        "\nSelecciona el número de la factura: ",
        minimo=1,
        entero=True
    )

    while seleccion > len(facturas):
        print("Número de factura no válido.")

        seleccion = obtener_numero(
            "Selecciona un número de la lista: ",
            minimo=1,
            entero=True
        )

    nombre_archivo = facturas[seleccion - 1]

    productos = leer_productos_factura(nombre_archivo)

    if productos is None:
        print("\nEsta factura no contiene el detalle de productos necesario para editarla.")
        return

    print("\nProductos cargados correctamente.")
    print("\n========== PRODUCTOS DE LA FACTURA ==========")

    for indice, producto in enumerate(productos, start=1):
        print(f"\nProducto {indice}:")
        print(f"Nombre: {producto['nombre']}")
        print(f"Precio unitario: RD$ {producto['precio']:,.2f}")
        print(f"Cantidad: {producto['cantidad']}")
        print(f"Descuento: {producto['descuento']}%")

    print("=============================================")

    while True:
        print("\n========== OPCIONES DE EDICIÓN ==========")
        print("1. Modificar producto")
        print("2. Agregar producto")
        print("3. Eliminar producto")
        print("4. Guardar cambios")
        print("5. Cancelar edición")
        print("=========================================")

        opcion = obtener_numero(
            "Selecciona una opción: ",
            minimo=1,
            maximo=5,
            entero=True
        )

        if opcion == 5:
            print("\nEdición cancelada. No se guardaron cambios.")
            break

        elif opcion == 1:
            print("\n========== MODIFICAR PRODUCTO ==========")

            for indice, producto in enumerate(productos, start=1):
                print(f"{indice}. {producto['nombre']}")

            print("========================================")

            seleccion = obtener_numero(
                "Selecciona el número del producto: ",
                minimo=1,
                maximo=len(productos),
                entero=True
            )

            producto = productos[seleccion - 1]

            print("\nProducto seleccionado:")
            print(f"Nombre: {producto['nombre']}")
            print(f"Precio: RD$ {producto['precio']:,.2f}")
            print(f"Cantidad: {producto['cantidad']}")
            print(f"Descuento: {producto['descuento']}%")
            modificar_producto(producto)

        elif opcion == 2:
            nuevo_producto = registrar_producto()
            productos.append(nuevo_producto)

            print("\nProducto agregado correctamente.")

        elif opcion == 3:
            if len(productos) == 1:
                print("\nNo puedes eliminar el único producto de la factura.")
                continue

            print("\n========== ELIMINAR PRODUCTO ==========")

            for indice, producto in enumerate(productos, start=1):
                print(f"{indice}. {producto['nombre']}")

            print("=======================================")

            seleccion = obtener_numero(
                "Selecciona el número del producto que deseas eliminar: ",
                minimo=1,
                maximo=len(productos),
                entero=True
            )

            producto = productos[seleccion - 1]

            print(f"\nProducto seleccionado: {producto['nombre']}")

            confirmacion = input(
                "¿Seguro que deseas eliminar este producto? (s/n): "
            ).strip().lower()

            if confirmacion == "s":
                productos.pop(seleccion - 1)
                print("\nProducto eliminado correctamente.")
            else:
                print("\nOperación cancelada. El producto se conserva.")

        elif opcion == 4:
            resultado = mostrar_factura(productos)

            texto = generar_texto_factura(resultado)

            guardado = guardar_factura(texto, nombre_archivo)

            if guardado:
                print("\nFactura actualizada correctamente.")
                break
            else:
                print("\nError: no se pudieron guardar los cambios.")

def mostrar_detalles_factura():
    facturas = listar_facturas()

    if not facturas:
        print("\nNo hay facturas guardadas.")
        return

    print("\n========== DETALLES DE FACTURAS ==========")

    for indice, nombre_archivo in enumerate(facturas, start=1):
        print(f"{indice}. {nombre_archivo}")

    print("==========================================")

    seleccion = obtener_numero(
        "\nSelecciona el número de la factura: ",
        minimo=1,
        entero=True
    )

    while seleccion > len(facturas):
        print("Número de factura no válido.")

        seleccion = obtener_numero(
            "Selecciona un número de la lista: ",
            minimo=1,
            entero=True
        )

    nombre_archivo = facturas[seleccion - 1]
    detalles = obtener_detalles_factura(nombre_archivo)

    if detalles is None:
        print("\nNo se pudieron obtener los detalles de la factura.")
        return

    print("\n========== DETALLES DE LA FACTURA ==========")
    print(f"Nombre: {detalles['nombre']}")
    print(f"Tamaño: {detalles['tamano']} bytes")
    print(f"Tamaño en KB: {detalles['tamano'] / 1024:.2f} KB")
    print(
        "Última modificación: "
        f"{detalles['fecha_modificacion'].strftime('%d/%m/%Y %H:%M:%S')}"
    )
    print("============================================")

def registrar_producto():
    print("\n--- REGISTRO DE PRODUCTO ---")

    nombre = input("Nombre del producto: ").strip()

    while not nombre:
        print("Error: el nombre no puede estar vacío.")
        nombre = input("Nombre del producto: ").strip()

    precio = obtener_decimal(
        "Precio unitario (RD$): ",
        minimo="0",
        minimo_inclusivo=False
    )

    cantidad = obtener_numero(
        "Cantidad: ",
        minimo=1,
        entero=True
    )

    descuento = obtener_decimal(
        "Descuento (%): ",
        minimo="0",
        maximo="100"
    )

    producto = {
        "nombre": nombre,
        "precio": precio,
        "cantidad": cantidad,
        "descuento": descuento
    }

    return producto

def modificar_producto(producto):
    print("\n--- MODIFICACIÓN DE PRODUCTO ---")

    print(f"Nombre actual: {producto['nombre']}")
    print(f"Precio actual: RD$ {producto['precio']:,.2f}")
    print(f"Cantidad actual: {producto['cantidad']}")
    print(f"Descuento actual: {producto['descuento']}%")

    nuevo_nombre = input(
        "\nNuevo nombre (Enter para conservar el actual): "
    ).strip()

    if nuevo_nombre:
        producto["nombre"] = nuevo_nombre

    nuevo_precio = input(
        "Nuevo precio (Enter para conservar el actual): "
    ).strip()

    if nuevo_precio:
        producto["precio"] = obtener_decimal(
            "Introduce el nuevo precio (RD$): ",
            minimo="0",
            minimo_inclusivo=False
        )

    nueva_cantidad = input(
        "Nueva cantidad (Enter para conservar la actual): "
    ).strip()

    if nueva_cantidad:
        producto["cantidad"] = obtener_numero(
            "Introduce la nueva cantidad: ",
            minimo=1,
            entero=True
        )

    nuevo_descuento = input(
        "Nuevo descuento (Enter para conservar el actual): "
    ).strip()

    if nuevo_descuento:
        producto["descuento"] = obtener_decimal(
            "Introduce el nuevo descuento (%): ",
            minimo="0",
            maximo="100"
        )

    print("\nProducto actualizado correctamente.")
    print(f"Nombre: {producto['nombre']}")
    print(f"Precio: RD$ {producto['precio']:,.2f}")
    print(f"Cantidad: {producto['cantidad']}")
    print(f"Descuento: {producto['descuento']}%")

def mostrar_factura(productos):
    subtotal_general = Decimal("0.00")
    descuentos_generales = Decimal("0.00")
    base_imponible_general = Decimal("0.00")
    itbis_general = Decimal("0.00")
    total_general = Decimal("0.00")

    print("\n")
    print("=" * 55)
    print("             FACTURA DE PRODUCTOS")
    print("=" * 55)

    for producto in productos:
        factura = calcular_producto(producto)

        print(f"\nProducto: {factura['nombre']}")
        print(f"Subtotal: RD$ {factura['subtotal']:,.2f}")
        print(f"Descuento: RD$ {factura['descuento']:,.2f}")
        print(f"Base imponible: RD$ {factura['base_imponible']:,.2f}")
        print(f"ITBIS: RD$ {factura['itbis']:,.2f}")
        print(f"Total: RD$ {factura['total']:,.2f}")

        subtotal_general += factura["subtotal"]
        descuentos_generales += factura["descuento"]
        base_imponible_general += factura["base_imponible"]
        itbis_general += factura["itbis"]
        total_general += factura["total"]

    print("\n")
    print("=" * 55)
    print("             RESUMEN DE FACTURA")
    print("=" * 55)

    print(f"Subtotal general: RD$ {subtotal_general:,.2f}")
    print(f"Descuentos: RD$ {descuentos_generales:,.2f}")
    print(f"Base imponible: RD$ {base_imponible_general:,.2f}")
    print(f"ITBIS: RD$ {itbis_general:,.2f}")

    print("-" * 55)
    print(f"TOTAL A PAGAR: RD$ {total_general:,.2f}")
    print("=" * 55)

    resultado = {
       "nombre": "Factura de productos",
       "productos": productos,
       "subtotal": subtotal_general,
       "descuento": descuentos_generales,
       "base_imponible": base_imponible_general,
       "itbis": itbis_general,
       "total": total_general
    }

    return resultado

def exportar_factura_guardada():
    facturas = listar_facturas()

    if not facturas:
        print("\nNo hay facturas guardadas para exportar.")
        return

    print("\n========== FACTURAS DISPONIBLES ==========")

    for indice, nombre_archivo in enumerate(facturas, start=1):
        print(f"{indice}. {nombre_archivo}")

    print("==========================================")

    seleccion = obtener_numero(
        "\nSelecciona la factura que deseas exportar: ",
        minimo=1,
        maximo=len(facturas),
        entero=True
    )

    nombre_archivo = facturas[seleccion - 1]

    ruta_csv = exportar_factura_csv(nombre_archivo)

    if ruta_csv:
        print(f"\nFactura exportada correctamente: {ruta_csv}")
    else:
        print("\nNo se pudo exportar la factura.")

def exportar_reporte_facturas():
    ruta_csv = exportar_reporte_csv()

    if ruta_csv:
        print(f"\nReporte consolidado exportado correctamente: {ruta_csv}")
    else:
        print("\nNo hay facturas válidas para generar el reporte o ocurrió un error.")

def main():
    print("=" * 55)
    print("       CALCULADORA DE ITBIS - VERSION 3.9")
    print("=" * 55)

    while True:
        print("\n========== MENÚ PRINCIPAL ==========")
        print("1. Registrar nueva factura")
        print("2. Consultar facturas guardadas")
        print("3. Buscar factura")
        print("4. Eliminar factura")
        print("5. Ver detalles de una factura")
        print("6. Editar factura")
        print("7. Salir")
        print("8. Exportar una factura a CSV")
        print("9. Exportar reporte consolidado a CSV")
        print("============================================")

        opcion = obtener_numero(
            "Selecciona una opción: ",
            minimo=1,
            maximo=9,
            entero=True
        )

        if opcion == 1:
            productos = []

            while True:
                producto = registrar_producto()
                productos.append(producto)

                continuar = input(
                    "\n¿Deseas registrar otro producto? (s/n): "
                ).strip().lower()

                while continuar not in ("s", "n"):
                    print("Respuesta inválida. Escribe s o n.")

                    continuar = input(
                        "¿Deseas registrar otro producto? (s/n): "
                    ).strip().lower()

                if continuar == "n":
                    break

            resultado = mostrar_factura(productos)
            texto = generar_texto_factura(resultado)

            guardar = input(
                "\n¿Deseas guardar la factura? (s/n): "
            ).strip().lower()

            while guardar not in ("s", "n"):
                print("Respuesta inválida. Escribe s o n.")

                guardar = input(
                    "¿Deseas guardar la factura? (s/n): "
                ).strip().lower()

            if guardar == "s":
                nombre_archivo = obtener_nombre_factura()
                guardado = guardar_factura(texto, nombre_archivo)

                if guardado:
                    print(
                        f"\nFactura guardada correctamente como {nombre_archivo}."
                    )
                else:
                    print("\nError al guardar la factura.")

        elif opcion == 3:
            buscar_factura_guardada()

        elif opcion == 4:
           eliminar_factura_guardada()

        elif opcion == 6:
            editar_factura_guardada()

        elif opcion == 7:
            print("\nGracias por utilizar la calculadora de ITBIS.")
            break

        elif opcion == 8:
            exportar_factura_guardada()

        elif opcion == 9:
            exportar_reporte_facturas()

if __name__ == "__main__":
    main()