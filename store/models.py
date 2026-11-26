from django.conf import settings
from django.db import models


class Producto(models.Model):
    class Categoria(models.TextChoices):
        FIGURAS = "figuras", "Figuras"
        MANGAS = "mangas", "Mangas"
        CARTAS = "cartas", "Cartas"
        REFRESCOS = "refrescos", "Refrescos"

    nombre = models.CharField(max_length=150)
    categoria = models.CharField(
        max_length=20,
        choices=Categoria.choices,
        default=Categoria.FIGURAS,
    )
    precio = models.PositiveIntegerField()
    precio_anterior = models.PositiveIntegerField(null=True, blank=True)
    stock = models.PositiveIntegerField(default=0)
    descripcion = models.TextField(blank=True)

    class Meta:
        ordering = ["-id"]

    def __str__(self):
        return self.nombre


class Resena(models.Model):
    producto = models.ForeignKey(
        Producto,
        on_delete=models.CASCADE,
        related_name="resenas",
    )
    comentario = models.CharField(max_length=500)
    creada = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-creada", "-id"]

    def __str__(self):
        return f"Reseña de {self.producto}"


class MensajeContacto(models.Model):
    email = models.EmailField()
    mensaje = models.CharField(max_length=1000)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-creado", "-id"]

    def __str__(self):
        return f"Mensaje de {self.email}"


class Venta(models.Model):
    cliente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="ventas",
    )
    cliente_nombre = models.CharField(max_length=150)
    cliente_email = models.EmailField(blank=True)
    total = models.PositiveBigIntegerField()
    creada = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-creada", "-id"]

    @property
    def numero_boleta(self):
        return f"BOL-{self.pk:06d}"

    def __str__(self):
        return self.numero_boleta


class DetalleVenta(models.Model):
    venta = models.ForeignKey(
        Venta,
        on_delete=models.CASCADE,
        related_name="detalles",
    )
    producto = models.ForeignKey(
        Producto,
        on_delete=models.SET_NULL,
        related_name="detalles_venta",
        null=True,
        blank=True,
    )
    nombre_producto = models.CharField(max_length=150)
    precio_unitario = models.PositiveIntegerField()
    cantidad = models.PositiveIntegerField()

    class Meta:
        ordering = ["id"]

    @property
    def subtotal(self):
        return self.precio_unitario * self.cantidad

    def __str__(self):
        return f"{self.nombre_producto} × {self.cantidad}"
