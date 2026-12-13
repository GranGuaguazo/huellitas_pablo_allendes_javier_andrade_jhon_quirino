"""
Serializers de dueños (Pablo).

Un serializer de entrada, uno de filtros y uno de salida, sin ModelSerializer:
trabajan con las entidades de dominio, no con los modelos del ORM.

El de entrada solo revisa lo básico (que el campo llegue, que sea texto y que
no sea demasiado largo). El formato del RUT (dígito verificador) y del email
lo revisa el caso de uso, que lanza DatoInvalido (400): así hay una sola
fuente de verdad. Los duplicados (RUT, email) y el borrado protegido
responden 409.
"""
from rest_framework import serializers

# --- Entrada ----------------------------------------------------------------


class DuenoEntradaSerializer(serializers.Serializer):
    """Cuerpo de POST (todo obligatorio) y de PUT.

    En PATCH se usa con partial=True: solo llegan los campos que cambian.
    """

    rut = serializers.CharField(max_length=20)  # 12.345.678-5 o 123456785
    nombre = serializers.CharField(max_length=100)  # quita espacios y rechaza vacío
    telefono = serializers.CharField(max_length=20)
    email = serializers.CharField(max_length=120)
    comuna = serializers.CharField(max_length=60)


class FiltroDuenosSerializer(serializers.Serializer):
    """Parámetros del listado: ?buscar=&comuna=&page=&page_size="""

    buscar = serializers.CharField(required=False, allow_blank=True, max_length=100)
    comuna = serializers.CharField(required=False, allow_blank=True, max_length=60)


# --- Salida -----------------------------------------------------------------


class DuenoSalidaSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    rut = serializers.CharField()
    nombre = serializers.CharField()
    telefono = serializers.CharField()
    email = serializers.CharField()
    comuna = serializers.CharField()
    fecha_registro = serializers.DateTimeField(allow_null=True)
