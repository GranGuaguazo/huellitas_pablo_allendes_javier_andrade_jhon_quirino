"""
Serializers de mascotas (Pablo).

Un serializer de entrada, uno de filtros y uno de salida, sin ModelSerializer:
trabajan con las entidades de dominio, no con los modelos del ORM.

El de entrada revisa que los campos lleguen con el tipo correcto (el dueño es
un número, la fecha tiene formato AAAA-MM-DD). Los valores permitidos de
especie y sexo y la fecha futura los revisa el caso de uso, que lanza
DatoInvalido (400). El dueño inexistente responde 404, el nombre repetido
para el mismo dueño responde 409.
"""
from rest_framework import serializers

from veterinaria.domain.entities.mascota import ESPECIES

# --- Entrada ----------------------------------------------------------------


class MascotaEntradaSerializer(serializers.Serializer):
    """Cuerpo de POST (obligatorios: dueno_id, nombre, especie y sexo) y de PUT.

    En PATCH se usa con partial=True: solo llegan los campos que cambian.
    """

    dueno_id = serializers.IntegerField(min_value=1)
    nombre = serializers.CharField(max_length=60)
    especie = serializers.CharField(max_length=20)  # perro, gato, ave, ...
    sexo = serializers.CharField(max_length=1)  # M o H
    raza = serializers.CharField(
        max_length=60, required=False, allow_blank=True, allow_null=True
    )
    fecha_nacimiento = serializers.DateField(required=False, allow_null=True)


class FiltroMascotasSerializer(serializers.Serializer):
    """Parámetros del listado: ?buscar=&dueno=&especie=&page=&page_size="""

    buscar = serializers.CharField(required=False, allow_blank=True, max_length=100)
    dueno = serializers.IntegerField(required=False, min_value=1)  # id del dueño
    especie = serializers.ChoiceField(choices=ESPECIES, required=False, allow_blank=True)


# --- Salida -----------------------------------------------------------------


class MascotaSalidaSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    dueno_id = serializers.IntegerField()
    nombre = serializers.CharField()
    especie = serializers.CharField()
    raza = serializers.CharField(allow_null=True)
    sexo = serializers.CharField()
    fecha_nacimiento = serializers.DateField(allow_null=True)
