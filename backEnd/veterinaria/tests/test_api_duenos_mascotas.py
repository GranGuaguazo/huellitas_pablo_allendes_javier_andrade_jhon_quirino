"""
Pruebas de la API de dueños y mascotas (códigos HTTP, JSON y permisos por rol).

Recorren las vistas, serializers, errores, paginación y permisos reales, pero
los casos de uso de `di` se arman con los repositorios falsos de
test_duenos_mascotas: no tocan Oracle. Usan solo la base default (SQLite de
prueba) para los usuarios y roles. Se ejecutan con:

    python manage.py test veterinaria.tests.test_api_duenos_mascotas -v 2
"""
from datetime import date, timedelta
from io import StringIO
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

from veterinaria.api.errores import estado_http
from veterinaria.application.exceptions import (
    DatoDuenoInvalido,
    DatoMascotaInvalido,
    EmailInvalido,
    EspecieInvalida,
    FechaNacimientoFutura,
    RutInvalido,
    SexoInvalido,
)
from veterinaria.application.use_cases.duenos import (
    ActualizarDueno,
    CrearDueno,
    EliminarDueno,
    ListarDuenos,
    ObtenerDueno,
)
from veterinaria.application.use_cases.mascotas import (
    ActualizarMascota,
    CrearMascota,
    EliminarMascota,
    ListarMascotas,
    ObtenerMascota,
)
from veterinaria.infrastructure import di
from veterinaria.tests.test_duenos_mascotas import (
    AtencionRepoFalso,
    DuenoRepoFalso,
    MascotaRepoFalso,
)

URL_D = "/api/duenos/"
URL_M = "/api/mascotas/"


class BaseApi(TestCase):
    databases = {"default"}

    @classmethod
    def setUpTestData(cls):
        call_command("crear_roles", password="Prueba12345!", stdout=StringIO())

    def setUp(self):
        self.duenos = DuenoRepoFalso()
        self.mascotas = MascotaRepoFalso()
        # La mascota 1 (Rocky) tiene atenciones: no se puede eliminar
        self.atenciones = AtencionRepoFalso(mascotas_con_atencion={1})
        casos = {
            "listar_duenos": ListarDuenos(self.duenos),
            "obtener_dueno": ObtenerDueno(self.duenos),
            "crear_dueno": CrearDueno(self.duenos),
            "actualizar_dueno": ActualizarDueno(self.duenos),
            "eliminar_dueno": EliminarDueno(self.duenos, self.mascotas),
            "listar_mascotas": ListarMascotas(self.mascotas),
            "obtener_mascota": ObtenerMascota(self.mascotas),
            "crear_mascota": CrearMascota(self.mascotas, self.duenos),
            "actualizar_mascota": ActualizarMascota(self.mascotas, self.duenos),
            "eliminar_mascota": EliminarMascota(self.mascotas, self.atenciones),
        }
        parche = mock.patch.multiple(di, **casos)
        parche.start()
        self.addCleanup(parche.stop)
        self.api = self.como("veterinario1")
        self.recepcion = self.como("recepcion1")
        # Datos de partida: dueño 1 (Carolina, Renca) con la mascota 1 (Rocky);
        # dueño 2 (Felipe, Quinta Normal) sin mascotas; mascota 2 (Mishi) de Felipe
        self.crear_dueno(
            rut="12.345.678-5", nombre="Carolina Muñoz", email="carolina@gmail.com", comuna="Renca"
        )
        self.crear_dueno(
            rut="15.678.234-3", nombre="Felipe Rojas", email="felipe@outlook.com",
            comuna="Quinta Normal",
        )
        self.crear_mascota(dueno_id=1, nombre="Rocky", especie="perro", sexo="M", raza="Labrador")
        self.crear_mascota(dueno_id=2, nombre="Mishi", especie="gato", sexo="H")
        # Felipe (dueño 2) queda con una mascota: se elimina la 2 en los tests que
        # necesitan un dueño libre usando el dueño que se crea en cada prueba.

    def como(self, username):
        cliente = APIClient()
        cliente.force_authenticate(get_user_model().objects.get(username=username))
        return cliente

    def crear_dueno(self, cliente=None, **cambios):
        datos = {
            "rut": "18.234.567-9",
            "nombre": "Javiera Pérez",
            "telefono": "+56 9 6345 6789",
            "email": "javiera@gmail.com",
            "comuna": "Cerro Navia",
        }
        datos.update(cambios)
        return (cliente or self.api).post(URL_D, datos, format="json")

    def crear_mascota(self, cliente=None, **cambios):
        datos = {"dueno_id": 1, "nombre": "Pelusa", "especie": "conejo", "sexo": "H"}
        datos.update(cambios)
        return (cliente or self.api).post(URL_M, datos, format="json")

    def assertError(self, respuesta, estado, campo=None):
        self.assertEqual(respuesta.status_code, estado, respuesta.content)
        cuerpo = respuesta.json()
        self.assertEqual(set(cuerpo), {"mensaje", "campo", "errores"})
        self.assertTrue(cuerpo["mensaje"])
        self.assertEqual(cuerpo["campo"], campo)
        return cuerpo


