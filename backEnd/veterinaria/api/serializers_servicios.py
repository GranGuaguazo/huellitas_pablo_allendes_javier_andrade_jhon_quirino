"""
Serializers de servicios (Jhon).

Un serializer de entrada y uno de salida, sin ModelSerializer: trabajan con
las entidades de dominio, no con los modelos del ORM. Los de entrada solo
revisan el formato (400); los duplicados y el borrado protegido los revisa el
caso de uso (409).
"""
from rest_framework import serializers

# --- Entrada ----------------------------------------------------------------


class ServicioEntradaSerializer(serializers.Serializer):
    """Cuerpo de POST (todo obligatorio salvo descripción y activo) y de PUT.

    En PATCH se usa con partial=True: solo llegan los campos que cambian.
    """

    codigo = serializers.RegexField(
        r"^[A-Za-z]{3}-\d{2}$",
        max_length=10,
        error_messages={"invalid": "El código debe tener el formato AAA-00 (por ejemplo VAC-01)."},
    )
    nombre = serializers.CharField(max_length=100)  # quita espacios y rechaza vacío
    descripcion = serializers.CharField(
        max_length=1000, required=False, allow_blank=True, allow_null=True
    )
    precio = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=0)
    activo = serializers.BooleanField(required=False)


class FiltroServiciosSerializer(serializers.Serializer):
    """Parámetros del listado: ?buscar=&activo=&page=&page_size="""

    buscar = serializers.CharField(required=False, allow_blank=True, max_length=100)
    # allow_null + default=None: sin ?activo= se listan todos. Un BooleanField
    # común convertiría el parámetro ausente en False (solo los inactivos).
    activo = serializers.BooleanField(required=False, allow_null=True, default=None)


# --- Salida -----------------------------------------------------------------


class ServicioSalidaSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    codigo = serializers.CharField()
    nombre = serializers.CharField()
    descripcion = serializers.CharField(allow_null=True)
    precio = serializers.DecimalField(max_digits=10, decimal_places=2, coerce_to_string=False)
    activo = serializers.BooleanField()