def carrito_context(request):
    carrito = request.session.get('carrito', {})
    cantidad_total = sum(carrito.values())
    return {'carrito_cantidad': cantidad_total}
