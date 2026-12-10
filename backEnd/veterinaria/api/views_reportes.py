"""
Reporte de la clínica (Javier): ingresos por servicio en un rango de fechas.

    GET /api/reportes/ingresos-por-servicio/?desde=2026-11-01&hasta=2026-11-30   200

Las dos fechas son obligatorias (AAAA-MM-DD) y se incluyen en el rango. El
cálculo lo hace el caso de uso ReporteIngresosPorServicio. Lo ven los dos
roles: exige el permiso de ver atenciones.
"""
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from veterinaria.api.permissions import PermisosPorRol
from veterinaria.infrastructure import di
from veterinaria.infrastructure.models import AtencionModel


class RangoFechasSerializer(serializers.Serializer):
    desde = serializers.DateField()
    hasta = serializers.DateField()


class IngresoServicioSerializer(serializers.Serializer):
    servicio_id = serializers.IntegerField()
    servicio_nombre = serializers.CharField()
    cantidad = serializers.IntegerField()
    atenciones = serializers.IntegerField()
    ingresos = serializers.DecimalField(max_digits=14, decimal_places=2, coerce_to_string=False)


class ReporteIngresosSerializer(serializers.Serializer):
    desde = serializers.DateField()
    hasta = serializers.DateField()
    atenciones_pagadas = serializers.IntegerField()
    total_ingresos = serializers.DecimalField(max_digits=14, decimal_places=2, coerce_to_string=False)
    servicios = IngresoServicioSerializer(many=True)


class IngresosPorServicioView(APIView):
    permission_classes = [PermisosPorRol]
    queryset = AtencionModel.objects.none()  # exige view_atencionmodel

    def get(self, request):
        rango = RangoFechasSerializer(data=request.query_params)
        rango.is_valid(raise_exception=True)
        reporte = di.reporte_ingresos_por_servicio.ejecutar(
            rango.validated_data["desde"], rango.validated_data["hasta"]
        )
        return Response(ReporteIngresosSerializer(reporte).data)
