from django.urls import path
from . import views

urlpatterns = [
    # ========== VISTAS PÚBLICAS ========== 
    path('inicio/', views.inicio, name='inicio'),
    path('tienda/', views.tienda, name='tienda'),
    path('sobre-nosotros/', views.sobre_nosotros, name='sobre_nosotros'),
    path('contacto/', views.contacto, name='contacto'),
    
    # ========== AUTENTICACIÓN ========== 
    path('registro/', views.registro_view, name='registro'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # ========== CARRITO ========== 
    path('carrito/', views.carrito, name='carrito'),
    path('agregar-al-carrito/<int:producto_id>/', views.agregar_al_carrito, name='agregar_al_carrito'),
    path('eliminar-del-carrito/<int:producto_id>/', views.eliminar_del_carrito, name='eliminar_del_carrito'),
    path('actualizar-cantidad-carrito/<int:producto_id>/', views.actualizar_cantidad_carrito, name='actualizar_cantidad_carrito'),
    
    # ========== CHECKOUT ========== 
    path('checkout/', views.checkout, name='checkout'),
    path('confirmacion-compra/<int:orden_id>/', views.confirmacion_compra, name='confirmacion_compra'),
    
    # ========== PANEL ADMIN PERSONALIZADO ========== 
    path('panel-admin/', views.admin_dashboard, name='admin_dashboard'),
    path('panel-admin/productos/', views.admin_productos, name='admin_productos'),
    path('panel-admin/productos/crear/', views.crear_producto, name='crear_producto'),
    path('panel-admin/productos/editar/<int:producto_id>/', views.editar_producto, name='editar_producto'),
    path('panel-admin/productos/eliminar/<int:producto_id>/', views.eliminar_producto, name='eliminar_producto'),
    
    path('panel-admin/categorias/', views.admin_categorias, name='admin_categorias'),
    path('panel-admin/categorias/crear/', views.crear_categoria, name='crear_categoria'),
    path('panel-admin/categorias/editar/<int:categoria_id>/', views.editar_categoria, name='editar_categoria'),
    path('panel-admin/categorias/eliminar/<int:categoria_id>/', views.eliminar_categoria, name='eliminar_categoria'),
    
    path('panel-admin/ordenes/', views.admin_ordenes, name='admin_ordenes'),
    path('panel-admin/usuarios/', views.admin_usuarios, name='admin_usuarios'),
]
