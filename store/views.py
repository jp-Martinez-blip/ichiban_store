import unicodedata
from functools import wraps

from django.contrib import messages
from django.contrib.auth import get_user_model, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.views import redirect_to_login
from django.db import transaction
from django.db.models import Count, F, Sum
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import MensajeContactoForm, PerfilForm, ProductoForm, RegistroForm, ResenaForm
from .models import DetalleVenta, Producto, Venta

User = get_user_model()
CARRITO_SESSION_KEY = "ichiban_carrito"
MAX_CANTIDAD_CARRITO = 999


class CompraInvalida(Exception):
    pass


def _normalizar(texto):
    texto = unicodedata.normalize("NFD", texto.casefold())
    return "".join(caracter for caracter in texto if unicodedata.category(caracter) != "Mn")


def _carrito_actual(request):
    carrito_guardado = request.session.get(CARRITO_SESSION_KEY, [])
    if not isinstance(carrito_guardado, list):
        _guardar_carrito(request, [])
        return []

    carrito = []
    for linea in carrito_guardado:
        if not isinstance(linea, dict):
            continue
        try:
            producto_id = int(linea.get("id"))
            cantidad = int(linea.get("cantidad"))
        except (TypeError, ValueError):
            continue
        producto = Producto.objects.filter(pk=producto_id).first()
        if producto is None or producto.stock < 1 or cantidad < 1:
            continue
        carrito.append(
            {
                "id": producto.pk,
                "cantidad": min(cantidad, producto.stock, MAX_CANTIDAD_CARRITO),
            }
        )
    if carrito != carrito_guardado:
        _guardar_carrito(request, carrito)
    return carrito


def _guardar_carrito(request, carrito):
    request.session[CARRITO_SESSION_KEY] = carrito
    request.session.modified = True


def _es_administrador(user):
    return user.is_authenticated and user.is_staff


def _requiere_administrador(view):
    @login_required(login_url="/pages/login.html")
    @wraps(view)
    def comprobar_permiso(request, *args, **kwargs):
        if not _es_administrador(request.user):
            from django.core.exceptions import PermissionDenied

            raise PermissionDenied
        return view(request, *args, **kwargs)

    return comprobar_permiso


def inicio(_request):
    return redirect("store:catalogo")


def catalogo(request):
    productos = Producto.objects.all()
    categoria = request.GET.get("categoria", "todas")
    categorias = dict(Producto.Categoria.choices)
    if categoria not in categorias:
        categoria = "todas"
    if categoria != "todas":
        productos = productos.filter(categoria=categoria)

    oferta = request.GET.get("oferta") == "1"
    if oferta:
        productos = productos.filter(precio_anterior__isnull=False)

    solo_stock = request.GET.get("solo_stock") == "1"
    if solo_stock:
        productos = productos.filter(stock__gt=0)

    texto = request.GET.get("q", "")[:60]
    texto_normalizado = _normalizar(texto.strip())
    if texto_normalizado:
        # La búsqueda compara ignorando mayúsculas y tildes.
        productos = [
            producto
            for producto in productos
            if texto_normalizado
            in _normalizar(f"{producto.nombre} {producto.get_categoria_display()}")
        ]

    orden = request.GET.get("orden", "novedad")
    ordenes = {
        "precio-asc": "precio",
        "precio-desc": "-precio",
        "novedad": "-id",
    }
    if orden not in ordenes:
        orden = "novedad"
    if isinstance(productos, list):
        productos.sort(key=lambda producto: getattr(producto, ordenes[orden].lstrip("-")))
        if ordenes[orden].startswith("-"):
            productos.reverse()
    else:
        productos = productos.order_by(ordenes[orden])

    return render(
        request,
        "pages/catalogo.html",
        {
            "productos": productos,
            "categorias": Producto.Categoria.choices,
            "categoria_seleccionada": categoria,
            "oferta": oferta,
            "solo_stock": solo_stock,
            "q": texto,
            "orden": orden,
            "total_productos": len(productos),
        },
    )


