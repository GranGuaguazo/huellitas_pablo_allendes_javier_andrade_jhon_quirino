"""
Vistas de dueños (Pablo): adaptador primario sobre los casos de uso.

    GET    /api/duenos/?buscar=&comuna=&page=&page_size=   listado paginado   200
    POST   /api/duenos/                                    crea el dueño      201
    GET    /api/duenos/<id>/                               un dueño           200
    PUT    /api/duenos/<id>/                               reemplaza datos    200
    PATCH  /api/duenos/<id>/                               cambia algunos     200
    DELETE /api/duenos/<id>/                               solo sin mascotas  204

Permisos por rol (PermisosPorRol): recepción ve, agrega y cambia dueños, pero
no los elimina (403). Los errores los traduce api/errores.py: RUT o email
repetido 409, RUT o email con formato inválido 400, dueño con mascotas (R3)
409, no existe 404.
"""
from rest_framework import status
from rest_framework.parsers import JSONParser
from rest_framework.response import Response
from rest_framework.views import APIView

from veterinaria.api.paginacion import paginar
from veterinaria.api.permissions import PermisosPorRol
from veterinaria.api.serializers_duenos import (
    DuenoEntradaSerializer,
    DuenoSalidaSerializer,
    FiltroDuenosSerializer,
)
from veterinaria.infrastructure import di
from veterinaria.infrastructure.models import DuenoModel


class _BaseDuenos(APIView):
    permission_classes = [PermisosPorRol]
    # Solo JSON: así un campo omitido no se confunde con un formulario HTML
    parser_classes = [JSONParser]
    # Solo indica a PermisosPorRol qué permisos revisar (view/add/change/delete_duenomodel)
    queryset = DuenoModel.objects.none()


class DuenosView(_BaseDuenos):

    def get(self, request):
        filtros = FiltroDuenosSerializer(data=request.query_params)
        filtros.is_valid(raise_exception=True)
        f = filtros.validated_data
        duenos = di.listar_duenos.ejecutar(
            texto=f.get("buscar") or None,
            comuna=f.get("comuna") or None,
        )
        return paginar(request, self, duenos, DuenoSalidaSerializer)

    def post(self, request):
        entrada = DuenoEntradaSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        d = entrada.validated_data
        dueno = di.crear_dueno.ejecutar(
            rut=d["rut"],
            nombre=d["nombre"],
            telefono=d["telefono"],
            email=d["email"],
            comuna=d["comuna"],
        )
        return Response(
            DuenoSalidaSerializer(dueno).data,
            status=status.HTTP_201_CREATED,
            headers={"Location": f"/api/duenos/{dueno.id}/"},
        )


class DuenoDetalleView(_BaseDuenos):

    def get(self, request, dueno_id):
        dueno = di.obtener_dueno.ejecutar(dueno_id)
        return Response(DuenoSalidaSerializer(dueno).data)

    def put(self, request, dueno_id):
        return self._actualizar(request, dueno_id, parcial=False)

    def patch(self, request, dueno_id):
        return self._actualizar(request, dueno_id, parcial=True)

    def delete(self, request, dueno_id):
        di.eliminar_dueno.ejecutar(dueno_id)  # 409 si tiene mascotas (R3)
        return Response(status=status.HTTP_204_NO_CONTENT)

    def _actualizar(self, request, dueno_id, parcial):
        actual = di.obtener_dueno.ejecutar(dueno_id)  # 404 si no existe
        entrada = DuenoEntradaSerializer(data=request.data, partial=parcial)
        entrada.is_valid(raise_exception=True)
        d = entrada.validated_data
        # En PATCH, lo que no llega se conserva
        actualizado = di.actualizar_dueno.ejecutar(
            dueno_id,
            rut=d.get("rut", actual.rut),
            nombre=d.get("nombre", actual.nombre),
            telefono=d.get("telefono", actual.telefono),
            email=d.get("email", actual.email),
            comuna=d.get("comuna", actual.comuna),
        )
        return Response(DuenoSalidaSerializer(actualizado).data)
