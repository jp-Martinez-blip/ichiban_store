from django import template

register = template.Library()


@register.filter
def clp(valor):
    try:
        return "$" + f"{int(valor):,}".replace(",", ".")
    except (TypeError, ValueError):
        return "$0"


@register.filter
def descuento(producto):
    precio_anterior = producto.precio_anterior
    if not precio_anterior:
        return 0
    return round((1 - producto.precio / precio_anterior) * 100)


@register.filter
def glifo(categoria):
    return {
        "figuras": "像",
        "mangas": "漫",
        "cartas": "札",
        "refrescos": "飲",
    }.get(categoria, "一")
