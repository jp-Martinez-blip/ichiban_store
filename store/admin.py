from django.contrib import admin

from .models import MensajeContacto, Producto, Resena


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "categoria", "precio", "stock")
    list_filter = ("categoria",)
    search_fields = ("nombre", "descripcion")


@admin.register(Resena)
class ResenaAdmin(admin.ModelAdmin):
    list_display = ("producto", "creada")
    list_filter = ("creada",)


@admin.register(MensajeContacto)
class MensajeContactoAdmin(admin.ModelAdmin):
    list_display = ("email", "creado")
    list_filter = ("creado",)
