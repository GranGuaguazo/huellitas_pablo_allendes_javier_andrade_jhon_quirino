"""
Manejo uniforme de errores de la API (EXCEPTION_HANDLER de settings).

Todos los errores responden con el mismo JSON:

    {
        "mensaje": "La mascota 1 ya tiene una atención agendada el 05-12-2026.",
        "campo": "fecha",          # campo con error, o null
        "errores": {}              # en un 400: todos los errores por campo
    }

Códigos:
    400  datos inválidos (serializer o DatoInvalido)
    401  sin sesión            403  sin permiso
    404  no existe (NoEncontrado, ruta o página inexistente)
    409  Duplicado, EnUso, ReglaIncumplida, TransicionInvalida, o una
         restricción de Oracle (UNIQUE, FK, CHECK) que se escapó del caso de uso
    503  Oracle no responde    500  error no previsto (se registra en el log)

Los casos de uso no saben de HTTP: la traducción a códigos vive solo aquí.
"""
import logging

from django.db import DatabaseError, IntegrityError
from django.http import JsonResponse
from django.views.defaults import page_not_found
from rest_framework import exceptions
from rest_framework.response import Response
from rest_framework.settings import api_settings
from rest_framework.views import exception_handler, set_rollback

from veterinaria.application.exceptions import (
    DatoInvalido,
    Duplicado,
    EnUso,
    ErrorNegocio,
    NoEncontrado,
    ReglaIncumplida,
    TransicionInvalida,
)

logger = logging.getLogger(__name__)

ESTADO_POR_ERROR = (
    (NoEncontrado, 404),
    (DatoInvalido, 400),
    (Duplicado, 409),
    (EnUso, 409),
    (ReglaIncumplida, 409),
    (TransicionInvalida, 409),
)


def cuerpo_error(mensaje, campo=None, errores=None):
    return {"mensaje": mensaje, "campo": campo, "errores": errores or {}}


def estado_http(exc: ErrorNegocio) -> int:
    for clase, estado in ESTADO_POR_ERROR:
        if isinstance(exc, clase):
            return estado
    return 409  # ErrorNegocio genérico: una regla del negocio


def primer_error(detalle, ruta=None):
    """(campo, mensaje) del primer error de un ValidationError, aunque esté anidado.

    Los campos anidados se nombran como 'detalles[0].cantidad'.
    """
    if isinstance(detalle, dict):
        for clave, valor in detalle.items():
            if clave == api_settings.NON_FIELD_ERRORS_KEY:
                sub = ruta
            elif isinstance(clave, int) or str(clave).isdigit():
                sub = f"{ruta or ''}[{clave}]"
            else:
                sub = f"{ruta}.{clave}" if ruta else str(clave)
            encontrado = primer_error(valor, sub)
            if encontrado:
                return encontrado
        return None
    if isinstance(detalle, list):
        for i, valor in enumerate(detalle):
            if isinstance(valor, dict):
                encontrado = primer_error(valor, f"{ruta or ''}[{i}]")
            elif isinstance(valor, list):
                encontrado = primer_error(valor, ruta)
            else:
                return ruta, str(valor)
            if encontrado:
                return encontrado
        return None
    return ruta, str(detalle)


def manejar_error(exc, context):
    if isinstance(exc, ErrorNegocio):
        set_rollback()
        return Response(cuerpo_error(exc.mensaje, exc.campo), status=estado_http(exc))

    if isinstance(exc, IntegrityError):
        # Segunda barrera: Oracle rechazó el dato (UNIQUE, FK o CHECK)
        logger.warning("Restricción de Oracle: %s", exc)
        set_rollback()
        return Response(
            cuerpo_error("La operación no se pudo guardar: choca con datos existentes."),
            status=409,
        )

    if isinstance(exc, DatabaseError):
        logger.exception("Error de base de datos", exc_info=exc)
        set_rollback()
        return Response(
            cuerpo_error("La base de datos no está disponible. Intente de nuevo en un momento."),
            status=503,
        )

    respuesta = exception_handler(exc, context)  # APIException, Http404, PermissionDenied
    if respuesta is None:
        logger.exception("Error no controlado", exc_info=exc)
        set_rollback()
        return Response(cuerpo_error("Error interno del servidor."), status=500)

    if isinstance(exc, exceptions.ValidationError):
        campo, mensaje = primer_error(exc.detail) or (None, "Datos inválidos.")
        errores = exc.detail if isinstance(exc.detail, dict) else {}
        respuesta.data = cuerpo_error(mensaje, campo, errores)
    else:
        datos = respuesta.data if isinstance(respuesta.data, dict) else {}
        respuesta.data = cuerpo_error(str(datos.get("detail", "Error en la petición.")))
    return respuesta


def ruta_no_encontrada(request, exception):
    """handler404 del proyecto: JSON bajo /api/, la página normal en el resto (admin)."""
    if request.path.startswith("/api/"):
        return JsonResponse(cuerpo_error("La ruta no existe."), status=404)
    return page_not_found(request, exception)
