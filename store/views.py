from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.contrib import messages
from django.contrib.auth import get_user_model

# Modelos y Formularios
from .models import Producto, Categoria, Orden, ItemOrden, Cliente
from .forms import ProductoForm, CategoriaForm, OrdenEstadoForm, FormularioRegistro, FormularioLogin

User = get_user_model()

# ==============================================================================
# Decorador para Vistas de Administración
# ==============================================================================

def staff_required(view_func):
    """Decorador que verifica que el usuario sea staff."""
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_staff:
            return HttpResponseForbidden("<h1>Acceso Denegado</h1><p>No tienes permisos para ver esta página.</p>")
        return view_func(request, *args, **kwargs)
    return _wrapped_view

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
# Panel de Administración
# ==============================================================================

@staff_required
def admin_dashboard(request):
    stats = {
        'total_productos': Producto.objects.count(),
        'total_categorias': Categoria.objects.count(),
        'total_ordenes': Orden.objects.count(),
        'total_usuarios': User.objects.count(),
    }
    return render(request, 'store/admin/dashboard.html', {'stats': stats})

# --- Productos ---
@staff_required
def admin_productos(request):
    productos = Producto.objects.all().order_by('-id')
    return render(request, 'store/admin/productos.html', {'productos': productos})

@staff_required
def crear_producto(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto creado exitosamente.')
            return redirect('admin_productos')
    else:
        form = ProductoForm()
    return render(request, 'store/admin/crear_producto.html', {'form': form})

@staff_required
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
    return render(request, 'store/admin/editar_producto.html', {'form': form, 'producto': producto})

@staff_required
def eliminar_producto(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    if request.method == 'POST':
        producto.delete()
        messages.success(request, 'Producto eliminado exitosamente.')
        return redirect('admin_productos')
    # No se recomienda eliminar con GET, pero si se implementa, debería haber una página de confirmación.
    return redirect('admin_productos')

# --- Categorías ---
@staff_required
def admin_categorias(request):
    categorias = Categoria.objects.all().order_by('nombre')
    return render(request, 'store/admin/categorias.html', {'categorias': categorias})

@staff_required
def crear_categoria(request):
    if request.method == 'POST':
        form = CategoriaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoría creada exitosamente.')
            return redirect('admin_categorias')
    else:
        form = CategoriaForm()
    return render(request, 'store/admin/crear_categoria.html', {'form': form})

@staff_required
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
    return render(request, 'store/admin/editar_categoria.html', {'form': form, 'categoria': categoria})

@staff_required
def eliminar_categoria(request, categoria_id):
    categoria = get_object_or_404(Categoria, id=categoria_id)
    if request.method == 'POST': 
        categoria.delete()
        messages.success(request, 'Categoría eliminada exitosamente.')
        return redirect('admin_categorias')
    return redirect('admin_categorias')

# --- Órdenes ---
@staff_required
def admin_ordenes(request):
    ordenes = Orden.objects.all().order_by('-fecha_orden')
    return render(request, 'store/admin/ordenes.html', {'ordenes': ordenes})

@staff_required
def detalle_orden_admin(request, orden_id):
    orden = get_object_or_404(Orden, id=orden_id)
    if request.method == 'POST':
        form = OrdenEstadoForm(request.POST, instance=orden)
        if form.is_valid():
            form.save()
            messages.success(request, 'Estado de la orden actualizado.')
            return redirect('detalle_orden_admin', orden_id=orden.id)
    else:
        form = OrdenEstadoForm(instance=orden)
    return render(request, 'store/admin/detalle_orden.html', {'orden': orden, 'form': form})

# --- Usuarios ---
@staff_required
def admin_usuarios(request):
    usuarios = User.objects.filter(is_staff=False).order_by('-date_joined')
    return render(request, 'store/admin/usuarios.html', {'usuarios': usuarios})
