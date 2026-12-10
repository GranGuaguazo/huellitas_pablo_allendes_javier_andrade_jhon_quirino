"""
Vistas de atenciones (Javier): adaptador primario sobre los casos de uso.

    GET    /api/atenciones/        listado paginado con búsqueda y filtros   200
    POST   /api/atenciones/        crea la atención con sus líneas           201
    GET    /api/atenciones/<id>/   una atención con su detalle anidado        200
    PATCH  /api/atenciones/<id>/   cambia el estado: {"estado": "realizada"}  200
    DELETE /api/atenciones/<id>/   solo si está 'agendada'                    204

«Actualizar» la entidad principal es cambiar su estado; no hay PUT (405).
Permisos por rol (PermisosPorRol): recepción no elimina atenciones (403).
Los errores los traduce api/errores.py.
"""
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from veterinaria.api.paginacion import paginar
from veterinaria.api.permissions import PermisosPorRol
from veterinaria.api.serializers_atenciones import (
    AtencionEntradaSerializer,
    AtencionSalidaSerializer,
    CambioEstadoSerializer,
    FiltroAtencionesSerializer,
)
from veterinaria.infrastructure import di
from veterinaria.infrastructure.models import AtencionModel


class _BaseAtenciones(APIView):
    permission_classes = [PermisosPorRol]
    # Solo indica a PermisosPorRol qué permisos revisar (view/add/change/delete_atencionmodel)
    queryset = AtencionModel.objects.none()


class AtencionesView(_BaseAtenciones):

    def get(self, request):
        filtros = FiltroAtencionesSerializer(data=request.query_params)
        filtros.is_valid(raise_exception=True)
        f = filtros.validated_data
        atenciones = di.listar_atenciones.ejecutar(
            estado=f.get("estado"),
            mascota_id=f.get("mascota"),
            desde=f.get("desde"),
            hasta=f.get("hasta"),
            texto=f.get("buscar") or None,
        )
        return paginar(request, self, atenciones, AtencionSalidaSerializer)

    def post(self, request):
        entrada = AtencionEntradaSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        d = entrada.validated_data
        atencion = di.crear_atencion.ejecutar(
            mascota_id=d["mascota_id"],
            fecha=d["fecha"],
            motivo=d["motivo"],
            detalles=[dict(linea) for linea in d["detalles"]],
        )
        return Response(
            AtencionSalidaSerializer(atencion).data,
            status=status.HTTP_201_CREATED,
            headers={"Location": f"/api/atenciones/{atencion.id}/"},
        )


class AtencionDetalleView(_BaseAtenciones):

    def get(self, request, atencion_id):
        atencion = di.obtener_atencion.ejecutar(atencion_id)
        return Response(AtencionSalidaSerializer(atencion).data)

    def patch(self, request, atencion_id):
        entrada = CambioEstadoSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        atencion = di.cambiar_estado_atencion.ejecutar(
            atencion_id, entrada.validated_data["estado"]
        )
        return Response(AtencionSalidaSerializer(atencion).data)

    def delete(self, request, atencion_id):
        di.eliminar_atencion.ejecutar(atencion_id)
        return Response(status=status.HTTP_204_NO_CONTENT)
