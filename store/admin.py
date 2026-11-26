from django.contrib import admin

from .models import DetalleVenta, MensajeContacto, Producto, Resena, Venta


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


class DetalleVentaInline(admin.TabularInline):
    model = DetalleVenta
    extra = 0
    can_delete = False
    readonly_fields = ("producto", "nombre_producto", "precio_unitario", "cantidad")


@admin.register(Venta)
class VentaAdmin(admin.ModelAdmin):
    list_display = ("numero_boleta", "cliente_nombre", "cliente_email", "total", "creada")
    list_filter = ("creada",)
    search_fields = ("cliente_nombre", "cliente_email", "cliente__username")
    readonly_fields = ("cliente", "cliente_nombre", "cliente_email", "total", "creada")
    inlines = (DetalleVentaInline,)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
