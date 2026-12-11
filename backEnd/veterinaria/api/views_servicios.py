"""
Vistas de servicios (Jhon): adaptador primario sobre los casos de uso.

    GET    /api/servicios/?buscar=&activo=&page=&page_size=   listado paginado   200
    POST   /api/servicios/                                    crea el servicio    201
    GET    /api/servicios/<id>/                               un servicio         200
    PUT    /api/servicios/<id>/                               reemplaza datos     200
    PATCH  /api/servicios/<id>/                               cambia algunos      200
    DELETE /api/servicios/<id>/                               solo si no se usó   204

Permisos por rol (PermisosPorRol): recepción solo puede ver los servicios;
crear, cambiar precios o eliminar responde 403. Los errores los traduce
api/errores.py: código o nombre repetido 409, en uso 409, no existe 404.
"""
from rest_framework import status
from rest_framework.parsers import JSONParser
from rest_framework.response import Response
from rest_framework.views import APIView

from veterinaria.api.paginacion import paginar
from veterinaria.api.permissions import PermisosPorRol
from veterinaria.api.serializers_servicios import (
    FiltroServiciosSerializer,
    ServicioEntradaSerializer,
    ServicioSalidaSerializer,
)
from veterinaria.infrastructure import di
from veterinaria.infrastructure.models import ServicioModel


class _BaseServicios(APIView):
    permission_classes = [PermisosPorRol]
    # Solo JSON: así un campo omitido no se confunde con un formulario HTML
    parser_classes = [JSONParser]
    # Solo indica a PermisosPorRol qué permisos revisar (view/add/change/delete_serviciomodel)
    queryset = ServicioModel.objects.none()


class ServiciosView(_BaseServicios):

    def get(self, request):
        filtros = FiltroServiciosSerializer(data=request.query_params)
        filtros.is_valid(raise_exception=True)
        f = filtros.validated_data
        servicios = di.listar_servicios.ejecutar(
            texto=f.get("buscar") or None,
            activo=f.get("activo"),
        )
        return paginar(request, self, servicios, ServicioSalidaSerializer)

    def post(self, request):
        entrada = ServicioEntradaSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        d = entrada.validated_data
        servicio = di.crear_servicio.ejecutar(
            codigo=d["codigo"],
            nombre=d["nombre"],
            precio=d["precio"],
            descripcion=d.get("descripcion"),
            activo=d.get("activo", True),
        )
        return Response(
            ServicioSalidaSerializer(servicio).data,
            status=status.HTTP_201_CREATED,
            headers={"Location": f"/api/servicios/{servicio.id}/"},
        )


class ServicioDetalleView(_BaseServicios):

    def get(self, request, servicio_id):
        servicio = di.obtener_servicio.ejecutar(servicio_id)
        return Response(ServicioSalidaSerializer(servicio).data)

    def put(self, request, servicio_id):
        return self._actualizar(request, servicio_id, parcial=False)

    def patch(self, request, servicio_id):
        return self._actualizar(request, servicio_id, parcial=True)

    def delete(self, request, servicio_id):
        di.eliminar_servicio.ejecutar(servicio_id)
        return Response(status=status.HTTP_204_NO_CONTENT)

    def _actualizar(self, request, servicio_id, parcial):
        actual = di.obtener_servicio.ejecutar(servicio_id)  # 404 si no existe
        entrada = ServicioEntradaSerializer(data=request.data, partial=parcial)
        entrada.is_valid(raise_exception=True)
        d = entrada.validated_data
        # Lo que no llega se conserva: un PUT sin "activo" no reactiva el servicio
        actualizado = di.actualizar_servicio.ejecutar(
            servicio_id,
            codigo=d.get("codigo", actual.codigo),
            nombre=d.get("nombre", actual.nombre),
            precio=d.get("precio", actual.precio),
            descripcion=d.get("descripcion", actual.descripcion),
            activo=d.get("activo", actual.activo),
        )
        return Response(ServicioSalidaSerializer(actualizado).data)