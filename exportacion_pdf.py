import os
import tempfile
from decimal import Decimal, DecimalException
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether
)
from reportlab.platypus.doctemplate import LayoutError

from archivos import leer_productos_factura
from calculos import calcular_producto
from configuracion import (
    obtener_configuracion_predeterminada,
    validar_configuracion
)

# ==============================
# PALETA DE COLORES DEL PDF
# ==============================

COLOR_ENCABEZADO = colors.HexColor("#172B4D")
COLOR_PRIMARIO = colors.HexColor("#2563EB")
COLOR_TEXTO = colors.HexColor("#1E293B")
COLOR_SECUNDARIO = colors.HexColor("#64748B")
COLOR_FONDO = colors.HexColor("#F3F5F8")
COLOR_BORDE = colors.HexColor("#CBD5E1")
COLOR_TOTAL_FONDO = colors.HexColor("#DBEAFE")
COLOR_TOTAL_TEXTO = colors.HexColor("#1E40AF")
COLOR_BLANCO = colors.white

def crear_estilos_pdf():

    estilos = getSampleStyleSheet()

    estilos.add(
        ParagraphStyle(
            name="PDFTitulo",
            parent=estilos["Title"],
            fontName="Helvetica-Bold",
            fontSize=24,
            leading=29,
            textColor=COLOR_BLANCO,
            alignment=TA_LEFT,
            spaceAfter=6
        )
    )

    estilos.add(
        ParagraphStyle(
            name="PDFSubtitulo",
            parent=estilos["Normal"],
            fontName="Helvetica",
            fontSize=11,
            leading=15,
            textColor=COLOR_BORDE,
            alignment=TA_LEFT
        )
    )

    estilos.add(
        ParagraphStyle(
            name="PDFSeccion",
            parent=estilos["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=12,
            leading=16,
            textColor=COLOR_ENCABEZADO,
            alignment=TA_LEFT,
            spaceBefore=10,
            spaceAfter=8
        )
    )

    estilos.add(
        ParagraphStyle(
            name="PDFTexto",
            parent=estilos["Normal"],
            fontName="Helvetica",
            fontSize=10,
            leading=14,
            textColor=COLOR_TEXTO,
            alignment=TA_LEFT
        )
    )

    estilos.add(
        ParagraphStyle(
            name="PDFProducto",
            parent=estilos["Normal"],
            fontName="Helvetica",
            fontSize=9,
            leading=12,
            textColor=COLOR_TEXTO,
            alignment=TA_LEFT
        )
    )

    estilos.add(
        ParagraphStyle(
            name="PDFPie",
            parent=estilos["Normal"],
            fontName="Helvetica",
            fontSize=9,
            leading=12,
            textColor=COLOR_SECUNDARIO,
            alignment=TA_CENTER
        )
    )

    estilos.add(
        ParagraphStyle(
            name="PDFNotaFiscal",
            parent=estilos["Italic"],
            fontName="Helvetica-Oblique",
            fontSize=8,
            leading=11,
            textColor=COLOR_SECUNDARIO,
            alignment=TA_CENTER
        )
    )

    estilos.add(
        ParagraphStyle(
            name="PDFNegocioTitulo",
            parent=estilos["Normal"],
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=15,
            textColor=COLOR_ENCABEZADO,
            alignment=TA_LEFT,
            spaceAfter=6
        )
    )

    estilos.add(
        ParagraphStyle(
            name="PDFNegocioTexto",
            parent=estilos["Normal"],
            fontName="Helvetica",
            fontSize=10,
            leading=14,
            textColor=COLOR_TEXTO,
            alignment=TA_LEFT,
            spaceAfter=3,
            splitLongWords=True
        )
    )

    return estilos

def crear_bloque_datos_negocio(
    configuracion,
    estilos,
    ancho_disponible
):
    if not configuracion["pdf"]["mostrar_datos_negocio"]:
        return None

    negocio = configuracion["negocio"]

    campos = (
        ("Nombre", "nombre"),
        ("RNC", "rnc"),
        ("Dirección", "direccion"),
        ("Teléfono", "telefono"),
        ("Correo", "correo")
    )

    datos = []

    for etiqueta, clave in campos:
        valor = negocio[clave].strip()

        if valor:
            datos.append((etiqueta, valor))

    if not datos:
        return None

    contenido = [
        Paragraph(
            "DATOS DEL NEGOCIO",
            estilos["PDFNegocioTitulo"]
        )
    ]

    for etiqueta, valor in datos:
        contenido.append(
            Paragraph(
                f"<b>{etiqueta}:</b> {escape(valor)}",
                estilos["PDFNegocioTexto"]
            )
        )

    bloque = Table(
        [[contenido]],
        colWidths=[ancho_disponible]
    )

    bloque.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), COLOR_FONDO),
            ("BOX", (0, 0), (-1, -1), 0.5, COLOR_BORDE),
            ("LEFTPADDING", (0, 0), (-1, -1), 12),
            ("RIGHTPADDING", (0, 0), (-1, -1), 12),
            ("TOPPADDING", (0, 0), (-1, -1), 10),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
            ("VALIGN", (0, 0), (-1, -1), "TOP")
        ])
    )

    return bloque