def producto(request):
    try:
        producto_id = int(request.GET.get("id") or request.POST.get("id", ""))
    except (TypeError, ValueError):
        raise Http404("Producto no encontrado.")
    item = get_object_or_404(Producto, pk=producto_id)
    formulario_resena = ResenaForm()
    if request.method == "POST":
        formulario_resena = ResenaForm(request.POST)
        if formulario_resena.is_valid():
            resena = formulario_resena.save(commit=False)
            resena.producto = item
            resena.save()
            messages.success(request, "Tu reseña fue publicada.")
            return redirect(f"/pages/producto.html?id={item.pk}")

    return render(
        request,
        "pages/producto.html",
        {
            "producto": item,
            "resenas": item.resenas.all(),
            "formulario_resena": formulario_resena,
        },
    )


def carrito(request):
    if request.method == "POST" and request.POST.get("accion") == "comprar":
        if not request.user.is_authenticated:
            return redirect_to_login(
                reverse("store:carrito"),
                login_url=reverse("store:login"),
            )
        return _procesar_compra(request)

    carrito = _carrito_actual(request)
    if request.method == "POST":
        accion = request.POST.get("accion")
        if accion not in {"agregar", "actualizar", "quitar"}:
            messages.error(request, "La operación del carrito no es válida.")
            return redirect("store:carrito")

        try:
            producto_id = int(request.POST.get("producto_id", ""))
        except (TypeError, ValueError):
            messages.error(request, "No encontramos ese producto.")
            return redirect("store:carrito")

        producto_obj = Producto.objects.filter(pk=producto_id).first()
        if producto_obj is None:
            messages.error(request, "No encontramos ese producto.")
            return redirect("store:carrito")

        if accion == "quitar":
            carrito_nuevo = [linea for linea in carrito if linea["id"] != producto_id]
            if len(carrito_nuevo) == len(carrito):
                messages.error(request, "Ese producto no está en el carrito.")
                return redirect("store:carrito")
            carrito = carrito_nuevo
            _guardar_carrito(request, carrito)
        else:
            try:
                cantidad = int(request.POST.get("cantidad", "1"))
            except (TypeError, ValueError):
                cantidad = 0

            if producto_obj.stock < 1:
                carrito = [linea for linea in carrito if linea["id"] != producto_obj.pk]
                messages.error(request, "El producto no tiene stock disponible.")
            elif cantidad < 1 or cantidad > MAX_CANTIDAD_CARRITO:
                messages.error(request, "La cantidad debe estar entre 1 y 999.")
            else:
                linea_actual = next(
                    (linea for linea in carrito if linea["id"] == producto_obj.pk),
                    None,
                )
                nueva_cantidad = cantidad
                if accion == "agregar" and linea_actual:
                    nueva_cantidad += linea_actual["cantidad"]
                nueva_cantidad = min(nueva_cantidad, producto_obj.stock, MAX_CANTIDAD_CARRITO)
                carrito = [linea for linea in carrito if linea["id"] != producto_obj.pk]
                carrito.append({"id": producto_obj.pk, "cantidad": nueva_cantidad})
                _guardar_carrito(request, carrito)
                messages.success(request, "Carrito actualizado.")
        return redirect("store:carrito")

    filas = []
    total = 0
    productos = Producto.objects.in_bulk(linea["id"] for linea in carrito)
    carrito_validado = []
    for linea in carrito:
        producto_obj = productos.get(linea["id"])
        if producto_obj is None or producto_obj.stock < 1:
            continue
        cantidad = min(linea["cantidad"], producto_obj.stock)
        subtotal = producto_obj.precio * cantidad
        filas.append(
            {
                "producto": producto_obj,
                "cantidad": cantidad,
                "subtotal": subtotal,
            }
        )
        carrito_validado.append({"id": producto_obj.pk, "cantidad": cantidad})
        total += subtotal
    if carrito_validado != carrito:
        _guardar_carrito(request, carrito_validado)

    return render(
        request,
        "pages/carrito.html",
        {
            "filas_carrito": filas,
            "total_carrito": total,
        },
    )


