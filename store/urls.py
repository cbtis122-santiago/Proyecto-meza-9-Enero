
from django.urls import path
from store.views import public, auth, checkout, admin

urlpatterns = [
    # Rutas públicas
    path('', public.inicio, name='inicio'),
    path('tienda/', public.tienda, name='tienda'),
    path('sobre-nosotros/', public.sobre_nosotros, name='sobre_nosotros'),
    path('contacto/', public.contacto, name='contacto'),

    # Autenticación
    path('registro/', auth.registro_view, name='registro'),
    path('login/', auth.login_view, name='login'),
    path('logout/', auth.logout_view, name='logout'),

    # Carrito y Proceso de Compra (ahora todo en checkout.py)
    path('carrito/', checkout.carrito, name='carrito'),
    path('agregar_al_carrito/<int:producto_id>/', checkout.agregar_al_carrito, name='agregar_al_carrito'),
    path('eliminar_del_carrito/<int:producto_id>/', checkout.eliminar_del_carrito, name='eliminar_del_carrito'),
    path('actualizar-cantidad-carrito/<int:producto_id>/', checkout.actualizar_cantidad_carrito, name='actualizar_cantidad_carrito'),
    path('checkout/', checkout.checkout, name='checkout'),
    path('confirmacion_compra/<int:orden_id>/', checkout.confirmacion_compra, name='confirmacion_compra'),

    # Panel de Administración (corregido)
    path('admin/dashboard/', admin.admin_dashboard, name='admin_dashboard'),
    path('admin/productos/', admin.admin_productos, name='admin_productos'),
    path('admin/productos/crear/', admin.crear_producto, name='crear_producto'),
    path('admin/productos/editar/<int:producto_id>/', admin.editar_producto, name='editar_producto'),
    path('admin/productos/eliminar/<int:producto_id>/', admin.eliminar_producto, name='eliminar_producto'),
    path('admin/categorias/', admin.admin_categorias, name='admin_categorias'),
    path('admin/categorias/crear/', admin.crear_categoria, name='crear_categoria'),
    path('admin/categorias/editar/<int:categoria_id>/', admin.editar_categoria, name='editar_categoria'),
    path('admin/categorias/eliminar/<int:categoria_id>/', admin.eliminar_categoria, name='eliminar_categoria'),
    path('admin/ordenes/', admin.admin_ordenes, name='admin_ordenes'),
    path('admin/usuarios/', admin.admin_usuarios, name='admin_usuarios'),
]
