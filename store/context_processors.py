def carrito_context(request):
    """Context processor para mostrar la cantidad del carrito en todas las páginas"""
    carrito = request.session.get('carrito', {})
    carrito_count = sum(carrito.values())
    
    return {
        'carrito_count': carrito_count,
    }