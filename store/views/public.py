from django.shortcuts import render
from store.models import Producto, Categoria

def inicio(request):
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