# =====================================================================
# Dueños
# =====================================================================


class TestSesion(BaseApi):
    def test_sin_sesion_401(self):
        self.assertEqual(APIClient().get(URL_D).status_code, 401)
        self.assertEqual(APIClient().get(URL_M).status_code, 401)


class TestCrearDueno(BaseApi):
    def test_crea_201_con_location_y_normaliza(self):
        r = self.crear_dueno(rut="182345679", email=" JAVIERA@Gmail.com ")
        self.assertEqual(r.status_code, 201)
        d = r.json()
        self.assertEqual(r["Location"], f"/api/duenos/{d['id']}/")
        self.assertEqual(
            (d["rut"], d["nombre"], d["email"], d["comuna"]),
            ("18.234.567-9", "Javiera Pérez", "javiera@gmail.com", "Cerro Navia"),
        )
        self.assertIn("fecha_registro", d)

    def test_formato_invalido_400_con_campo(self):
        casos = [
            ({"rut": "12.345.678-9"}, "rut"),  # dígito verificador incorrecto
            ({"rut": "abc"}, "rut"),
            ({"email": "sin-arroba"}, "email"),
            ({"email": "a@b"}, "email"),
            ({"nombre": ""}, "nombre"),
            ({"nombre": "x" * 101}, "nombre"),
            ({"telefono": ""}, "telefono"),
            ({"comuna": "x" * 61}, "comuna"),
        ]
        for cambio, campo in casos:
            with self.subTest(campo=campo, cambio=cambio):
                self.assertError(self.crear_dueno(**cambio), 400, campo)

    def test_campo_obligatorio_faltante_400(self):
        r = self.api.post(URL_D, {"rut": "18.234.567-9", "nombre": "X"}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json()["campo"], "telefono")

    def test_rut_repetido_409(self):
        self.assertError(self.crear_dueno(rut="123456785", email="otro@gmail.com"), 409, "rut")

    def test_email_repetido_409(self):
        self.assertError(self.crear_dueno(email="CAROLINA@gmail.com"), 409, "email")

    def test_un_formulario_no_se_acepta(self):
        r = self.api.post(URL_D, {"rut": "18.234.567-9", "nombre": "x"})
        self.assertEqual(r.status_code, 415)


class TestListarDuenos(BaseApi):
    def test_lista_paginada(self):
        r = self.api.get(URL_D)
        self.assertEqual(r.status_code, 200)
        cuerpo = r.json()
        self.assertEqual(set(cuerpo), {"count", "next", "previous", "results"})
        self.assertEqual(cuerpo["count"], 2)
        self.assertEqual([d["nombre"] for d in cuerpo["results"]], ["Carolina Muñoz", "Felipe Rojas"])

    def test_busca_por_texto(self):
        r = self.api.get(URL_D, {"buscar": "felipe"}).json()
        self.assertEqual([d["rut"] for d in r["results"]], ["15.678.234-3"])
        r = self.api.get(URL_D, {"buscar": "12.345"}).json()  # por RUT
        self.assertEqual(r["count"], 1)

    def test_filtra_por_comuna(self):
        r = self.api.get(URL_D, {"comuna": "renca"}).json()
        self.assertEqual([d["nombre"] for d in r["results"]], ["Carolina Muñoz"])

    def test_pagina_2_con_tamano_1(self):
        r = self.api.get(URL_D, {"page": 2, "page_size": 1}).json()
        self.assertEqual((r["count"], len(r["results"])), (2, 1))
        self.assertIsNotNone(r["previous"])

    def test_pagina_inexistente_404(self):
        self.assertEqual(self.api.get(URL_D, {"page": 9}).status_code, 404)


