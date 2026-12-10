"""
Pruebas de la API de atenciones y del reporte (códigos HTTP, JSON y permisos).

Recorren las vistas, serializers, errores, paginación y permisos reales, pero
los casos de uso de `di` se arman con los repositorios falsos de
test_atenciones: no tocan Oracle. Usan solo la base default (SQLite de
prueba) para los usuarios y roles. Se ejecutan con:

    python manage.py test veterinaria.tests.test_api_atenciones -v 2
"""
from datetime import timedelta
from io import StringIO
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from veterinaria.application.use_cases.atenciones import (
    CambiarEstadoAtencion,
    CrearAtencion,
    EliminarAtencion,
    ListarAtenciones,
    ObtenerAtencion,
)
from veterinaria.application.use_cases.reportes import ReporteIngresosPorServicio
from veterinaria.infrastructure import di
from veterinaria.tests.test_atenciones import (
    BANO,
    CONSULTA,
    MICHI,
    ROCKY,
    VACUNA,
    AtencionRepoFalso,
    MascotaRepoFalso,
    ServicioRepoFalso,
)

URL = "/api/atenciones/"
REPORTE = "/api/reportes/ingresos-por-servicio/"


def dia(n, hora=10):
    """Fecha ISO en hora de Chile, n días desde hoy."""
    fecha = timezone.localtime() + timedelta(days=n)
    return fecha.replace(hour=hora, minute=0, second=0, microsecond=0).strftime("%Y-%m-%dT%H:%M")


DOS_LINEAS = [{"servicio_id": 1, "cantidad": 1}, {"servicio_id": 2, "cantidad": 2}]


class BaseApi(TestCase):
    databases = {"default"}

    @classmethod
    def setUpTestData(cls):
        call_command("crear_roles", password="Prueba12345!", stdout=StringIO())

    def setUp(self):
        repo = AtencionRepoFalso()
        crear = CrearAtencion(
            repo, MascotaRepoFalso([ROCKY, MICHI]), ServicioRepoFalso([CONSULTA, VACUNA, BANO])
        )
        casos = {
            "listar_atenciones": ListarAtenciones(repo),
            "obtener_atencion": ObtenerAtencion(repo),
            "crear_atencion": crear,
            "cambiar_estado_atencion": CambiarEstadoAtencion(repo),
            "eliminar_atencion": EliminarAtencion(repo),
            "reporte_ingresos_por_servicio": ReporteIngresosPorServicio(repo),
        }
        parche = mock.patch.multiple(di, **casos)
        parche.start()
        self.addCleanup(parche.stop)
        self.api = self.como("veterinario1")

    def como(self, username):
        cliente = APIClient()
        cliente.force_authenticate(get_user_model().objects.get(username=username))
        return cliente

    def crear(self, cliente=None, mascota_id=1, fecha=None, detalles=None, motivo="Control anual"):
        return (cliente or self.api).post(
            URL,
            {
                "mascota_id": mascota_id,
                "fecha": fecha or dia(1),
                "motivo": motivo,
                "detalles": DOS_LINEAS if detalles is None else detalles,
            },
            format="json",
        )

    def assertError(self, respuesta, estado, campo=None):
        self.assertEqual(respuesta.status_code, estado, respuesta.content)
        cuerpo = respuesta.json()
        self.assertEqual(set(cuerpo), {"mensaje", "campo", "errores"})
        self.assertTrue(cuerpo["mensaje"])
        self.assertEqual(cuerpo["campo"], campo)
        return cuerpo


class TestCrear(BaseApi):
    def test_crea_con_dos_lineas_y_detalle_anidado(self):  # Anexo B 11
        r = self.crear()
        self.assertEqual(r.status_code, 201)
        a = r.json()
        self.assertEqual(r["Location"], f"/api/atenciones/{a['id']}/")
        self.assertEqual((a["estado"], a["total"]), ("agendada", 39000))  # 15000 + 2 × 12000
        self.assertEqual(
            [(d["servicio_nombre"], d["cantidad"], d["subtotal"]) for d in a["detalles"]],
            [("Consulta general", 1, 15000), ("Vacuna antirrábica", 2, 24000)],
        )
        self.assertEqual(a["transiciones_permitidas"], ["realizada", "cancelada"])

    def test_el_precio_del_cliente_se_ignora(self):  # R2
        r = self.crear(detalles=[{"servicio_id": 1, "cantidad": 1, "precio_unitario": 1}])
        self.assertEqual(r.json()["detalles"][0]["precio_unitario"], 15000)

    def test_datos_invalidos_400_con_campo(self):  # Anexo B 5
        casos = [
            ({"motivo": ""}, "motivo"),
            ({"motivo": "x" * 201}, "motivo"),
            ({"fecha": "ayer"}, "fecha"),
            ({"detalles": []}, "detalles"),
            ({"detalles": [{"servicio_id": 1, "cantidad": 0}]}, "detalles[0].cantidad"),
            ({"mascota_id": "abc"}, "mascota_id"),
        ]
        for cambio, campo in casos:
            with self.subTest(campo=campo):
                datos = {"mascota_id": 1, "fecha": dia(1), "motivo": "Control", "detalles": DOS_LINEAS}
                datos.update(cambio)
                self.assertError(self.api.post(URL, datos, format="json"), 400, campo)

    def test_r1_misma_mascota_mismo_dia_409(self):  # Anexo B 12
        self.crear(fecha=dia(1, 9))
        self.assertError(self.crear(fecha=dia(1, 17)), 409, "fecha")

    def test_r2_servicio_inactivo_409(self):  # Anexo B 12
        self.assertError(self.crear(detalles=[{"servicio_id": 3, "cantidad": 1}]), 409, "detalles")

    def test_servicio_repetido_409(self):
        lineas = [{"servicio_id": 1, "cantidad": 1}, {"servicio_id": 1, "cantidad": 1}]
        self.assertError(self.crear(detalles=lineas), 409, "detalles")

    def test_mascota_inexistente_404(self):
        self.assertError(self.crear(mascota_id=999), 404)


