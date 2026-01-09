
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from decimal import Decimal
from store.models import Producto, Orden, DetalleOrden
from store.forms import CheckoutForm

# Vista para la página del carrito
def carrito(request):
    carrito = request.session.get('carrito', {})
    productos_en_carrito = []
    total = Decimal('0.00')

    for producto_id, cantidad in carrito.items():
        producto = get_object_or_404(Producto, id=producto_id)
        subtotal = producto.precio * Decimal(cantidad)
        total += subtotal
        productos_en_carrito.append({
            'producto': producto,
            'cantidad': cantidad,
            'subtotal': subtotal
        })
    
    iva = total * Decimal('0.16')
    total_con_iva = total + iva

    context = {
        'productos_en_carrito': productos_en_carrito,
        'total': total,
        'iva': iva,
        'total_con_iva': total_con_iva,
    }
    return render(request, 'store/carrito.html', context)

# Vista para agregar un producto al carrito
def agregar_al_carrito(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    cantidad = int(request.POST.get('cantidad', 1))
    
    carrito = request.session.get('carrito', {})
    
    # Si el producto ya está en el carrito, actualiza la cantidad
    if str(producto_id) in carrito:
        carrito[str(producto_id)] += cantidad
    else:
        carrito[str(producto_id)] = cantidad
        
    request.session['carrito'] = carrito
    messages.success(request, f'"{producto.nombre}" fue añadido al carrito.')
    
    return redirect('carrito')

# Vista para eliminar un producto del carrito
def eliminar_del_carrito(request, producto_id):
    carrito = request.session.get('carrito', {})
    
    if str(producto_id) in carrito:
        del carrito[str(producto_id)]
        request.session['carrito'] = carrito
        messages.success(request, 'Producto eliminado del carrito.')
        
    return redirect('carrito')

# Vista para actualizar la cantidad de un producto en el carrito (AJAX)
def actualizar_cantidad_carrito(request, producto_id):
    if request.method == 'POST':
        try:
            cantidad = int(request.POST.get('cantidad'))
            if cantidad <= 0:
                return JsonResponse({'error': 'La cantidad debe ser mayor que cero.'}, status=400)

            carrito = request.session.get('carrito', {})
            if str(producto_id) in carrito:
                carrito[str(producto_id)] = cantidad
                request.session['carrito'] = carrito
                
                # Recalcular totales para la respuesta JSON
                producto = get_object_or_404(Producto, id=producto_id)
                subtotal = producto.precio * Decimal(cantidad)
                
                # Calcular el total general del carrito
                total_carrito = Decimal('0.00')
                for pid, cant in carrito.items():
                    p = get_object_or_404(Producto, id=pid)
                    total_carrito += p.precio * Decimal(cant)
                
                iva = total_carrito * Decimal('0.16')
                total_con_iva = total_carrito + iva

                return JsonResponse({
                    'status': 'success',
                    'subtotal': f'{subtotal:.2f}',
                    'total': f'{total_carrito:.2f}',
                    'iva': f'{iva:.2f}',
                    'total_con_iva': f'{total_con_iva:.2f}'
                })
            else:
                return JsonResponse({'error': 'Producto no encontrado en el carrito.'}, status=404)
        except (ValueError, TypeError):
            return JsonResponse({'error': 'Cantidad inválida.'}, status=400)
    
    return JsonResponse({'error': 'Método no permitido.'}, status=405)


# Vista para el proceso de checkout (corregida y completa)
@login_required
def checkout(request):
    """Proceso de checkout con formulario de pago"""
    carrito = request.session.get('carrito', {})
    if not carrito:
        messages.error(request, 'El carrito está vacío.')
        return redirect('carrito')
    
    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            total = Decimal('0.00')
            for producto_id, cantidad in carrito.items():
                producto = Producto.objects.get(id=producto_id)
                total += producto.precio * Decimal(cantidad)
            
            orden = Orden.objects.create(
                cliente=request.user,
                total=total,
                direccion_envio=form.cleaned_data['direccion_envio'],
                metodo_pago=form.cleaned_data['metodo_pago'],
                banco=form.cleaned_data.get('banco', ''),
                nombre_titular=form.cleaned_data.get('nombre_titular', ''),
                numero_tarjeta=form.cleaned_data.get('numero_tarjeta', ''),
                cvv=form.cleaned_data.get('cvv', ''),
                fecha_expiracion=form.cleaned_data.get('fecha_expiracion', ''),
            )
            
            for producto_id, cantidad in carrito.items():
                producto = Producto.objects.get(id=producto_id)
                DetalleOrden.objects.create(
                    orden=orden,
                    producto=producto,
                    cantidad=cantidad,
                    precio=producto.precio
                )
                producto.stock -= cantidad
                producto.save()
            
            request.session['carrito'] = {}
            
            return redirect('confirmacion_compra', orden_id=orden.id)
    
    else:
        form = CheckoutForm()
    
    productos = []
    total = Decimal('0.00')
    for producto_id, cantidad in carrito.items():
        producto = get_object_or_404(Producto, id=producto_id)
        subtotal = producto.precio * Decimal(cantidad)
        total += subtotal
        productos.append({
            'producto': producto,
            'cantidad': cantidad,
            'subtotal': subtotal,
        })
    
    iva = total * Decimal('0.16')
    total_con_iva = total + iva
    
    context = {
        'form': form,
        'productos': productos,
        'total': total,
        'iva': iva,
        'total_con_iva': total_con_iva,
    }
    return render(request, 'store/checkout.html', context)

# Vista para la página de confirmación de compra
@login_required
def confirmacion_compra(request, orden_id):
    orden = get_object_or_404(Orden, id=orden_id, cliente=request.user)
    return render(request, 'store/confirmacion_compra.html', {'orden': orden})
