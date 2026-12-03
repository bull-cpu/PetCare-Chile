
from functools import wraps
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.views import redirect_to_login
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render, get_object_or_404, redirect

from .forms import ServicioForm
from .models import CategoriaServicio, Servicio


def catalogo(request):
    servicios = Servicio.objects.filter(
        activo=True,
        estado=Servicio.Estado.DISPONIBLE,
        categoria__activa=True
    ).select_related("categoria")

    busqueda = request.GET.get("q", "")

    if busqueda:
        servicios = servicios.filter(
            Q(nombre__icontains=busqueda) |
            Q(descripcion__icontains=busqueda) |
            Q(codigo__icontains=busqueda)
        )

    categoria_id = request.GET.get("categoria", "")

    if categoria_id:
        servicios = servicios.filter(categoria_id=categoria_id)

    orden = request.GET.get("orden", "nombre")

    if orden in ["nombre", "-nombre", "precio", "-precio"]:
        servicios = servicios.order_by(orden)
    else:
        servicios = servicios.order_by("nombre")

    paginador = Paginator(servicios, 6)
    pagina = request.GET.get("pagina")
    servicios_pagina = paginador.get_page(pagina)

    categorias = CategoriaServicio.objects.filter(activa=True)

    contexto = {
        "servicios": servicios_pagina,
        "categorias": categorias,
        "busqueda": busqueda,
        "categoria_seleccionada": categoria_id,
        "orden_seleccionado": orden,
    }

    return render(request, "servicios/catalogo.html", contexto)


def detalle_servicio(request, codigo):
    servicio = get_object_or_404(
        Servicio,
        codigo=codigo,
        activo=True,
        estado=Servicio.Estado.DISPONIBLE,
        categoria__activa=True
    )

    return render(
        request,
        "servicios/detalle.html",
        {"servicio": servicio}
    )


# Protege todas las operaciones del carrito.
def carrito_requiere_login(vista):
    @wraps(vista)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.info(
                request,
                "Debes iniciar sesión para utilizar el carrito."
            )
            return redirect_to_login(
                request.get_full_path(),
                login_url="login"
            )

        return vista(request, *args, **kwargs)

    return wrapper


@carrito_requiere_login
def ver_carrito(request):
    carrito = request.session.get("carrito", {})
    elementos = []
    total = Decimal("0.00")

    for servicio_id, cantidad in carrito.items():
        servicio = Servicio.objects.filter(
            id=servicio_id,
            activo=True,
            estado=Servicio.Estado.DISPONIBLE,
            categoria__activa=True
        ).first()

        if servicio:
            subtotal = servicio.precio * cantidad
            elementos.append({
                "servicio": servicio,
                "cantidad": cantidad,
                "subtotal": subtotal,
            })
            total += subtotal

    return render(
        request,
        "servicios/carrito.html",
        {
            "elementos": elementos,
            "total": total,
        }
    )


@carrito_requiere_login
def agregar_carrito(request, servicio_id):
    if request.method != "POST":
        return redirect("catalogo")

    servicio = get_object_or_404(
        Servicio,
        id=servicio_id,
        activo=True,
        estado=Servicio.Estado.DISPONIBLE,
        categoria__activa=True
    )

    carrito = request.session.get("carrito", {})
    clave = str(servicio.id)

    carrito[clave] = carrito.get(clave, 0) + 1

    request.session["carrito"] = carrito
    request.session.modified = True

    messages.success(
        request,
        f"{servicio.nombre} se agregó a tu carrito."
    )

    return redirect("ver_carrito")


@carrito_requiere_login
def actualizar_carrito(request, servicio_id):
    if request.method != "POST":
        return redirect("ver_carrito")

    carrito = request.session.get("carrito", {})
    clave = str(servicio_id)

    try:
        cantidad = int(request.POST.get("cantidad", 1))
    except (TypeError, ValueError):
        cantidad = 1

    if clave in carrito:
        if cantidad > 0:
            carrito[clave] = min(cantidad, 99)
        else:
            carrito.pop(clave)

    request.session["carrito"] = carrito
    request.session.modified = True

    messages.success(request, "Carrito actualizado.")

    return redirect("ver_carrito")


@carrito_requiere_login
def eliminar_carrito(request, servicio_id):
    if request.method != "POST":
        return redirect("ver_carrito")

    carrito = request.session.get("carrito", {})
    carrito.pop(str(servicio_id), None)

    request.session["carrito"] = carrito
    request.session.modified = True

    messages.success(request, "Servicio eliminado del carrito.")

    return redirect("ver_carrito")


@carrito_requiere_login
def vaciar_carrito(request):
    if request.method != "POST":
        return redirect("ver_carrito")

    request.session["carrito"] = {}
    request.session.modified = True

    messages.success(request, "El carrito está vacío.")

    return redirect("ver_carrito")


# Administración de servicios: solo personal autorizado.
@login_required
@user_passes_test(
    lambda usuario: usuario.has_perm("servicios.view_servicio"),
    login_url="login"
)
def administrar_servicios(request):
    servicios = Servicio.objects.select_related(
        "categoria"
    ).order_by("nombre")

    return render(
        request,
        "servicios/admin_servicios.html",
        {"servicios": servicios}
    )


@login_required
@user_passes_test(
    lambda usuario: usuario.has_perm("servicios.add_servicio"),
    login_url="login"
)
def crear_servicio(request):
    if request.method == "POST":
        form = ServicioForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            messages.success(
                request,
                "El servicio se creó correctamente."
            )
            return redirect("administrar_servicios")
    else:
        form = ServicioForm()

    return render(
        request,
        "servicios/formulario_servicio.html",
        {
            "form": form,
            "titulo": "Crear servicio"
        }
    )


@login_required
@user_passes_test(
    lambda usuario: usuario.has_perm("servicios.change_servicio"),
    login_url="login"
)
def editar_servicio(request, servicio_id):
    servicio = get_object_or_404(Servicio, id=servicio_id)

    if request.method == "POST":
        form = ServicioForm(
            request.POST,
            request.FILES,
            instance=servicio
        )

        if form.is_valid():
            form.save()
            messages.success(
                request,
                "El servicio se actualizó correctamente."
            )
            return redirect("administrar_servicios")
    else:
        form = ServicioForm(instance=servicio)

    return render(
        request,
        "servicios/formulario_servicio.html",
        {
            "form": form,
            "titulo": "Editar servicio"
        }
    )


@login_required
@user_passes_test(
    lambda usuario: usuario.has_perm("servicios.delete_servicio"),
    login_url="login"
)
def eliminar_servicio(request, servicio_id):
    servicio = get_object_or_404(Servicio, id=servicio_id)

    if request.method == "POST":
        servicio.activo = False
        servicio.save()

        messages.success(
            request,
            "El servicio fue desactivado correctamente."
        )

    return redirect("administrar_servicios")
