from .models import Producto

def carrito_context(request):
    carrito = request.session.get('carrito', {})
    carrito_count = 0
    
    try:
        carrito_count = sum(int(cantidad) for cantidad in carrito.values())
    except (ValueError, TypeError):
        # Si el carrito tiene datos corruptos, se resetea
        request.session['carrito'] = {}
        carrito_count = 0
    
    total_carrito = 0
    # No es necesario calcular el total aquí, ya se hace en la vista del carrito.
    # Dejarlo así para no sobrecargar cada petición.
    
    return {
        'carrito_count': carrito_count,
        # 'carrito_total': total_carrito, # Opcional, descomentar si se necesita en toda la web
    }
