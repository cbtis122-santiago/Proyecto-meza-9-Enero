from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.decorators import login_required
from .models import Producto, Categoria, Orden, ItemOrden, Cliente
from .forms import FormularioRegistro, FormularioLogin, FormularioProducto, FormularioCategoria, FormularioEstadoOrden
from django.contrib import messages
from django.http import JsonResponse, HttpResponseForbidden
from django.db.models import Sum

User = get_user_model()

# ==============================================================================
# Decorador para Vistas de Administración
# ==============================================================================

def staff_required(view_func):
    """ Decorator to ensure the user is authenticated and is a staff member. """
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            from django.contrib.auth.views import redirect_to_login
            return redirect_to_login(request.get_full_path())
        if not request.user.is_staff:
            return HttpResponseForbidden('<h1>Acceso Denegado</h1><p>No tienes permisos de administrador para ver esta página.</p>')
        return view_func(request, *args, **kwargs)
    return wrapper

# ==============================================================================
# Vistas Públicas
# ==============================================================================

def inicio(request):
    productos_destacados = Producto.objects.filter(destacado=True)[:6]
    return render(request, 'store/inicio.html', {'productos_destacados': productos_destacados})

def tienda(request):
    productos = Producto.objects.all()
    categorias = Categoria.objects.all()
    return render(request, 'store/tienda.html', {'productos': productos, 'categorias': categorias})

def sobre_nosotros(request):
    return render(request, 'store/sobre_nosotros.html')

def contacto(request):
    return render(request, 'store/contacto.html')

# ==============================================================================
# Autenticación
# ==============================================================================

def registro_view(request):
    if request.method == 'POST':
        form = FormularioRegistro(request.POST)
        if form.is_valid():
            user = form.save()
            Cliente.objects.create(usuario=user)
            login(request, user)
            messages.success(request, '¡Registro exitoso! Has iniciado sesión.')
            return redirect('inicio')
    else:
        form = FormularioRegistro()
    return render(request, 'store/registro.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = FormularioLogin(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if user.is_staff:
                return redirect('admin_dashboard')
            return redirect('inicio')
    else:
        form = FormularioLogin()
    return render(request, 'store/login.html', {'form': form})

@login_required
def logout_view(request):
    logout(request)
    messages.success(request, 'Has cerrado sesión.')
    return redirect('inicio')

# ==============================================================================
# Carrito
# ==============================================================================

def carrito(request):
    # Tu lógica para ver el carrito aquí
    return render(request, 'store/carrito.html')

def agregar_al_carrito(request, producto_id):
    # Tu lógica para agregar aquí
    return redirect('carrito')

def eliminar_del_carrito(request, producto_id):
    # Tu lógica para eliminar aquí
    return redirect('carrito')

def actualizar_cantidad_carrito(request, producto_id):
    # Tu lógica para actualizar aquí
    return JsonResponse({'status': 'success'})


# ==============================================================================
# Checkout
# ==============================================================================

@login_required
def checkout(request):
    # Tu lógica para el checkout aquí
    return render(request, 'store/checkout.html')

@login_required
def procesar_pago(request):
    if request.method == 'POST':
        carrito = request.session.get('carrito', {})
        if not carrito:
            return redirect('tienda')
        cliente = get_object_or_404(Cliente, usuario=request.user)
        total_orden = 0 # Calcular total
        orden = Orden.objects.create(cliente=cliente, total=total_orden)
        # ... crear ItemOrden ...
        del request.session['carrito']
        return redirect('confirmacion_compra', orden_id=orden.id)
    return redirect('checkout')

@login_required
def confirmacion_compra(request, orden_id):
    orden = get_object_or_404(Orden, id=orden_id, cliente__usuario=request.user)
    return render(request, 'store/confirmacion_compra.html', {'orden': orden})

# ==============================================================================
# Panel de Administración Personalizado
# ==============================================================================

@staff_required
def admin_dashboard(request):
    stats = {
        'total_productos': Producto.objects.count(),
        'total_categorias': Categoria.objects.count(),
        'total_ordenes': Orden.objects.count(),
        'total_usuarios': User.objects.count(),
        'ordenes_pendientes': Orden.objects.filter(estado='Pendiente').count(),
        'productos_bajo_stock': Producto.objects.filter(stock__lt=10).count(),
    }
    return render(request, 'store/admin/dashboard.html', {'stats': stats})

@staff_required
def admin_productos(request):
    productos = Producto.objects.all()
    return render(request, 'store/admin/productos.html', {'productos': productos})

@staff_required
def crear_producto(request):
    if request.method == 'POST':
        form = FormularioProducto(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('admin_productos')
    else:
        form = FormularioProducto()
    return render(request, 'store/admin/crear_producto.html', {'form': form})

@staff_required
def editar_producto(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    if request.method == 'POST':
        form = FormularioProducto(request.POST, request.FILES, instance=producto)
        if form.is_valid():
            form.save()
            return redirect('admin_productos')
    else:
        form = FormularioProducto(instance=producto)
    return render(request, 'store/admin/editar_producto.html', {'form': form})

@staff_required
def eliminar_producto(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    producto.delete()
    return redirect('admin_productos')

@staff_required
def admin_categorias(request):
    categorias = Categoria.objects.all()
    return render(request, 'store/admin/categorias.html', {'categorias': categorias})

@staff_required
def crear_categoria(request):
    if request.method == 'POST':
        form = FormularioCategoria(request.POST)
        if form.is_valid():
            form.save()
            return redirect('admin_categorias')
    else:
        form = FormularioCategoria()
    return render(request, 'store/admin/crear_categoria.html', {'form': form})

@staff_required
def editar_categoria(request, categoria_id):
    categoria = get_object_or_404(Categoria, id=categoria_id)
    if request.method == 'POST':
        form = FormularioCategoria(request.POST, instance=categoria)
        if form.is_valid():
            form.save()
            return redirect('admin_categorias')
    else:
        form = FormularioCategoria(instance=categoria)
    return render(request, 'store/admin/editar_categoria.html', {'form': form})

@staff_required
def eliminar_categoria(request, categoria_id):
    categoria = get_object_or_404(Categoria, id=categoria_id)
    categoria.delete()
    return redirect('admin_categorias')

@staff_required
def admin_ordenes(request):
    ordenes = Orden.objects.all()
    return render(request, 'store/admin/ordenes.html', {'ordenes': ordenes})

@staff_required
def admin_usuarios(request):
    usuarios = User.objects.all()
    return render(request, 'store/admin/usuarios.html', {'usuarios': usuarios})