class TestConsultar(BaseApi):
    def test_sin_sesion_401(self):  # Anexo B 1
        self.assertError(APIClient().get(URL), 401)

    def test_obtener_inexistente_404(self):  # Anexo B 7
        self.assertError(self.api.get(f"{URL}999/"), 404)

    def test_listado_paginado_con_busqueda_y_filtro(self):  # Anexo B 8
        for n in range(1, 4):
            self.crear(fecha=dia(n), motivo=f"Control {n}")
        self.crear(mascota_id=2, motivo="Vacuna anual")
        r = self.api.get(URL, {"buscar": "control", "estado": "agendada", "page": 2, "page_size": 2})
        self.assertEqual(r.status_code, 200)
        datos = r.json()
        self.assertEqual(set(datos), {"count", "next", "previous", "results"})
        self.assertEqual((datos["count"], len(datos["results"])), (3, 1))
        self.assertIsNotNone(datos["previous"])

    def test_tamano_de_pagina_por_defecto_y_maximo(self):
        self.crear()
        self.assertEqual(len(self.api.get(URL).json()["results"]), 1)
        self.assertEqual(self.api.get(URL, {"page_size": 500}).status_code, 200)  # se limita a 100

    def test_pagina_inexistente_404(self):
        self.assertError(self.api.get(URL, {"page": 9}), 404)

    def test_filtro_invalido_400(self):
        self.assertError(self.api.get(URL, {"estado": "perdida"}), 400, "estado")
        self.assertError(self.api.get(URL, {"desde": "2026-12-10", "hasta": "2026-12-01"}), 400, "hasta")


class TestEstadosYBorrado(BaseApi):
    def test_cambio_permitido_200_y_no_permitido_409(self):  # Anexo B 13
        aid = self.crear().json()["id"]
        r = self.api.patch(f"{URL}{aid}/", {"estado": "realizada"}, format="json")
        self.assertEqual((r.status_code, r.json()["estado"]), (200, "realizada"))
        self.assertError(self.api.patch(f"{URL}{aid}/", {"estado": "cancelada"}, format="json"), 409, "estado")

    def test_estado_desconocido_400(self):
        aid = self.crear().json()["id"]
        self.assertError(self.api.patch(f"{URL}{aid}/", {"estado": "perdida"}, format="json"), 400, "estado")

    def test_put_no_permitido_405(self):
        aid = self.crear().json()["id"]
        self.assertError(self.api.put(f"{URL}{aid}/", {}, format="json"), 405)

    def test_recepcion_crea_y_cambia_estado_pero_no_elimina(self):  # Anexo B 14
        recepcion = self.como("recepcion1")
        aid = self.crear(cliente=recepcion).json()["id"]
        r = recepcion.patch(f"{URL}{aid}/", {"estado": "realizada"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertError(recepcion.delete(f"{URL}{aid}/"), 403)

    def test_eliminar_agendada_204_y_realizada_409(self):  # Anexo B 15
        libre = self.crear().json()["id"]
        self.assertEqual(self.api.delete(f"{URL}{libre}/").status_code, 204)
        self.assertError(self.api.get(f"{URL}{libre}/"), 404)

        realizada = self.crear(mascota_id=2).json()["id"]
        self.api.patch(f"{URL}{realizada}/", {"estado": "realizada"}, format="json")
        self.assertError(self.api.delete(f"{URL}{realizada}/"), 409, "estado")


class TestReporte(BaseApi):
    def test_reporte_200_con_datos(self):  # Anexo B 16
        aid = self.crear(fecha=dia(0)).json()["id"]
        self.api.patch(f"{URL}{aid}/", {"estado": "realizada"}, format="json")
        self.api.patch(f"{URL}{aid}/", {"estado": "pagada"}, format="json")
        self.crear(mascota_id=2, fecha=dia(0))  # agendada: no cuenta
        hoy = timezone.localdate().isoformat()

        r = self.como("recepcion1").get(REPORTE, {"desde": hoy, "hasta": hoy})
        self.assertEqual(r.status_code, 200)
        datos = r.json()
        self.assertEqual((datos["atenciones_pagadas"], datos["total_ingresos"]), (1, 39000))
        self.assertEqual(
            [(s["servicio_nombre"], s["cantidad"], s["ingresos"]) for s in datos["servicios"]],
            [("Vacuna antirrábica", 2, 24000), ("Consulta general", 1, 15000)],
        )

    def test_reporte_fechas_obligatorias_y_rango_valido(self):
        self.assertError(self.api.get(REPORTE, {"hasta": "2026-12-01"}), 400, "desde")
        self.assertError(self.api.get(REPORTE, {"desde": "2026-12-10", "hasta": "2026-12-01"}), 400, "hasta")

    def test_reporte_sin_sesion_401(self):
        self.assertError(APIClient().get(REPORTE, {"desde": "2026-12-01", "hasta": "2026-12-31"}), 401)
