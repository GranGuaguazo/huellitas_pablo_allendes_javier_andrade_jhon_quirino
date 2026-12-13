"""
Vistas de mascotas (Pablo): adaptador primario sobre los casos de uso.

    GET    /api/mascotas/?buscar=&dueno=&especie=&page=&page_size=   listado paginado   200
    POST   /api/mascotas/                                            crea la mascota    201
    GET    /api/mascotas/<id>/                                       una mascota        200
    PUT    /api/mascotas/<id>/                                       reemplaza datos    200
    PATCH  /api/mascotas/<id>/                                       cambia algunos     200
    DELETE /api/mascotas/<id>/                                       solo sin atenciones 204

Permisos por rol (PermisosPorRol): recepción ve, agrega y cambia mascotas,
pero no las elimina (403). Los errores los traduce api/errores.py: dueño
inexistente 404, nombre repetido para el mismo dueño 409, especie, sexo o
fecha inválidos 400, mascota con atenciones (R3) 409, no existe 404.
"""
from rest_framework import status
from rest_framework.parsers import JSONParser
from rest_framework.response import Response
from rest_framework.views import APIView

from veterinaria.api.paginacion import paginar
from veterinaria.api.permissions import PermisosPorRol
from veterinaria.api.serializers_mascotas import (
    FiltroMascotasSerializer,
    MascotaEntradaSerializer,
    MascotaSalidaSerializer,
)
from veterinaria.infrastructure import di
from veterinaria.infrastructure.models import MascotaModel


class _BaseMascotas(APIView):
    permission_classes = [PermisosPorRol]
    # Solo JSON: así un campo omitido no se confunde con un formulario HTML
    parser_classes = [JSONParser]
    # Solo indica a PermisosPorRol qué permisos revisar (view/add/change/delete_mascotamodel)
    queryset = MascotaModel.objects.none()


class MascotasView(_BaseMascotas):

    def get(self, request):
        filtros = FiltroMascotasSerializer(data=request.query_params)
        filtros.is_valid(raise_exception=True)
        f = filtros.validated_data
        mascotas = di.listar_mascotas.ejecutar(
            dueno_id=f.get("dueno"),
            especie=f.get("especie") or None,
            texto=f.get("buscar") or None,
        )
        return paginar(request, self, mascotas, MascotaSalidaSerializer)

    def post(self, request):
        entrada = MascotaEntradaSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        d = entrada.validated_data
        mascota = di.crear_mascota.ejecutar(
            dueno_id=d["dueno_id"],
            nombre=d["nombre"],
            especie=d["especie"],
            sexo=d["sexo"],
            raza=d.get("raza"),
            fecha_nacimiento=d.get("fecha_nacimiento"),
        )
        return Response(
            MascotaSalidaSerializer(mascota).data,
            status=status.HTTP_201_CREATED,
            headers={"Location": f"/api/mascotas/{mascota.id}/"},
        )


class MascotaDetalleView(_BaseMascotas):

    def get(self, request, mascota_id):
        mascota = di.obtener_mascota.ejecutar(mascota_id)
        return Response(MascotaSalidaSerializer(mascota).data)

    def put(self, request, mascota_id):
        return self._actualizar(request, mascota_id, parcial=False)

    def patch(self, request, mascota_id):
        return self._actualizar(request, mascota_id, parcial=True)

    def delete(self, request, mascota_id):
        di.eliminar_mascota.ejecutar(mascota_id)  # 409 si tiene atenciones (R3)
        return Response(status=status.HTTP_204_NO_CONTENT)

    def _actualizar(self, request, mascota_id, parcial):
        actual = di.obtener_mascota.ejecutar(mascota_id)  # 404 si no existe
        entrada = MascotaEntradaSerializer(data=request.data, partial=parcial)
        entrada.is_valid(raise_exception=True)
        d = entrada.validated_data
        # Lo que no llega se conserva (un PUT sin "raza" no borra la raza)
        actualizada = di.actualizar_mascota.ejecutar(
            mascota_id,
            dueno_id=d.get("dueno_id", actual.dueno_id),
            nombre=d.get("nombre", actual.nombre),
            especie=d.get("especie", actual.especie),
            sexo=d.get("sexo", actual.sexo),
            raza=d.get("raza", actual.raza),
            fecha_nacimiento=d.get("fecha_nacimiento", actual.fecha_nacimiento),
        )
        return Response(MascotaSalidaSerializer(actualizada).data)