def _procesar_compra(request):
    carrito_guardado = request.session.get(CARRITO_SESSION_KEY, [])
    if not isinstance(carrito_guardado, list) or not carrito_guardado:
        messages.error(request, "Tu carrito está vacío.")
        return redirect("store:carrito")

    cantidades = {}
    for linea in carrito_guardado:
        if not isinstance(linea, dict):
            messages.error(request, "No se pudo validar el carrito. Revísalo e inténtalo otra vez.")
            return redirect("store:carrito")
        try:
            producto_id = int(linea.get("id"))
            cantidad = int(linea.get("cantidad"))
        except (TypeError, ValueError):
            messages.error(request, "No se pudo validar el carrito. Revísalo e inténtalo otra vez.")
            return redirect("store:carrito")
        if producto_id < 1 or cantidad < 1:
            messages.error(request, "No se pudo validar el carrito. Revísalo e inténtalo otra vez.")
            return redirect("store:carrito")
        cantidades[producto_id] = cantidades.get(producto_id, 0) + cantidad
        if cantidades[producto_id] > MAX_CANTIDAD_CARRITO:
            messages.error(request, "La cantidad solicitada supera el límite permitido.")
            return redirect("store:carrito")

    try:
        with transaction.atomic():
            productos = {
                producto.pk: producto
                for producto in Producto.objects.select_for_update()
                .filter(pk__in=cantidades)
                .order_by("pk")
            }
            if len(productos) != len(cantidades):
                raise CompraInvalida(
                    "Un producto del carrito ya no está disponible. Revísalo e inténtalo otra vez."
                )

            total = 0
            detalles = []
            for producto_id, cantidad in cantidades.items():
                producto = productos[producto_id]
                if producto.stock < cantidad:
                    raise CompraInvalida(
                        f"Stock insuficiente para «{producto.nombre}». "
                        "Ajustamos la disponibilidad; revisa tu carrito."
                    )
                total += producto.precio * cantidad
                detalles.append(
                    DetalleVenta(
                        producto=producto,
                        nombre_producto=producto.nombre,
                        precio_unitario=producto.precio,
                        cantidad=cantidad,
                    )
                )

            for producto_id, cantidad in cantidades.items():
                actualizado = Producto.objects.filter(
                    pk=producto_id,
                    stock__gte=cantidad,
                ).update(stock=F("stock") - cantidad)
                if actualizado != 1:
                    raise CompraInvalida(
                        f"El stock de «{productos[producto_id].nombre}» cambió. "
                        "Revisa tu carrito e inténtalo otra vez."
                    )

            venta = Venta.objects.create(
                cliente=request.user,
                cliente_nombre=request.user.get_full_name() or request.user.get_username(),
                cliente_email=request.user.email,
                total=total,
            )
            for detalle in detalles:
                detalle.venta = venta
            DetalleVenta.objects.bulk_create(detalles)
    except CompraInvalida as error:
        messages.error(request, str(error))
        return redirect("store:carrito")

    _guardar_carrito(request, [])
    return redirect("store:venta_detalle", venta_id=venta.pk)


def contacto(request):
    formulario = MensajeContactoForm(request.POST or None)
    if request.method == "POST" and formulario.is_valid():
        formulario.save()
        messages.success(request, "Recibimos tu mensaje.")
        return redirect("store:contacto")
    return render(request, "pages/contacto.html", {"formulario": formulario})


