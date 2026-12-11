"""
Pruebas de la API de servicios (códigos HTTP, JSON y permisos por rol).

Recorren las vistas, serializers, errores, paginación y permisos reales, pero
los casos de uso de `di` se arman con los repositorios falsos de
test_servicios: no tocan Oracle. Usan solo la base default (SQLite de
prueba) para los usuarios y roles. Se ejecutan con:

    python manage.py test veterinaria.tests.test_api_servicios -v 2
"""
from io import StringIO
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

from veterinaria.api.errores import estado_http
from veterinaria.application.exceptions import (
    CodigoServicioInvalido,
    PrecioServicioInvalido,
)
from veterinaria.application.use_cases.servicios import (
    ActualizarServicio,
    CrearServicio,
    EliminarServicio,
    ListarServicios,
    ObtenerServicio,
)
from veterinaria.infrastructure import di
from veterinaria.tests.test_servicios import DetalleRepoFalso, ServicioRepoFalso

URL = "/api/servicios/"


class BaseApiServicios(TestCase):
    databases = {"default"}

    @classmethod
    def setUpTestData(cls):
        call_command("crear_roles", password="Prueba12345!", stdout=StringIO())

    def setUp(self):
        self.repo = ServicioRepoFalso()
        # Servicio 1 (VAC-01) está usado en una atención: no se puede eliminar
        self.detalle = DetalleRepoFalso(servicios_usados={1})
        casos = {
            "listar_servicios": ListarServicios(self.repo),
            "obtener_servicio": ObtenerServicio(self.repo),
            "crear_servicio": CrearServicio(self.repo),
            "actualizar_servicio": ActualizarServicio(self.repo),
            "eliminar_servicio": EliminarServicio(self.repo, self.detalle),
        }
        parche = mock.patch.multiple(di, **casos)
        parche.start()
        self.addCleanup(parche.stop)
        self.api = self.como("veterinario1")
        self.recepcion = self.como("recepcion1")
        # Dos servicios de partida: VAC-01 (id 1, activo) y ECO-01 (id 2, inactivo)
        self.crear(codigo="VAC-01", nombre="Vacuna antirrábica", precio=12000)
        self.crear(codigo="ECO-01", nombre="Ecografía", precio=35000, activo=False)

    def como(self, username):
        cliente = APIClient()
        cliente.force_authenticate(get_user_model().objects.get(username=username))
        return cliente

    def crear(self, cliente=None, **cambios):
        datos = {"codigo": "DES-01", "nombre": "Desparasitación", "precio": "8500.50"}
        datos.update(cambios)
        return (cliente or self.api).post(URL, datos, format="json")

    def assertError(self, respuesta, estado, campo=None):
        self.assertEqual(respuesta.status_code, estado, respuesta.content)
        cuerpo = respuesta.json()
        self.assertEqual(set(cuerpo), {"mensaje", "campo", "errores"})
        self.assertTrue(cuerpo["mensaje"])
        self.assertEqual(cuerpo["campo"], campo)
        return cuerpo


class TestSesion(BaseApiServicios):
    def test_sin_sesion_401(self):  # Anexo B 1
        self.assertEqual(APIClient().get(URL).status_code, 401)


class TestCrear(BaseApiServicios):
    def test_crea_201_con_location(self):  # Anexo B 4
        r = self.crear()
        self.assertEqual(r.status_code, 201)
        s = r.json()
        self.assertEqual(r["Location"], f"/api/servicios/{s['id']}/")
        self.assertEqual(
            (s["codigo"], s["nombre"], s["precio"], s["activo"]),
            ("DES-01", "Desparasitación", 8500.5, True),
        )

    def test_normaliza_el_codigo(self):
        self.assertEqual(self.crear(codigo="des-01").json()["codigo"], "DES-01")

    def test_datos_invalidos_400_con_campo(self):  # Anexo B 5
        casos = [
            ({"nombre": ""}, "nombre"),
            ({"nombre": "x" * 101}, "nombre"),
            ({"codigo": "abc"}, "codigo"),
            ({"codigo": "VAC-001"}, "codigo"),
            ({"precio": "-5"}, "precio"),
            ({"precio": "abc"}, "precio"),
            ({"precio": "123456789.00"}, "precio"),
        ]
        for cambio, campo in casos:
            with self.subTest(campo=campo, cambio=cambio):
                self.assertError(self.crear(**cambio), 400, campo)

    def test_campo_obligatorio_faltante_400(self):
        r = self.api.post(URL, {"codigo": "DES-01", "precio": "100"}, format="json")
        self.assertError(r, 400, "nombre")

    def test_codigo_repetido_409(self):  # Anexo B 6
        self.assertError(self.crear(codigo="VAC-01", nombre="Otro"), 409, "codigo")

    def test_nombre_repetido_409(self):  # Anexo B 6
        self.assertError(self.crear(codigo="ZZZ-99", nombre="Ecografía"), 409, "nombre")

    def test_un_formulario_no_se_acepta(self):
        r = self.api.post(URL, {"codigo": "DES-01", "nombre": "x", "precio": "1"})
        self.assertEqual(r.status_code, 415)


