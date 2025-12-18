from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse
from .models import Producto, Categoria, Orden, DetalleOrden
from .forms import RegistroForm, LoginForm, ProductoForm, CategoriaForm, CheckoutForm
import json
from decimal import Decimal

def inicio(request):
    # Obtener productos destacados (uno por categoría)
    categorias = Categoria.objects.all()
    destacados = []
    for categoria in categorias:
        producto = Producto.objects.filter(categoria=categoria, destacado=True, activo=True).first()
        if producto:
            destacados.append(producto)
    context = {
        'destacados': destacados,
    }
    return render(request, 'store/inicio.html', context)

def tienda(request):
    productos = Producto.objects.filter(activo=True)
    categorias = Categoria.objects.all()
    
    # Filtros
    categoria_id = request.GET.get('categoria')
    nombre = request.GET.get('nombre')
    
    if categoria_id:
        productos = productos.filter(categoria_id=categoria_id)
    if nombre:
        productos = productos.filter(nombre__icontains=nombre)
    
    context = {
        'productos': productos,
        'categorias': categorias,
    }
    return render(request, 'store/tienda.html', context)

def sobre_nosotros(request):
    return render(request, 'store/sobre_nosotros.html')

def contacto(request):
    return render(request, 'store/contacto.html')

def registro_view(request):
    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registro exitoso.')
            return redirect('inicio')
    else:
        form = RegistroForm()
    return render(request, 'store/registro.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Bienvenido {username}.')
                return redirect('inicio')
            else:
                messages.error(request, 'Usuario o contraseña incorrectos.')
    else:
        form = LoginForm()
    return render(request, 'store/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, 'Sesión cerrada.')
    return redirect('inicio')

def carrito(request):
    # Obtener el carrito de la sesión
    carrito = request.session.get('carrito', {})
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
        'productos': productos,
        'total': total,
        'iva': iva,
        'total_con_iva': total_con_iva,
    }
    return render(request, 'store/carrito.html', context)