class TestObtenerYActualizarDueno(BaseApi):
    def test_obtiene_uno(self):
        r = self.api.get(f"{URL_D}1/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["rut"], "12.345.678-5")

    def test_inexistente_404(self):
        self.assertError(self.api.get(f"{URL_D}999/"), 404)

    def test_put_reemplaza(self):
        r = self.api.put(
            f"{URL_D}1/",
            {
                "rut": "12.345.678-5", "nombre": "Carolina Muñoz Soto",
                "telefono": "+56 9 0000 0000", "email": "carolina@gmail.com",
                "comuna": "Independencia",
            },
            format="json",
        )
        self.assertEqual(r.status_code, 200)
        d = r.json()
        self.assertEqual((d["nombre"], d["comuna"]), ("Carolina Muñoz Soto", "Independencia"))

    def test_patch_cambia_solo_la_comuna(self):
        r = self.api.patch(f"{URL_D}1/", {"comuna": "Quilicura"}, format="json")
        self.assertEqual(r.status_code, 200)
        d = r.json()
        self.assertEqual((d["comuna"], d["nombre"], d["rut"]), ("Quilicura", "Carolina Muñoz", "12.345.678-5"))

    def test_put_con_rut_de_otro_409(self):
        r = self.api.patch(f"{URL_D}2/", {"rut": "12.345.678-5"}, format="json")
        self.assertError(r, 409, "rut")

    def test_put_con_email_de_otro_409(self):
        r = self.api.patch(f"{URL_D}2/", {"email": "carolina@gmail.com"}, format="json")
        self.assertError(r, 409, "email")

    def test_put_con_formato_invalido_400(self):
        self.assertError(self.api.patch(f"{URL_D}1/", {"rut": "1-9"}, format="json"), 400, "rut")

    def test_put_incompleto_400(self):
        self.assertError(self.api.put(f"{URL_D}1/", {"comuna": "Renca"}, format="json"), 400, "rut")

    def test_put_inexistente_404(self):
        r = self.api.put(
            f"{URL_D}999/",
            {"rut": "12.345.678-5", "nombre": "x", "telefono": "1", "email": "x@x.cl", "comuna": "x"},
            format="json",
        )
        self.assertError(r, 404)


class TestEliminarDueno(BaseApi):
    def test_dueno_con_mascotas_409(self):  # R3
        r = self.api.delete(f"{URL_D}1/")
        self.assertError(r, 409)
        self.assertEqual(self.api.get(f"{URL_D}1/").status_code, 200)  # sigue existiendo

    def test_dueno_libre_204(self):
        nuevo = self.crear_dueno().json()["id"]
        self.assertEqual(self.api.delete(f"{URL_D}{nuevo}/").status_code, 204)
        self.assertEqual(self.api.get(f"{URL_D}{nuevo}/").status_code, 404)

    def test_inexistente_404(self):
        self.assertError(self.api.delete(f"{URL_D}999/"), 404)


class TestPermisosDuenos(BaseApi):
    """Recepción agenda y cobra: ve, agrega y cambia dueños, pero no elimina."""

    def test_recepcion_ve_crea_y_cambia(self):
        self.assertEqual(self.recepcion.get(URL_D).status_code, 200)
        self.assertEqual(self.crear_dueno(cliente=self.recepcion).status_code, 201)
        r = self.recepcion.patch(f"{URL_D}1/", {"comuna": "Quilicura"}, format="json")
        self.assertEqual(r.status_code, 200)

    def test_recepcion_no_elimina_403(self):
        nuevo = self.crear_dueno().json()["id"]
        self.assertError(self.recepcion.delete(f"{URL_D}{nuevo}/"), 403)
        self.assertEqual(self.api.get(f"{URL_D}{nuevo}/").status_code, 200)  # sigue existiendo


# =====================================================================
# Mascotas
# =====================================================================


class TestCrearMascota(BaseApi):
    def test_crea_201_con_location(self):
        r = self.crear_mascota(
            nombre=" Pelusa ", especie="CONEJO", sexo="h", raza="Enano", fecha_nacimiento="2023-03-15"
        )
        self.assertEqual(r.status_code, 201)
        m = r.json()
        self.assertEqual(r["Location"], f"/api/mascotas/{m['id']}/")
        self.assertEqual(
            (m["dueno_id"], m["nombre"], m["especie"], m["sexo"], m["raza"], m["fecha_nacimiento"]),
            (1, "Pelusa", "conejo", "H", "Enano", "2023-03-15"),
        )

    def test_raza_y_fecha_son_opcionales(self):
        m = self.crear_mascota().json()
        self.assertIsNone(m["raza"])
        self.assertIsNone(m["fecha_nacimiento"])

    def test_formato_invalido_400_con_campo(self):
        manana = (date.today() + timedelta(days=1)).isoformat()
        casos = [
            ({"especie": "pez"}, "especie"),
            ({"sexo": "X"}, "sexo"),
            ({"nombre": ""}, "nombre"),
            ({"nombre": "x" * 61}, "nombre"),
            ({"fecha_nacimiento": manana}, "fecha_nacimiento"),  # futura (caso de uso)
            ({"fecha_nacimiento": "15/03/2023"}, "fecha_nacimiento"),  # formato (serializer)
            ({"dueno_id": "abc"}, "dueno_id"),
        ]
        for cambio, campo in casos:
            with self.subTest(campo=campo, cambio=cambio):
                self.assertError(self.crear_mascota(**cambio), 400, campo)

    def test_campo_obligatorio_faltante_400(self):
        r = self.api.post(URL_M, {"dueno_id": 1, "nombre": "X", "sexo": "M"}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json()["campo"], "especie")

    def test_dueno_inexistente_404(self):
        self.assertError(self.crear_mascota(dueno_id=999), 404)

    def test_nombre_repetido_para_el_mismo_dueno_409(self):
        self.assertError(self.crear_mascota(dueno_id=1, nombre="rocky"), 409, "nombre")

    def test_mismo_nombre_en_otro_dueno_201(self):
        self.assertEqual(self.crear_mascota(dueno_id=2, nombre="Rocky").status_code, 201)


class TestListarMascotas(BaseApi):
    def test_lista_paginada(self):
        cuerpo = self.api.get(URL_M).json()
        self.assertEqual(set(cuerpo), {"count", "next", "previous", "results"})
        self.assertEqual([m["nombre"] for m in cuerpo["results"]], ["Mishi", "Rocky"])

    def test_filtra_por_dueno(self):
        r = self.api.get(URL_M, {"dueno": 1}).json()
        self.assertEqual([m["nombre"] for m in r["results"]], ["Rocky"])

    def test_filtra_por_especie(self):
        r = self.api.get(URL_M, {"especie": "gato"}).json()
        self.assertEqual([m["nombre"] for m in r["results"]], ["Mishi"])

    def test_busca_por_nombre_o_raza(self):
        self.assertEqual(self.api.get(URL_M, {"buscar": "labra"}).json()["count"], 1)
        self.assertEqual(self.api.get(URL_M, {"buscar": "mishi"}).json()["count"], 1)

    def test_filtros_invalidos_400(self):
        self.assertError(self.api.get(URL_M, {"especie": "pez"}), 400, "especie")
        self.assertError(self.api.get(URL_M, {"dueno": "abc"}), 400, "dueno")

    def test_pagina_2_con_tamano_1(self):
        r = self.api.get(URL_M, {"page": 2, "page_size": 1}).json()
        self.assertEqual((r["count"], len(r["results"])), (2, 1))

    def test_pagina_inexistente_404(self):
        self.assertEqual(self.api.get(URL_M, {"page": 9}).status_code, 404)


class TestObtenerYActualizarMascota(BaseApi):
    def test_obtiene_uno(self):
        r = self.api.get(f"{URL_M}1/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["nombre"], "Rocky")

    def test_inexistente_404(self):
        self.assertError(self.api.get(f"{URL_M}999/"), 404)

    def test_put_reemplaza_y_conserva_lo_que_no_llega(self):
        r = self.api.put(
            f"{URL_M}1/",
            {"dueno_id": 1, "nombre": "Rocky Jr", "especie": "perro", "sexo": "M"},
            format="json",
        )
        self.assertEqual(r.status_code, 200)
        m = r.json()
        self.assertEqual((m["nombre"], m["raza"]), ("Rocky Jr", "Labrador"))  # la raza se conserva

    def test_put_con_null_borra_la_raza(self):
        r = self.api.patch(f"{URL_M}1/", {"raza": None}, format="json")
        self.assertIsNone(r.json()["raza"])

    def test_patch_traspasa_a_otro_dueno(self):
        r = self.api.patch(f"{URL_M}1/", {"dueno_id": 2}, format="json")
        self.assertEqual(r.json()["dueno_id"], 2)

    def test_nombre_de_otra_mascota_del_dueno_409(self):
        self.crear_mascota(dueno_id=1, nombre="Pelusa")  # id 3, también de Carolina
        self.assertError(self.api.patch(f"{URL_M}3/", {"nombre": "Rocky"}, format="json"), 409, "nombre")

    def test_dueno_inexistente_404(self):
        self.assertError(self.api.patch(f"{URL_M}1/", {"dueno_id": 999}, format="json"), 404)

    def test_formato_invalido_400(self):
        self.assertError(self.api.patch(f"{URL_M}1/", {"sexo": "X"}, format="json"), 400, "sexo")

    def test_put_incompleto_400(self):
        self.assertError(self.api.put(f"{URL_M}1/", {"nombre": "X"}, format="json"), 400, "dueno_id")

    def test_put_inexistente_404(self):
        r = self.api.put(
            f"{URL_M}999/",
            {"dueno_id": 1, "nombre": "X", "especie": "perro", "sexo": "M"},
            format="json",
        )
        self.assertError(r, 404)


class TestEliminarMascota(BaseApi):
    def test_mascota_con_atenciones_409(self):  # R3
        r = self.api.delete(f"{URL_M}1/")
        self.assertError(r, 409)
        self.assertEqual(self.api.get(f"{URL_M}1/").status_code, 200)  # sigue existiendo

    def test_mascota_libre_204(self):
        self.assertEqual(self.api.delete(f"{URL_M}2/").status_code, 204)
        self.assertEqual(self.api.get(f"{URL_M}2/").status_code, 404)

    def test_inexistente_404(self):
        self.assertError(self.api.delete(f"{URL_M}999/"), 404)


class TestPermisosMascotas(BaseApi):
    def test_recepcion_ve_crea_y_cambia(self):
        self.assertEqual(self.recepcion.get(URL_M).status_code, 200)
        self.assertEqual(self.crear_mascota(cliente=self.recepcion).status_code, 201)
        r = self.recepcion.patch(f"{URL_M}1/", {"raza": "Golden"}, format="json")
        self.assertEqual(r.status_code, 200)

    def test_recepcion_no_elimina_403(self):
        self.assertError(self.recepcion.delete(f"{URL_M}2/"), 403)
        self.assertEqual(self.api.get(f"{URL_M}2/").status_code, 200)  # sigue existiendo


class TestCodigosHttpDeLasExcepciones(TestCase):
    """Los errores de formato responden 400 y no 409."""

    def test_formato_invalido_es_400(self):
        from datetime import date as fecha

        self.assertEqual(estado_http(RutInvalido("1-9")), 400)
        self.assertEqual(estado_http(EmailInvalido("x")), 400)
        self.assertEqual(estado_http(EspecieInvalida("pez", ("perro",))), 400)
        self.assertEqual(estado_http(SexoInvalido("X")), 400)
        self.assertEqual(estado_http(FechaNacimientoFutura(fecha(2099, 1, 1))), 400)
        self.assertEqual(estado_http(DatoDuenoInvalido("x")), 400)
        self.assertEqual(estado_http(DatoMascotaInvalido("x")), 400)