def preparar_datos_factura(nombre_archivo):

    productos = leer_productos_factura(nombre_archivo)

    if not productos:
        return None

    detalle_productos = []

    subtotal = Decimal("0.00")
    descuento = Decimal("0.00")
    base_imponible = Decimal("0.00")
    itbis = Decimal("0.00")
    total = Decimal("0.00")

    for producto in productos:

        resultado = calcular_producto(producto)

        detalle_productos.append({
            "nombre": producto["nombre"],
            "precio": producto["precio"],
            "cantidad": producto["cantidad"],
            "descuento_porcentaje": producto["descuento"],
            "subtotal": resultado["subtotal"],
            "descuento": resultado["descuento"],
            "base_imponible": resultado["base_imponible"],
            "itbis": resultado["itbis"],
            "total": resultado["total"]
        })

        subtotal += resultado["subtotal"]
        descuento += resultado["descuento"]
        base_imponible += resultado["base_imponible"]
        itbis += resultado["itbis"]
        total += resultado["total"]

    return {
        "factura": Path(nombre_archivo).name,
        "productos": detalle_productos,
        "subtotal": subtotal,
        "descuento": descuento,
        "base_imponible": base_imponible,
        "itbis": itbis,
        "total": total
    }

def formatear_moneda(valor):
    return f"RD$ {valor:,.2f}"

def simplificar_decimal_exacto(valor):

    if valor.is_zero():
        return Decimal("0")

    signo, digitos, exponente = valor.as_tuple()

    while exponente < 0 and digitos[-1] == 0:
        digitos = digitos[:-1]
        exponente += 1

    return Decimal((signo, digitos, exponente))

def obtener_longitud_decimal(valor):

    valor = simplificar_decimal_exacto(valor)

    signo, digitos, exponente = valor.as_tuple()

    cantidad_enteros = max(
        1, len(digitos) + exponente
    )

    cantidad_decimales = max(
        0, -exponente
    )

    return cantidad_enteros, cantidad_decimales

def decimal_cabe_en_columna(
    valor,
    ancho_disponible,
    prefijo="",
    sufijo="",
    decimales_minimos=0,
    separador_miles=False,
    fuente="Helvetica",
    tamano_minimo=7
):
    if not valor.is_finite():
        return False

    enteros, decimales = obtener_longitud_decimal(valor)

    decimales = max(decimales, decimales_minimos)

    ancho = (
        (enteros + decimales)
        * stringWidth("0", fuente, tamano_minimo)
    )

    if decimales > 0:
        ancho += stringWidth(".", fuente, tamano_minimo)

    if separador_miles:
        separadores = (enteros - 1) // 3
        ancho += separadores * stringWidth(
            ",", fuente, tamano_minimo
        )

    if valor.is_signed() and not valor.is_zero():
        ancho += stringWidth("-", fuente, tamano_minimo)

    ancho += stringWidth(
        prefijo + sufijo, fuente, tamano_minimo
    )

    return ancho <= ancho_disponible

