from django.urls import path
from . import views

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('tienda/', views.tienda, name='tienda'),
    path('sobre-nosotros/', views.sobre_nosotros, name='sobre_nosotros'),
    path('contacto/', views.contacto, name='contacto'),
    
    path('registro/', views.registro_view, name='registro'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    path('carrito/', views.carrito, name='carrito'),
    path('agregar-al-carrito/<int:producto_id>/', views.agregar_al_carrito, name='agregar_al_carrito'),
    path('eliminar-del-carrito/<int:producto_id>/', views.eliminar_del_carrito, name='eliminar_del_carrito'),
    path('actualizar-carrito/<int:producto_id>/', views.actualizar_carrito, name='actualizar_carrito'),
    
    path('checkout/', views.checkout, name='checkout'),
    path('confirmacion-compra/<int:orden_id>/', views.confirmacion_compra, name='confirmacion_compra'),
    
    # Admin
    path('admin-panel/', views.admin_panel, name='admin_panel'),
    path('admin-panel/productos/', views.admin_productos, name='admin_productos'),
    path('admin-panel/productos/crear/', views.crear_producto, name='crear_producto'),
    path('admin-panel/productos/editar/<int:producto_id>/', views.editar_producto, name='editar_producto'),
    path('admin-panel/productos/eliminar/<int:producto_id>/', views.eliminar_producto, name='eliminar_producto'),
    
    path('admin-panel/categorias/', views.admin_categorias, name='admin_categorias'),
    path('admin-panel/categorias/crear/', views.crear_categoria, name='crear_categoria'),
    path('admin-panel/categorias/editar/<int:categoria_id>/', views.editar_categoria, name='editar_categoria'),
    path('admin-panel/categorias/eliminar/<int:categoria_id>/', views.eliminar_categoria, name='eliminar_categoria'),
    
    path('admin-panel/ordenes/', views.admin_ordenes, name='admin_ordenes'),
    path('admin-panel/ordenes/<int:orden_id>/', views.admin_detalles_orden, name='admin_detalles_orden'),
    path('admin-panel/usuarios/', views.admin_usuarios, name='admin_usuarios'),
]
