from django.urls import path

from . import views

app_name = "store"

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("index.html", views.inicio, name="inicio_html"),
    path("pages/index.html", views.inicio, name="inicio_pagina"),
    path("pages/catalogo.html", views.catalogo, name="catalogo"),
    path("pages/producto.html", views.producto, name="producto"),
    path("pages/carrito.html", views.carrito, name="carrito"),
    path("pages/contacto.html", views.contacto, name="contacto"),
    path("pages/login.html", views.login_view, name="login"),
    path("pages/registro.html", views.registro, name="registro"),
    path("pages/perfil.html", views.perfil, name="perfil"),
    path("pages/mis-compras.html", views.mis_compras, name="mis_compras"),
    path("logout/", views.cerrar_sesion, name="cerrar_sesion"),
    path("pages/admin/panel.html", views.admin_panel, name="admin_panel"),
    path("pages/admin/productos.html", views.admin_productos, name="admin_productos"),
    path("pages/admin/inventario.html", views.admin_inventario, name="admin_inventario"),
    path("pages/admin/reportes.html", views.admin_reportes, name="admin_reportes"),
    path("pages/admin/usuarios.html", views.admin_usuarios, name="admin_usuarios"),
    path("pages/admin/ventas.html", views.admin_ventas, name="admin_ventas"),
]
