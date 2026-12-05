import json
import os
import re
import tempfile

from decimal import Decimal, InvalidOperation
from pathlib import Path

# ==============================
# CONSTANTES DE CONFIGURACION
# ==============================

VERSION_ESQUEMA = 1

DIRECTORIO_PROYECTO = Path(__file__).resolve().parent

RUTA_CONFIGURACION = DIRECTORIO_PROYECTO / "configuracion.json"

PREFIJO_TEMPORAL = ".configuracion_"
SUFIJO_TEMPORAL = ".tmp"

# ==============================
# CONFIGURACION PREDETERMINADA
# ==============================

def obtener_configuracion_predeterminada():
    """Devuelve una nueva configuracion predeterminada."""

    return {
        "version_esquema": VERSION_ESQUEMA,
        "negocio": {
            "nombre": "",
            "rnc": "",
            "direccion": "",
            "telefono": "",
            "correo": ""
        },
        "pdf": {
            "mostrar_datos_negocio": True,
            "titulo": "FACTURA DE ITBIS",
            "mensaje_pie": ""
        },
        "exportacion": {
            "carpeta_pdf": "",
            "carpeta_csv": "exportaciones/",
            "abrir_pdf_automaticamente": False
        },
        "general": {
            "cantidad_inicial": 1,
            "descuento_inicial": "0"
        }
    }

# ==============================
# VALIDACIONES DE CONFIGURACION
# ==============================

def validar_texto(valor, longitud_maxima, obligatorio=False):
    """Valida el tipo, longitud y contenido de un texto."""

    if not isinstance(valor, str):
        return False

    if len(valor) > longitud_maxima:
        return False

    if obligatorio and not valor.strip():
        return False

    if re.search(r"[\x00-\x1f\x7f-\x9f\ud800-\udfff]", valor):
        return False

    return True

def validar_datos_negocio(negocio):
    """Valida los datos comerciales de la configuracion."""

    if not isinstance(negocio, dict):
        return False

    campos_esperados = {
        "nombre",
        "rnc",
        "direccion",
        "telefono",
        "correo"
    }

    if set(negocio) != campos_esperados:
        return False

    if not validar_texto(negocio["nombre"], 100):
        return False

    if not validar_texto(negocio["rnc"], 9):
        return False

    if negocio["rnc"]:
        if not re.fullmatch(r"[0-9]{9}", negocio["rnc"]):
            return False

    if not validar_texto(negocio["direccion"], 200):
        return False

    if not validar_texto(negocio["telefono"], 25):
        return False

    if not validar_texto(negocio["correo"], 254):
        return False

    if negocio["correo"]:
        if not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+",
            negocio["correo"]
        ):
            return False

    return True

def validar_preferencias_pdf(pdf):
    """Valida las preferencias de exportacion PDF."""

    if not isinstance(pdf, dict):
        return False

    campos_esperados = {
        "mostrar_datos_negocio",
        "titulo",
        "mensaje_pie"
    }

    if set(pdf) != campos_esperados:
        return False

    if type(pdf["mostrar_datos_negocio"]) is not bool:
        return False

    if not validar_texto(pdf["titulo"], 60, obligatorio=True):
        return False

    if not validar_texto(pdf["mensaje_pie"], 200):
        return False

    return True

def validar_formato_ruta(ruta, permitir_vacio=False):
    """Valida el formato basico de una ruta sin consultar su existencia."""

    if not isinstance(ruta, str):
        return False

    if ruta == "":
        return permitir_vacio

    if not ruta.strip():
        return False

    if re.search(r"[\x00-\x1f\x7f-\x9f\ud800-\udfff]", ruta):
        return False

    return True

def validar_directorio(ruta, permitir_vacio=False):
    """Comprueba si una ruta corresponde a un directorio existente."""

    if not validar_formato_ruta(ruta, permitir_vacio):
        return False

    if ruta == "":
        return True

    try:
        directorio = Path(ruta)

        if not directorio.is_absolute():
            directorio = DIRECTORIO_PROYECTO / directorio

        return directorio.is_dir()

    except (OSError, ValueError):
        return False

def validar_preferencias_exportacion(
    exportacion,
    verificar_directorios=True
):
    """Valida las preferencias de exportacion."""

    if not isinstance(exportacion, dict):
        return False

    campos_esperados = {
        "carpeta_pdf",
        "carpeta_csv",
        "abrir_pdf_automaticamente"
    }

    if set(exportacion) != campos_esperados:
        return False

    carpeta_pdf = exportacion["carpeta_pdf"]
    carpeta_csv = exportacion["carpeta_csv"]

    if not validar_formato_ruta(
        carpeta_pdf,
        permitir_vacio=True
    ):
        return False

    if not validar_formato_ruta(carpeta_csv):
        return False

    if type(exportacion["abrir_pdf_automaticamente"]) is not bool:
        return False

    if verificar_directorios:

        if not validar_directorio(
            carpeta_pdf,
            permitir_vacio=True
        ):
            return False

        if carpeta_csv == "exportaciones/":
            try:
                directorio_csv = DIRECTORIO_PROYECTO / carpeta_csv

                if directorio_csv.exists() or directorio_csv.is_symlink():
                    if not directorio_csv.is_dir():
                        return False

            except (OSError, ValueError):
                return False

        elif not validar_directorio(carpeta_csv):
            return False

    return True

