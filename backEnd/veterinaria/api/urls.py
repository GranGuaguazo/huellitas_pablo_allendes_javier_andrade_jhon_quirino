from django.urls import path

from veterinaria.api.views_atenciones import AtencionDetalleView, AtencionesView
from veterinaria.api.views_auth import CsrfView, LoginView, LogoutView, MeView
from veterinaria.api.views_duenos import DuenoDetalleView, DuenosView
from veterinaria.api.views_mascotas import MascotaDetalleView, MascotasView
from veterinaria.api.views_reportes import IngresosPorServicioView
from veterinaria.api.views_servicios import ServicioDetalleView, ServiciosView

urlpatterns = [
    path("auth/csrf/", CsrfView.as_view()),
    path("auth/login/", LoginView.as_view()),
    path("auth/logout/", LogoutView.as_view()),
    path("auth/me/", MeView.as_view()),
    # Atenciones con su detalle (Javier)
    path("atenciones/", AtencionesView.as_view()),
    path("atenciones/<int:atencion_id>/", AtencionDetalleView.as_view()),
    # Dueños y mascotas (Pablo)
    path("duenos/", DuenosView.as_view()),
    path("duenos/<int:dueno_id>/", DuenoDetalleView.as_view()),
    path("mascotas/", MascotasView.as_view()),
    path("mascotas/<int:mascota_id>/", MascotaDetalleView.as_view()),
    # Servicios (Jhon)
    path("servicios/", ServiciosView.as_view()),
    path("servicios/<int:servicio_id>/", ServicioDetalleView.as_view()),
    # Reporte (Javier)
    path("reportes/ingresos-por-servicio/", IngresosPorServicioView.as_view()),
]