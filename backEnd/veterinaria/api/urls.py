from django.urls import path

from veterinaria.api.views_atenciones import AtencionDetalleView, AtencionesView
from veterinaria.api.views_auth import CsrfView, LoginView, LogoutView, MeView
from veterinaria.api.views_reportes import IngresosPorServicioView

urlpatterns = [
    path("auth/csrf/", CsrfView.as_view()),
    path("auth/login/", LoginView.as_view()),
    path("auth/logout/", LogoutView.as_view()),
    path("auth/me/", MeView.as_view()),
    # Atenciones con su detalle (Javier)
    path("atenciones/", AtencionesView.as_view()),
    path("atenciones/<int:atencion_id>/", AtencionDetalleView.as_view()),
    # Reporte (Javier)
    path("reportes/ingresos-por-servicio/", IngresosPorServicioView.as_view()),
]