def validar_preferencias_generales(general):
    """Valida las preferencias generales de la aplicacion."""

    if not isinstance(general, dict):
        return False

    campos_esperados = {
        "cantidad_inicial",
        "descuento_inicial"
    }

    if set(general) != campos_esperados:
        return False

    cantidad = general["cantidad_inicial"]

    if type(cantidad) is not int:
        return False

    if cantidad < 1:
        return False

    descuento = general["descuento_inicial"]

    if not isinstance(descuento, str):
        return False

    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", descuento):
        return False

    try:
        descuento_decimal = Decimal(descuento)

        if not descuento_decimal.is_finite():
            return False

        if not Decimal("0") <= descuento_decimal <= Decimal("100"):
            return False

    except InvalidOperation:
        return False

    return True

def validar_configuracion(
    configuracion,
    verificar_directorios=True
):
    """Valida la estructura completa de la configuracion."""

    if not isinstance(configuracion, dict):
        return False

    campos_esperados = {
        "version_esquema",
        "negocio",
        "pdf",
        "exportacion",
        "general"
    }

    if set(configuracion) != campos_esperados:
        return False

    if type(configuracion["version_esquema"]) is not int:
        return False

    if configuracion["version_esquema"] != VERSION_ESQUEMA:
        return False

    if not validar_datos_negocio(configuracion["negocio"]):
        return False

    if not validar_preferencias_pdf(configuracion["pdf"]):
        return False

    if not validar_preferencias_exportacion(
        configuracion["exportacion"],
        verificar_directorios=verificar_directorios
    ):
        return False

    if not validar_preferencias_generales(
        configuracion["general"]
    ):
        return False

    return True

# ==============================
# CARGA DE CONFIGURACION
# ==============================

def detectar_claves_duplicadas(pares):
    """Construye un diccionario rechazando claves JSON duplicadas."""

    resultado = {}

    for clave, valor in pares:

        if clave in resultado:
            raise ValueError(
                f"Clave JSON duplicada: {clave}"
            )

        resultado[clave] = valor

    return resultado

def cargar_configuracion(ruta=None):
    """Carga la configuracion y devuelve los datos y una advertencia."""

    configuracion_predeterminada = (
        obtener_configuracion_predeterminada()
    )

    try:
        ruta_archivo = (
            RUTA_CONFIGURACION
            if ruta is None
            else Path(ruta)
        )

        with ruta_archivo.open(
            "r",
            encoding="utf-8"
        ) as archivo:

            configuracion = json.load(
                archivo,
                object_pairs_hook=detectar_claves_duplicadas
            )

    except FileNotFoundError:
        return configuracion_predeterminada, None

    except (OSError, ValueError, TypeError, RecursionError):
        return (
            configuracion_predeterminada,
            "No fue posible leer la configuracion guardada. "
            "Se utilizaran los valores predeterminados."
        )

    if not validar_configuracion(
        configuracion,
        verificar_directorios=False
    ):
        return (
            configuracion_predeterminada,
            "La configuracion guardada es invalida o incompatible. "
            "Se utilizaran los valores predeterminados."
        )

    if not validar_configuracion(configuracion):
        return (
            configuracion,
            "Uno o mas directorios de exportacion no estan "
            "disponibles. Se conservaran las preferencias guardadas."
        )

    return configuracion, None

# ==============================
# GUARDADO DE CONFIGURACION
# ==============================

def guardar_configuracion(configuracion, ruta=None):
    """Guarda la configuracion mediante una escritura atomica."""

    ruta_temporal = None

    try:

        if not validar_configuracion(configuracion):
            return (
                False,
                "La configuracion contiene datos invalidos "
                "o directorios no disponibles."
            )

        ruta_archivo = (
            RUTA_CONFIGURACION
            if ruta is None
            else Path(ruta)
        )

        if ruta_archivo.suffix.lower() != ".json":
            return (
                False,
                "El archivo de configuracion debe "
                "tener extension .json."
            )

        if not ruta_archivo.parent.is_dir():
            return (
                False,
                "El directorio de configuracion no existe."
            )

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=ruta_archivo.parent,
            prefix=PREFIJO_TEMPORAL,
            suffix=SUFIJO_TEMPORAL,
            delete=False
        ) as archivo_temporal:

            ruta_temporal = Path(archivo_temporal.name)

            json.dump(
                configuracion,
                archivo_temporal,
                ensure_ascii=False,
                indent=4,
                allow_nan=False
            )

            archivo_temporal.write("\n")

            archivo_temporal.flush()

            os.fsync(archivo_temporal.fileno())

        os.replace(ruta_temporal, ruta_archivo)

        return True, None

    except (OSError, ValueError, TypeError, RecursionError):
        return (
            False,
            "No fue posible guardar la configuracion."
        )

    finally:

        if ruta_temporal is not None:

            try:
                ruta_temporal.unlink(missing_ok=True)

            except OSError as error:
                print(
                    "No se pudo eliminar el archivo "
                    f"temporal de configuracion: {error}"
                )

# ==============================
# RESTAURACION DE CONFIGURACION
# ==============================

def restaurar_configuracion(ruta=None):
    """Restaura y guarda la configuracion predeterminada."""

    configuracion = obtener_configuracion_predeterminada()

    resultado, error = guardar_configuracion(
        configuracion,
        ruta
    )

    if not resultado:
        return False, None, error

    return True, configuracion, None