def agregar_al_carrito(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    carrito = request.session.get('carrito', {})
    
    carrito[str(producto_id)] = carrito.get(str(producto_id), 0) + 1
    request.session['carrito'] = carrito
    
    messages.success(request, f'Producto {producto.nombre} agregado al carrito.')
    return redirect('tienda')

def eliminar_del_carrito(request, producto_id):
    carrito = request.session.get('carrito', {})
    
    if str(producto_id) in carrito:
        del carrito[str(producto_id)]
        request.session['carrito'] = carrito
        messages.success(request, 'Producto eliminado del carrito.')
    
    return redirect('carrito')

def actualizar_carrito(request, producto_id):
    if request.method == 'POST':
        cantidad = int(request.POST.get('cantidad', 1))
        carrito = request.session.get('carrito', {})
        
        if cantidad > 0:
            carrito[str(producto_id)] = cantidad
        else:
            if str(producto_id) in carrito:
                del carrito[str(producto_id)]
        
        request.session['carrito'] = carrito
    
    return redirect('carrito')

@login_required
def checkout(request):
    carrito = request.session.get('carrito', {})
    if not carrito:
        messages.error(request, 'El carrito está vacío.')
        return redirect('carrito')
    
    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            # Calcular total
            total = Decimal('0.00')
            for producto_id, cantidad in carrito.items():
                producto = Producto.objects.get(id=producto_id)
                total += producto.precio * Decimal(cantidad)
            
            # Crear orden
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
            
            # Crear detalles de la orden
            for producto_id, cantidad in carrito.items():
                producto = Producto.objects.get(id=producto_id)
                DetalleOrden.objects.create(
                    orden=orden,
                    producto=producto,
                    cantidad=cantidad,
                    precio=producto.precio
                )
                # Reducir stock
                producto.stock -= cantidad
                producto.save()
            
            # Vaciar carrito de la sesión
            del request.session['carrito']
            
            return redirect('confirmacion_compra', orden_id=orden.id)
    else:
        form = CheckoutForm()
    
    # Calcular totales para mostrar en el resumen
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

@login_required
def confirmacion_compra(request, orden_id):
    orden = get_object_or_404(Orden, id=orden_id, cliente=request.user)
    return render(request, 'store/confirmacion_compra.html', {'orden': orden})

# ========== VISTAS DE ADMINISTRACIÓN ==========

def es_administrador(user):
    return user.is_staff

@login_required
@user_passes_test(es_administrador)
def admin_panel(request):
    return render(request, 'store/admin/base_admin.html')

# CRUD Productos
@login_required
@user_passes_test(es_administrador)
def admin_productos(request):
    productos = Producto.objects.all()
    return render(request, 'store/admin/productos/listar.html', {'productos': productos})

@login_required
@user_passes_test(es_administrador)
def crear_producto(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto creado exitosamente.')
            return redirect('admin_productos')
    else:
        form = ProductoForm()
    return render(request, 'store/admin/productos/crear.html', {'form': form})

@login_required
@user_passes_test(es_administrador)
def editar_producto(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES, instance=producto)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto actualizado exitosamente.')
            return redirect('admin_productos')
    else:
        form = ProductoForm(instance=producto)
    return render(request, 'store/admin/productos/editar.html', {'form': form, 'producto': producto})

@login_required
@user_passes_test(es_administrador)
def eliminar_producto(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    if request.method == 'POST':
        producto.delete()
        messages.success(request, 'Producto eliminado exitosamente.')
        return redirect('admin_productos')
    return render(request, 'store/admin/productos/eliminar.html', {'producto': producto})

# CRUD Categorías
@login_required
@user_passes_test(es_administrador)
def admin_categorias(request):
    categorias = Categoria.objects.all()
    return render(request, 'store/admin/categorias/listar.html', {'categorias': categorias})

@login_required
@user_passes_test(es_administrador)
def crear_categoria(request):
    if request.method == 'POST':
        form = CategoriaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoría creada exitosamente.')
            return redirect('admin_categorias')
    else:
        form = CategoriaForm()
    return render(request, 'store/admin/categorias/crear.html', {'form': form})

@login_required
@user_passes_test(es_administrador)
def editar_categoria(request, categoria_id):
    categoria = get_object_or_404(Categoria, id=categoria_id)
    if request.method == 'POST':
        form = CategoriaForm(request.POST, instance=categoria)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoría actualizada exitosamente.')
            return redirect('admin_categorias')
    else:
        form = CategoriaForm(instance=categoria)
    return render(request, 'store/admin/categorias/editar.html', {'form': form, 'categoria': categoria})

@login_required
@user_passes_test(es_administrador)
def eliminar_categoria(request, categoria_id):
    categoria = get_object_or_404(Categoria, id=categoria_id)
    if request.method == 'POST':
        categoria.delete()
        messages.success(request, 'Categoría eliminada exitosamente.')
        return redirect('admin_categorias')
    return render(request, 'store/admin/categorias/eliminar.html', {'categoria': categoria})

# Listar órdenes
@login_required
@user_passes_test(es_administrador)
def admin_ordenes(request):
    ordenes = Orden.objects.all().order_by('-fecha')
    return render(request, 'store/admin/ordenes/listar.html', {'ordenes': ordenes})

# Listar usuarios
@login_required
@user_passes_test(es_administrador)
def admin_usuarios(request):
    usuarios = User.objects.all()
    return render(request, 'store/admin/usuarios/listar.html', {'usuarios': usuarios})

# Listar detalles de una orden
@login_required
@user_passes_test(es_administrador)
def admin_detalles_orden(request, orden_id):
    orden = get_object_or_404(Orden, id=orden_id)
    detalles = orden.detalles.all()
    return render(request, 'store/admin/detalles_orden/listar.html', {'orden': orden, 'detalles': detalles})