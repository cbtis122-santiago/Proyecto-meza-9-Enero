
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpResponseForbidden
from django.contrib.auth.models import User
from store.models import Producto, Categoria, Orden
from store.forms import ProductoForm, CategoriaForm

def staff_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not request.user.is_staff:
            return HttpResponseForbidden("No tienes permisos para acceder a esta sección.")
        return view_func(request, *args, **kwargs)
    return wrapper

@staff_required
def admin_dashboard(request):
    """Dashboard del panel de administración"""
    stats = {
        'total_productos': Producto.objects.count(),
        'total_categorias': Categoria.objects.count(),
        'total_ordenes': Orden.objects.count(),
        'total_usuarios': User.objects.count(),
        'ordenes_pendientes': Orden.objects.filter(estado='pendiente').count(),
        'productos_bajo_stock': Producto.objects.filter(stock__lt=5).count(),
    }
    
    return render(request, 'store/admin/dashboard.html', {'stats': stats})

@staff_required
def admin_productos(request):
    """Lista todos los productos"""
    productos = Producto.objects.all().order_by('-id')
    return render(request, 'store/admin/productos/listar.html', {'productos': productos})

@staff_required
def crear_producto(request):
    """Crea un nuevo producto"""
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto creado exitosamente.')
            return redirect('admin_productos')
    else:
        form = ProductoForm()
    return render(request, 'store/admin/productos/crear.html', {'form': form})

@staff_required
def editar_producto(request, producto_id):
    """Edita un producto existente"""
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

@staff_required
def eliminar_producto(request, producto_id):
    """Elimina un producto"""
    producto = get_object_or_404(Producto, id=producto_id)
    if request.method == 'POST':
        producto.delete()
        messages.success(request, 'Producto eliminado exitosamente.')
        return redirect('admin_productos')
    return render(request, 'store/admin/productos/eliminar.html', {'producto': producto})

@staff_required
def admin_categorias(request):
    """Lista todas las categorías"""
    categorias = Categoria.objects.all().order_by('-id')
    return render(request, 'store/admin/categorias/listar.html', {'categorias': categorias})

@staff_required
def crear_categoria(request):
    """Crea una nueva categoría"""
    if request.method == 'POST':
        form = CategoriaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoría creada exitosamente.')
            return redirect('admin_categorias')
    else:
        form = CategoriaForm()
    return render(request, 'store/admin/categorias/crear.html', {'form': form})

@staff_required
def editar_categoria(request, categoria_id):
    """Edita una categoría existente"""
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

@staff_required
def eliminar_categoria(request, categoria_id):
    """Elimina una categoría"""
    categoria = get_object_or_404(Categoria, id=categoria_id)
    if request.method == 'POST':
        categoria.delete()
        messages.success(request, 'Categoría eliminada exitosamente.')
        return redirect('admin_categorias')
    return render(request, 'store/admin/categorias/eliminar.html', {'categoria': categoria})

@staff_required
def admin_ordenes(request):
    """Lista todas las órdenes"""
    ordenes = Orden.objects.all().order_by('-fecha')
    return render(request, 'store/admin/ordenes/listar.html', {'ordenes': ordenes})

@staff_required
def admin_usuarios(request):
    """Lista todos los usuarios"""
    usuarios = User.objects.all().order_by('-date_joined')
    return render(request, 'store/admin/usuarios/listar.html', {'usuarios': usuarios})
