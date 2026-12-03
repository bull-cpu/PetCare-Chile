from rest_framework import serializers
from .models import Servicio


class ServicioSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.CharField(
        source="categoria.nombre",
        read_only=True
    )

    class Meta:
        model = Servicio
        fields = [
            "id",
            "categoria",
            "categoria_nombre",
            "codigo",
            "nombre",
            "descripcion",
            "precio",
            "estado",
            "imagen",
            "activo",
            "fecha_creacion",
        ]
        read_only_fields = ["id", "fecha_creacion"]