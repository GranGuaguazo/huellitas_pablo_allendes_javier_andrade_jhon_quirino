"""
Pruebas de PermisosPorRol con los grupos que crea `crear_roles`.

Usan solo la base default (SQLite de prueba), no Oracle: la clase de permiso
mira el modelo del queryset, no consulta sus filas. Se ejecutan con:

    python manage.py test veterinaria.tests.test_permisos -v 2
"""
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory, force_authenticate
from rest_framework.views import APIView

from veterinaria.api.permissions import PermisosPorRol
from veterinaria.infrastructure.models import ServicioModel

URL = "/api/servicios/1/"


class VistaServicioPrueba(APIView):
    """Vista mínima: solo importa si la clase de permiso deja pasar."""

    permission_classes = [PermisosPorRol]
    queryset = ServicioModel.objects.none()

    def get(self, request):
        return Response({"ok": True})

    def put(self, request):
        return Response({"ok": True})

    def delete(self, request):
        return Response(status=204)


class PermisosPorRolTests(TestCase):
    databases = {"default"}

    @classmethod
    def setUpTestData(cls):
        call_command("crear_roles", password="Prueba12345!", stdout=StringIO())

    def pedir(self, username, metodo):
        usuario = get_user_model().objects.get(username=username)
        request = getattr(APIRequestFactory(), metodo)(URL, {"precio": 1}, format="json")
        force_authenticate(request, user=usuario)
        return VistaServicioPrueba.as_view()(request).status_code

    def test_recepcion_no_cambia_precio_de_servicio(self):
        self.assertEqual(self.pedir("recepcion1", "put"), 403)

    def test_recepcion_no_borra_servicio(self):
        self.assertEqual(self.pedir("recepcion1", "delete"), 403)

    def test_recepcion_ve_servicios(self):
        self.assertEqual(self.pedir("recepcion1", "get"), 200)

    def test_veterinario_cambia_precio_de_servicio(self):
        self.assertEqual(self.pedir("veterinario1", "put"), 200)

    def test_usuario_sin_rol_no_ve_servicios(self):
        get_user_model().objects.create_user("sinrol", password="Prueba12345!")
        self.assertEqual(self.pedir("sinrol", "get"), 403)
