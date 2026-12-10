"""
Serializers de atenciones y detalle_atencion (Javier).

Un serializer de entrada y uno de salida, sin ModelSerializer: trabajan con
las entidades de dominio, no con los modelos del ORM. Los de entrada solo
revisan el formato (400); las reglas R1 y R2 las revisa el caso de uso (409).
"""
from rest_framework import serializers

from veterinaria.application.use_cases.atenciones import CANTIDAD_MAX, MOTIVO_MAX
from veterinaria.domain.entities.atencion import ESTADOS

# --- Entrada ----------------------------------------------------------------


class DetalleEntradaSerializer(serializers.Serializer):
    servicio_id = serializers.IntegerField(min_value=1)
    cantidad = serializers.IntegerField(min_value=1, max_value=CANTIDAD_MAX, default=1)
    # No hay precio_unitario: lo pone el catálogo (R2). Si llega, se ignora.


class AtencionEntradaSerializer(serializers.Serializer):
    mascota_id = serializers.IntegerField(min_value=1)
    fecha = serializers.DateTimeField()  # sin zona horaria = hora de Chile
    motivo = serializers.CharField(max_length=MOTIVO_MAX)  # quita espacios y rechaza vacío
    detalles = DetalleEntradaSerializer(many=True, allow_empty=False)


class CambioEstadoSerializer(serializers.Serializer):
    estado = serializers.ChoiceField(choices=ESTADOS)


class FiltroAtencionesSerializer(serializers.Serializer):
    """Parámetros del listado: ?buscar=&estado=&mascota=&desde=&hasta=&page=&page_size="""

    buscar = serializers.CharField(required=False, allow_blank=True, max_length=100)
    estado = serializers.ChoiceField(choices=ESTADOS, required=False)
    mascota = serializers.IntegerField(min_value=1, required=False)
    desde = serializers.DateField(required=False)
    hasta = serializers.DateField(required=False)

    def validate(self, datos):
        desde, hasta = datos.get("desde"), datos.get("hasta")
        if desde and hasta and desde > hasta:
            raise serializers.ValidationError(
                {"hasta": "La fecha 'hasta' no puede ser anterior a 'desde'."}
            )
        return datos


# --- Salida -----------------------------------------------------------------


class DetalleSalidaSerializer(serializers.Serializer):
    servicio_id = serializers.IntegerField()
    servicio_nombre = serializers.CharField()
    cantidad = serializers.IntegerField()
    precio_unitario = serializers.DecimalField(max_digits=10, decimal_places=2, coerce_to_string=False)
    subtotal = serializers.DecimalField(max_digits=12, decimal_places=2, coerce_to_string=False)


class AtencionSalidaSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    mascota_id = serializers.IntegerField()
    mascota_nombre = serializers.CharField()
    fecha = serializers.DateTimeField()
    motivo = serializers.CharField()
    estado = serializers.CharField()
    total = serializers.DecimalField(max_digits=10, decimal_places=2, coerce_to_string=False)
    fecha_creacion = serializers.DateTimeField()
    detalles = DetalleSalidaSerializer(many=True)
    # Para que el frontend muestre solo los botones de estado válidos
    transiciones_permitidas = serializers.SerializerMethodField()

    def get_transiciones_permitidas(self, atencion):
        return list(atencion.transiciones_permitidas())