class TestListar(BaseApiServicios):
    def test_lista_paginada(self):  # Anexo B 8
        r = self.api.get(URL)
        self.assertEqual(r.status_code, 200)
        cuerpo = r.json()
        self.assertEqual(set(cuerpo), {"count", "next", "previous", "results"})
        self.assertEqual(cuerpo["count"], 2)

    def test_sin_filtro_activo_lista_todos(self):
        self.assertEqual(self.api.get(URL).json()["count"], 2)

    def test_filtra_por_activo(self):
        activos = self.api.get(URL, {"activo": "true"}).json()["results"]
        self.assertEqual([s["codigo"] for s in activos], ["VAC-01"])
        inactivos = self.api.get(URL, {"activo": "false"}).json()["results"]
        self.assertEqual([s["codigo"] for s in inactivos], ["ECO-01"])

    def test_activo_invalido_400(self):
        self.assertError(self.api.get(URL, {"activo": "quizas"}), 400, "activo")

    def test_busca_por_texto(self):
        r = self.api.get(URL, {"buscar": "eco"}).json()
        self.assertEqual([s["codigo"] for s in r["results"]], ["ECO-01"])

    def test_pagina_2_con_tamano_1(self):
        r = self.api.get(URL, {"page": 2, "page_size": 1}).json()
        self.assertEqual((r["count"], len(r["results"])), (2, 1))
        self.assertIsNotNone(r["previous"])

    def test_pagina_inexistente_404(self):
        self.assertEqual(self.api.get(URL, {"page": 9}).status_code, 404)


class TestObtenerYActualizar(BaseApiServicios):
    def test_obtiene_uno(self):
        r = self.api.get(f"{URL}1/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["codigo"], "VAC-01")

    def test_inexistente_404(self):  # Anexo B 7
        self.assertError(self.api.get(f"{URL}999/"), 404)

    def test_put_reemplaza_y_conserva_activo(self):  # Anexo B 9
        r = self.api.put(
            f"{URL}2/",
            {"codigo": "ECO-01", "nombre": "Ecografía abdominal", "precio": "40000"},
            format="json",
        )
        self.assertEqual(r.status_code, 200)
        s = r.json()
        self.assertEqual((s["nombre"], s["precio"]), ("Ecografía abdominal", 40000))
        self.assertFalse(s["activo"])  # no llegó "activo": sigue suspendido

    def test_patch_cambia_solo_el_precio(self):
        r = self.api.patch(f"{URL}1/", {"precio": "13000"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual((r.json()["codigo"], r.json()["precio"]), ("VAC-01", 13000))

    def test_patch_desactiva(self):
        r = self.api.patch(f"{URL}1/", {"activo": False}, format="json")
        self.assertFalse(r.json()["activo"])

    def test_put_con_codigo_de_otro_409(self):
        r = self.api.put(
            f"{URL}2/",
            {"codigo": "VAC-01", "nombre": "Ecografía", "precio": "1"},
            format="json",
        )
        self.assertError(r, 409, "codigo")

    def test_put_con_datos_invalidos_400(self):
        r = self.api.put(
            f"{URL}1/", {"codigo": "VAC-01", "nombre": "x", "precio": "-1"}, format="json"
        )
        self.assertError(r, 400, "precio")

    def test_put_incompleto_400(self):
        self.assertError(self.api.put(f"{URL}1/", {"precio": "1"}, format="json"), 400, "codigo")

    def test_put_inexistente_404(self):
        r = self.api.put(
            f"{URL}999/", {"codigo": "ZZZ-99", "nombre": "x", "precio": "1"}, format="json"
        )
        self.assertError(r, 404)


class TestEliminar(BaseApiServicios):
    def test_servicio_usado_409(self):  # Anexo B 10
        r = self.api.delete(f"{URL}1/")
        self.assertError(r, 409)
        self.assertEqual(self.api.get(f"{URL}1/").status_code, 200)  # sigue existiendo

    def test_servicio_libre_204(self):  # Anexo B 15
        self.assertEqual(self.api.delete(f"{URL}2/").status_code, 204)
        self.assertEqual(self.api.get(f"{URL}2/").status_code, 404)

    def test_inexistente_404(self):
        self.assertError(self.api.delete(f"{URL}999/"), 404)


class TestPermisosPorRol(BaseApiServicios):
    """Anexo B 14: recepcion solo ve los servicios; no cambia precios."""

    def test_recepcion_puede_ver(self):
        self.assertEqual(self.recepcion.get(URL).status_code, 200)
        self.assertEqual(self.recepcion.get(f"{URL}1/").status_code, 200)

    def test_recepcion_no_crea_403(self):
        self.assertError(self.crear(cliente=self.recepcion), 403)

    def test_recepcion_no_cambia_precio_403(self):
        r = self.recepcion.patch(f"{URL}1/", {"precio": "1"}, format="json")
        self.assertError(r, 403)
        r = self.recepcion.put(
            f"{URL}1/", {"codigo": "VAC-01", "nombre": "x", "precio": "1"}, format="json"
        )
        self.assertError(r, 403)

    def test_recepcion_no_elimina_403(self):
        self.assertError(self.recepcion.delete(f"{URL}2/"), 403)
        self.assertEqual(self.api.get(f"{URL}2/").status_code, 200)  # sigue existiendo


class TestCodigosHttpDeLasExcepciones(TestCase):
    """Si un formato invalido llegara al caso de uso, responde 400 y no 409."""

    def test_formato_invalido_es_400(self):
        self.assertEqual(estado_http(CodigoServicioInvalido("abc")), 400)
        self.assertEqual(estado_http(PrecioServicioInvalido(-1)), 400)
