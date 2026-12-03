
from rest_framework import viewsets
from rest_framework.permissions import DjangoModelPermissions
from rest_framework.authentication import SessionAuthentication
from rest_framework_simplejwt.authentication import JWTAuthentication

from .models import Servicio
from .serializers import ServicioSerializer


class ServicioModelPermissions(DjangoModelPermissions):
    perms_map = {
        "GET": ["%(app_label)s.view_%(model_name)s"],
        "OPTIONS": [],
        "HEAD": ["%(app_label)s.view_%(model_name)s"],
        "POST": ["%(app_label)s.add_%(model_name)s"],
        "PUT": ["%(app_label)s.change_%(model_name)s"],
        "PATCH": ["%(app_label)s.change_%(model_name)s"],
        "DELETE": ["%(app_label)s.delete_%(model_name)s"],
    }


class ServicioViewSet(viewsets.ModelViewSet):
    queryset = Servicio.objects.select_related("categoria").all()
    serializer_class = ServicioSerializer

    authentication_classes = [
        SessionAuthentication,
        JWTAuthentication,
    ]

    permission_classes = [ServicioModelPermissions]