def login_view(request):
    datos = request.POST.copy() if request.method == "POST" else None
    if datos is not None and not datos.get("username") and datos.get("email"):
        usuario = User.objects.filter(email__iexact=datos["email"]).first()
        datos["username"] = usuario.get_username() if usuario else datos["email"]

    formulario = AuthenticationForm(request, data=datos)
    if request.method == "POST" and formulario.is_valid():
        auth_login(request, formulario.get_user())
        destino = request.POST.get("next") or request.GET.get("next")
        if not url_has_allowed_host_and_scheme(
            destino,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            destino = None
        if destino:
            return redirect(destino)
        return redirect("store:catalogo")
    return render(request, "pages/login.html", {"formulario": formulario})


def registro(request):
    formulario = RegistroForm(request.POST or None)
    if request.method == "POST" and formulario.is_valid():
        usuario = formulario.save()
        auth_login(request, usuario)
        return redirect("store:catalogo")
    return render(request, "pages/registro.html", {"formulario": formulario})


@login_required(login_url="/pages/login.html")
def perfil(request):
    formulario = PerfilForm(request.POST or None, instance=request.user)
    if request.method == "POST" and formulario.is_valid():
        formulario.save()
        messages.success(request, "Tu perfil fue actualizado.")
        return redirect("store:perfil")
    return render(request, "pages/perfil.html", {"formulario": formulario})


@require_POST
def cerrar_sesion(request):
    auth_logout(request)
    return redirect("store:catalogo")


@login_required(login_url="/pages/login.html")
def mis_compras(request):
    compras = Venta.objects.filter(cliente=request.user)
    return render(request, "pages/mis-compras.html", {"compras": compras})


@login_required(login_url="/pages/login.html")
def venta_detalle(request, venta_id):
    venta = get_object_or_404(
        Venta.objects.select_related("cliente").prefetch_related("detalles"),
        pk=venta_id,
    )
    if venta.cliente_id != request.user.pk and not request.user.is_staff:
        from django.core.exceptions import PermissionDenied

        raise PermissionDenied
    return render(request, "pages/venta-detalle.html", {"venta": venta})


@_requiere_administrador
def admin_panel(request):
    productos = Producto.objects.all()
    contexto = {
        "seccion_admin": "panel",
        "total_productos": productos.count(),
        "total_unidades": productos.aggregate(total=Sum("stock"))["total"] or 0,
        "productos_bajos": productos.filter(stock__gt=0, stock__lte=3).count(),
        "productos_agotados": productos.filter(stock=0).count(),
    }
    return render(request, "pages/admin/panel.html", contexto)


@_requiere_administrador
def admin_productos(request):
    return render(
        request,
        "pages/admin/productos.html",
        {"productos": Producto.objects.all(), "seccion_admin": "productos"},
    )


@_requiere_administrador
def admin_producto_crear(request):
    formulario = ProductoForm(request.POST or None)
    if request.method == "POST" and formulario.is_valid():
        producto = formulario.save()
        messages.success(request, f"El producto «{producto.nombre}» fue creado.")
        return redirect("store:admin_productos")
    return render(
        request,
        "pages/admin/producto-form.html",
        {
            "formulario": formulario,
            "seccion_admin": "productos",
            "titulo": "Crear producto",
            "texto_boton": "Crear producto",
        },
    )


@_requiere_administrador
def admin_producto_editar(request, producto_id):
    producto = get_object_or_404(Producto, pk=producto_id)
    formulario = ProductoForm(request.POST or None, instance=producto)
    if request.method == "POST" and formulario.is_valid():
        formulario.save()
        messages.success(request, f"El producto «{producto.nombre}» fue actualizado.")
        return redirect("store:admin_productos")
    return render(
        request,
        "pages/admin/producto-form.html",
        {
            "formulario": formulario,
            "producto": producto,
            "seccion_admin": "productos",
            "titulo": "Editar producto",
            "texto_boton": "Guardar cambios",
        },
    )


@_requiere_administrador
def admin_producto_eliminar(request, producto_id):
    producto = get_object_or_404(Producto, pk=producto_id)
    if request.method == "POST":
        if request.POST.get("confirmar") == "si":
            nombre = producto.nombre
            producto.delete()
            messages.success(request, f"El producto «{nombre}» fue eliminado.")
        else:
            messages.error(request, "Confirma la eliminación para continuar.")
        return redirect("store:admin_productos")
    return render(
        request,
        "pages/admin/producto-eliminar.html",
        {"producto": producto, "seccion_admin": "productos"},
    )


@_requiere_administrador
def admin_inventario(request):
    return render(
        request,
        "pages/admin/inventario.html",
        {"productos": Producto.objects.all(), "seccion_admin": "inventario"},
    )


@_requiere_administrador
def admin_reportes(request):
    reportes = []
    valor_total = 0
    for clave, etiqueta in Producto.Categoria.choices:
        resumen = Producto.objects.filter(categoria=clave).aggregate(
            productos=Count("pk"),
            unidades=Sum("stock"),
            valor=Sum(F("stock") * F("precio")),
        )
        valor = resumen["valor"] or 0
        valor_total += valor
        reportes.append(
            {
                "categoria": etiqueta,
                "productos": resumen["productos"],
                "unidades": resumen["unidades"] or 0,
                "valor": valor,
            }
        )
    return render(
        request,
        "pages/admin/reportes.html",
        {
            "reportes": reportes,
            "valor_total": valor_total,
            "seccion_admin": "reportes",
        },
    )


@_requiere_administrador
def admin_usuarios(request):
    return render(
        request,
        "pages/admin/usuarios.html",
        {"usuarios": User.objects.order_by("username"), "seccion_admin": "usuarios"},
    )


@_requiere_administrador
def admin_ventas(request):
    return render(
        request,
        "pages/admin/ventas.html",
        {
            "ventas": Venta.objects.select_related("cliente"),
            "seccion_admin": "ventas",
        },
    )