def formatear_precio_unitario(valor):

    valor = simplificar_decimal_exacto(valor)

    texto = f"{valor:,f}"

    if "." in texto:
        entero, decimales = texto.split(".")
        decimales = decimales.rstrip("0").ljust(2, "0")
        texto = f"{entero}.{decimales}"
    else:
        texto += ".00"

    return f"RD$ {texto}"

def ajustar_tamano_fuente(
    texto,
    ancho_disponible,
    fuente="Helvetica",
    tamano_inicial=9,
    tamano_minimo=7
):
    tamano = tamano_inicial

    while tamano >= tamano_minimo:

        if stringWidth(texto, fuente, tamano) <= ancho_disponible:
            return tamano

        tamano -= 0.5

    return None

def exportar_factura_pdf(
    nombre_archivo,
    ruta_destino,
    configuracion=None
):

    if configuracion is None:
        configuracion = obtener_configuracion_predeterminada()

    if not validar_configuracion(
        configuracion,
        verificar_directorios=False
    ):
        return False

    try:
        ruta_origen = Path(nombre_archivo)
        ruta_destino = Path(ruta_destino)

        if ruta_destino.suffix.lower() != ".pdf":
            return False

        if ruta_origen.resolve() == ruta_destino.resolve():
            return False

        if ruta_destino.exists() and ruta_origen.exists():
            if ruta_destino.samefile(ruta_origen):
                return False

        if ruta_destino.exists():
            return False

        if not ruta_destino.parent.is_dir():
            return False

    except (OSError, ValueError, TypeError):
        return False

    try:
        datos = preparar_datos_factura(nombre_archivo)

    except DecimalException:
        return False

    if datos is None:
        return False

    fecha_generacion = datetime.now().strftime("%d/%m/%Y")

    documento = SimpleDocTemplate(
        str(ruta_destino),
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40,
        title=f"Factura de ITBIS - {datos['factura']}",
        author="Calculadora de ITBIS"
    )

    estilos = crear_estilos_pdf()

    elementos = []

    encabezado = Table(
        [
            [Paragraph("FACTURA DE ITBIS", estilos["PDFTitulo"])],
            [Paragraph("Sistema de gestión de ITBIS", estilos["PDFSubtitulo"])]
        ],
        colWidths=[documento.width - 12]
    )

    encabezado.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), COLOR_ENCABEZADO),
            ("LEFTPADDING", (0, 0), (-1, -1), 18),
            ("RIGHTPADDING", (0, 0), (-1, -1), 18),
            ("TOPPADDING", (0, 0), (-1, 0), 18),
            ("BOTTOMPADDING", (0, -1), (-1, -1), 18),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
        ])
    )

    elementos.append(encabezado)

    elementos.append(Spacer(1, 15))

    bloque_negocio = crear_bloque_datos_negocio(
        configuracion,
        estilos,
        documento.width - 12
    )

    if bloque_negocio is not None:
        elementos.append(bloque_negocio)
        elementos.append(Spacer(1, 15))

    identificacion = Table(
        [
            [
                Paragraph(
                    f"<b>FACTURA</b><br/>{escape(Path(datos['factura']).stem)}",
                    estilos["PDFTexto"]
                ),
                Paragraph(
                    f"<b>FECHA DE GENERACIÓN</b><br/>{fecha_generacion}",
                    estilos["PDFTexto"]
                )
            ]
        ],
        colWidths=[
            (documento.width - 12) * 0.55,
            (documento.width - 12) * 0.45
        ]
    )

    identificacion.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), COLOR_FONDO),
            ("LEFTPADDING", (0, 0), (-1, -1), 12),
            ("RIGHTPADDING", (0, 0), (-1, -1), 12),
            ("TOPPADDING", (0, 0), (-1, -1), 12),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LINEBELOW", (0, 0), (-1, -1), 0.5, COLOR_BORDE)
        ])
    )

    elementos.append(identificacion)

    elementos.append(Spacer(1, 20))

    elementos.append(
        Paragraph(
            "DETALLE DE PRODUCTOS",
            estilos["PDFSeccion"]
        )
    )

    elementos.append(Spacer(1, 10))

    ancho_tabla = documento.width - 12

    anchos_columnas = [
            ancho_tabla * 0.28,
            ancho_tabla * 0.18,
            ancho_tabla * 0.08,
            ancho_tabla * 0.10,
            ancho_tabla * 0.17,
            ancho_tabla * 0.19
        ]

    filas_productos = [
        ["Producto", "Precio unit.", "Cant.", "Desc.", "ITBIS", "Total"]
    ]

    for producto in datos["productos"]:

        if not decimal_cabe_en_columna(
            producto["precio"],
            anchos_columnas[1] - 12,
            prefijo="RD$ ",
            decimales_minimos=2,
            separador_miles=True
        ):
            return False

        if not decimal_cabe_en_columna(
            producto["descuento_porcentaje"],
            anchos_columnas[3] - 12,
            sufijo="%"
        ):
            return False

        filas_productos.append([
            Paragraph(
                escape(producto["nombre"]),
                estilos["PDFProducto"]
            ),
            formatear_precio_unitario(producto["precio"]),
            str(producto["cantidad"]),
            f"{simplificar_decimal_exacto(producto['descuento_porcentaje']):f}%",
            formatear_moneda(producto["itbis"]),
            formatear_moneda(producto["total"])
        ])

    ajustes_fuente = []

    for indice_fila, fila in enumerate(
        filas_productos[1:], start=1
    ):

        for indice_columna in range(1, 6):

            ancho_disponible = (
                anchos_columnas[indice_columna] - 12
            )

            tamano = ajustar_tamano_fuente(
                fila[indice_columna],
                ancho_disponible
            )

            if tamano is None:
                return False

            if tamano < 9:
                ajustes_fuente.append(
                    (
                        "FONTSIZE",
                        (indice_columna, indice_fila),
                        (indice_columna, indice_fila),
                        tamano
                    )
                )

    tabla_productos = Table(
        filas_productos,
        colWidths=anchos_columnas,
        repeatRows=1
    )

    tabla_productos.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARIO),
            ("TEXTCOLOR", (0, 0), (-1, 0), COLOR_BLANCO),
            ("TEXTCOLOR", (0, 1), (-1, -1), COLOR_TEXTO),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ALIGN", (0, 0), (0, -1), "LEFT"),
            ("ALIGN", (1, 0), (-1, 0), "CENTER"),
            ("ALIGN", (2, 1), (3, -1), "CENTER"),
            ("ALIGN", (1, 1), (1, -1), "RIGHT"),
            ("ALIGN", (4, 1), (-1, -1), "RIGHT"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                COLOR_BLANCO,
                COLOR_FONDO
            ]),
            ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDE)
        ])
    )

    tabla_productos.setStyle(
        TableStyle(ajustes_fuente)
    )

    elementos.append(tabla_productos)

    bloque_resumen = [
        Spacer(1, 20),
        Paragraph(
            "RESUMEN DE FACTURA",
            estilos["PDFSeccion"]
        ),
        Spacer(1, 10)
    ]

    filas_resumen = [
        ["Subtotal", formatear_moneda(datos["subtotal"])],
        ["Descuentos", formatear_moneda(datos["descuento"])],
        ["Base imponible", formatear_moneda(datos["base_imponible"])],
        ["ITBIS (18%)", formatear_moneda(datos["itbis"])],
        ["TOTAL A PAGAR", formatear_moneda(datos["total"])]
    ]

    anchos_resumen = [150, 150]

    ajustes_fuente_resumen = []

    for indice_fila, fila in enumerate(filas_resumen):

        es_total = indice_fila == len(filas_resumen) - 1

        fuente = "Helvetica-Bold" if es_total else "Helvetica"
        tamano_inicial = 13 if es_total else 10

        ancho_disponible = anchos_resumen[1] - 24

        tamano = ajustar_tamano_fuente(
            fila[1],
            ancho_disponible,
            fuente=fuente,
            tamano_inicial=tamano_inicial
        )

        if tamano is None:
            return False

        if tamano < tamano_inicial:
            ajustes_fuente_resumen.append(
                (
                    "FONTSIZE",
                    (1, indice_fila),
                    (1, indice_fila),
                    tamano
                )
            )

    tabla_resumen = Table(
        filas_resumen,
        colWidths=anchos_resumen,
        hAlign="RIGHT"
    )

    tabla_resumen.setStyle(
        TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("TEXTCOLOR", (0, 0), (-1, -1), COLOR_TEXTO),
            ("ALIGN", (1, 0), (1, -1), "RIGHT"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("BACKGROUND", (0, 0), (-1, -2), COLOR_FONDO),
            ("LEFTPADDING", (0, 0), (-1, -1), 12),
            ("RIGHTPADDING", (0, 0), (-1, -1), 12),
            ("TOPPADDING", (0, 0), (-1, -1), 10),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
            ("LINEBELOW", (0, 0), (-1, -2), 0.5, COLOR_BORDE),
            ("BACKGROUND", (0, -1), (-1, -1), COLOR_TOTAL_FONDO),
            ("TEXTCOLOR", (0, -1), (-1, -1), COLOR_TOTAL_TEXTO),
            ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, -1), (-1, -1), 13),
            ("TOPPADDING", (0, -1), (-1, -1), 14),
            ("BOTTOMPADDING", (0, -1), (-1, -1), 14),
            ("LINEABOVE", (0, -1), (-1, -1), 1, COLOR_PRIMARIO)
        ])
    )

    tabla_resumen.setStyle(
        TableStyle(ajustes_fuente_resumen)
    )

    bloque_resumen.append(tabla_resumen)

    bloque_resumen.append(Spacer(1, 25))

    linea_divisoria = Table(
        [[""]],
        colWidths=[documento.width - 12],
        rowHeights=[1]
    )

    linea_divisoria.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), COLOR_BORDE),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0)
        ])
    )

    bloque_resumen.append(linea_divisoria)

    bloque_resumen.append(Spacer(1, 12))

    bloque_resumen.append(
        Paragraph(
            "Generado por Calculadora de ITBIS V4.4",
            estilos["PDFPie"]
        )
    )

    bloque_resumen.append(
        Paragraph(
            "Documento de cálculo - Sin validez fiscal.",
            estilos["PDFNotaFiscal"]
        )
    )

    elementos.append(
        KeepTogether(bloque_resumen)
    )

    ruta_temporal = None

    try:
        with tempfile.NamedTemporaryFile(
            dir=ruta_destino.parent,
            prefix=".factura_",
            suffix=".pdf",
            delete=False
        ) as archivo_temporal:
            ruta_temporal = Path(archivo_temporal.name)

        documento.filename = str(ruta_temporal)
        documento.build(elementos)

        with open(ruta_temporal, "rb+") as archivo:
            os.fsync(archivo.fileno())

        if os.name == "nt":
            os.rename(ruta_temporal, ruta_destino)
        else:
            os.link(ruta_temporal, ruta_destino)

        return True

    except (OSError, LayoutError):
        return False

    finally:
        if ruta_temporal is not None:
            try:
                ruta_temporal.unlink(missing_ok=True)
            except OSError as error:
                print(f"No se pudo eliminar el archivo temporal: {error}")