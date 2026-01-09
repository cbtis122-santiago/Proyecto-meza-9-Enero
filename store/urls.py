from django.urls import path
from . import views

urlpatterns = [
    # Vistas Públicas
    path('inicio/', views.inicio, name='inicio'),
    path('tienda/', views.tienda, name='tienda'),
    path('nosotros/', views.sobre_nosotros, name='sobre_nosotros'),
    path('contacto/', views.contacto, name='contacto'),

    # Autenticación
    path('registro/', views.registro_view, name='registro'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Panel de Administración
    path('admin/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/productos/', views.admin_productos, name='admin_productos'),
    path('admin/productos/crear/', views.crear_producto, name='crear_producto'),
    path('admin/productos/editar/<int:producto_id>/', views.editar_producto, name='editar_producto'),
    path('admin/productos/eliminar/<int:producto_id>/', views.eliminar_producto, name='eliminar_producto'),
    path('admin/categorias/', views.admin_categorias, name='admin_categorias'),
    path('admin/categorias/crear/', views.crear_categoria, name='crear_categoria'),
    path('admin/categorias/editar/<int:categoria_id>/', views.editar_categoria, name='editar_categoria'),
    path('admin/categorias/eliminar/<int:categoria_id>/', views.eliminar_categoria, name='eliminar_categoria'),
    path('admin/ordenes/', views.admin_ordenes, name='admin_ordenes'),
    path('admin/ordenes/<int:orden_id>/', views.detalle_orden_admin, name='detalle_orden_admin'),
    path('admin/usuarios/', views.admin_usuarios, name='admin_usuarios'),
]
