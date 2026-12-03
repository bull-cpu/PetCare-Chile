
from django.shortcuts import render


def api_frontend(request):
    return render(request, "servicios/api_frontend.html")
