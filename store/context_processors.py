def carrito_unidades(request):
    lineas = request.session.get("ichiban_carrito", [])
    if not isinstance(lineas, list):
        return {"carrito_unidades": 0}

    unidades = 0
    for linea in lineas:
        if not isinstance(linea, dict):
            continue
        cantidad = linea.get("cantidad")
        if isinstance(cantidad, int) and not isinstance(cantidad, bool) and cantidad > 0:
            unidades += cantidad
    return {"carrito_unidades": unidades}
