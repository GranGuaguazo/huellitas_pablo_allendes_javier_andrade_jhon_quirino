"""
Pruebas de la autenticación de la API (Jhon): cookie HttpOnly con CSRF y header Authorization.

Usan CSRF real (enforce_csrf_checks=True) y solo la base default (SQLite de prueba).
    python manage.py test veterinaria.tests.test_api_auth -v 2
"""
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

CSRF = "/api/auth/csrf/"
LOGIN = "/api/auth/login/"
LOGOUT = "/api/auth/logout/"
ME = "/api/auth/me/"
CLAVE = "Prueba12345!"


class BaseAuth(TestCase):
    databases = {"default"}

    @classmethod
    def setUpTestData(cls):
        call_command("crear_roles", password=CLAVE, stdout=StringIO())

    def cliente(self):
        return APIClient(enforce_csrf_checks=True)

    def csrf(self, cliente):
        cliente.get(CSRF)
        return cliente.cookies["csrftoken"].value

    def login(self, cliente, username="veterinario1", password=CLAVE, con_csrf=True):
        extra = {"HTTP_X_CSRFTOKEN": self.csrf(cliente)} if con_csrf else {}
        return cliente.post(
            LOGIN, {"username": username, "password": password}, format="json", **extra
        )

    def assertError(self, respuesta, estado, campo=None):
        self.assertEqual(respuesta.status_code, estado, respuesta.content)
        cuerpo = respuesta.json()
        self.assertEqual(set(cuerpo), {"mensaje", "campo", "errores"})
        self.assertTrue(cuerpo["mensaje"])
        self.assertEqual(cuerpo["campo"], campo)


class TestLogin(BaseAuth):
    def test_csrf_entrega_la_cookie_legible_por_el_frontend(self):
        r = APIClient().get(CSRF)
        self.assertEqual(r.status_code, 200)
        self.assertIn("csrftoken", r.cookies)
        self.assertFalse(r.cookies["csrftoken"]["httponly"])

    def test_login_correcto_200_cookie_httponly_y_sin_token_en_json(self):  # Anexo B 2
        r = self.login(self.cliente())
        self.assertEqual(r.status_code, 200)
        datos = r.json()
        self.assertEqual((datos["username"], datos["rol"]), ("veterinario1", "veterinario"))
        self.assertNotIn("token", datos)
        self.assertTrue(r.cookies["auth_token"]["httponly"])

    def test_contrasena_incorrecta_400_con_formato_comun(self):  # Anexo B 2
        self.assertError(self.login(self.cliente(), password="mala"), 400)

    def test_campo_faltante_400_con_el_campo(self):
        c = self.cliente()
        token = self.csrf(c)
        r = c.post(LOGIN, {"password": "x"}, format="json", HTTP_X_CSRFTOKEN=token)
        self.assertError(r, 400, "username")

    def test_login_sin_csrf_403(self):
        self.assertError(self.login(self.cliente(), con_csrf=False), 403)

    def test_usuario_inactivo_400(self):
        get_user_model().objects.create_user("inactivo", password=CLAVE, is_active=False)
        self.assertError(self.login(self.cliente(), username="inactivo"), 400)


class TestSesion(BaseAuth):
    def test_me_informa_usuario_y_rol(self):  # Anexo B 3
        get_user_model().objects.create_superuser("admin", "a@huellitas.cl", CLAVE)
        casos = [("veterinario1", "veterinario"), ("recepcion1", "recepcion"), ("admin", "superusuario")]
        for usuario, rol in casos:
            with self.subTest(usuario=usuario):
                c = self.cliente()
                self.login(c, username=usuario)
                r = c.get(ME)
                self.assertEqual((r.status_code, r.json()["rol"]), (200, rol))

    def test_sin_sesion_401(self):  # Anexo B 1
        self.assertError(self.cliente().get(ME), 401)

    def test_cookie_con_token_invalido_401(self):
        c = self.cliente()
        c.cookies["auth_token"] = "x" * 40
        self.assertError(c.get(ME), 401)

    def test_logout_sin_csrf_403_y_el_token_sigue(self):
        c = self.cliente()
        self.login(c)
        self.assertError(c.post(LOGOUT), 403)
        self.assertEqual(Token.objects.count(), 1)

    def test_logout_con_csrf_204_borra_el_token_y_luego_401(self):  # Anexo B 17
        c = self.cliente()
        self.login(c)
        r = c.post(LOGOUT, HTTP_X_CSRFTOKEN=c.cookies["csrftoken"].value)
        self.assertEqual(r.status_code, 204)
        self.assertEqual(Token.objects.count(), 0)
        self.assertError(c.get(ME), 401)


class TestHeaderAuthorization(BaseAuth):
    def token(self, username="veterinario1"):
        usuario = get_user_model().objects.get(username=username)
        return Token.objects.create(user=usuario).key

    def test_header_token_funciona_sin_cookie(self):  # sección 4.1
        r = self.cliente().get(ME, HTTP_AUTHORIZATION=f"Token {self.token()}")
        self.assertEqual((r.status_code, r.json()["rol"]), (200, "veterinario"))

    def test_con_header_no_se_exige_csrf_y_el_logout_borra_el_token(self):
        r = self.cliente().post(LOGOUT, HTTP_AUTHORIZATION=f"Token {self.token()}")
        self.assertEqual(r.status_code, 204)
        self.assertEqual(Token.objects.count(), 0)

    def test_header_con_token_invalido_401(self):
        self.assertError(self.cliente().get(ME, HTTP_AUTHORIZATION="Token " + "0" * 40), 401)