from django.conf import settings
from django.middleware.csrf import CsrfViewMiddleware
from rest_framework import exceptions
from rest_framework.authentication import TokenAuthentication


class _CSRFCheck(CsrfViewMiddleware):
    def _reject(self, request, reason):
        return reason  # devolvemos el motivo en vez de una respuesta HTTP


def enforce_csrf(request):
    """Falla con 403 si falta o no coincide el header X-CSRFToken."""
    check = _CSRFCheck(lambda req: None)
    check.process_request(request)
    reason = check.process_view(request, None, (), {})
    if reason:
        raise exceptions.PermissionDenied(f"CSRF falló: {reason}")


class CookieTokenAuthentication(TokenAuthentication):
    """El token se puede presentar de dos formas:

    1. Header ``Authorization: Token <clave>`` (Postman, apps móviles). No exige
       CSRF: el navegador nunca agrega ese header por su cuenta, así que otro
       sitio no puede hacer que viaje.
    2. Cookie HttpOnly ``auth_token`` (el navegador). Como la cookie viaja sola,
       POST, PUT, PATCH y DELETE exigen además el header X-CSRFToken.
    """

    def authenticate(self, request):
        con_header = super().authenticate(request)  # None si no hay "Token ..."
        if con_header is not None:
            return con_header

        key = request.COOKIES.get(settings.AUTH_COOKIE_NAME)
        if not key:
            return None
        usuario, token = self.authenticate_credentials(key)
        enforce_csrf(request)
        return (usuario, token)