def obtener_o_crear_carrito(request):
    carrito = request.session.get('carrito')
    if not carrito:
        carrito = request.session['carrito'] = {'items': {}, 'total': 0.0}
    
    # Recalcular total
    total = 0
    for item_id, item_data in carrito['items'].items():
        total += float(item_data['precio']) * item_data['cantidad']
    
    carrito['total'] = total
    
    return carrito
