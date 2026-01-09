from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from store.models import Categoria, Producto, Orden, DetalleOrden
from decimal import Decimal
import random
from datetime import datetime, timedelta

class Command(BaseCommand):
    help = 'Puebla la base de datos con datos de prueba para la Tienda ASICS'

    def handle(self, *args, **options):
        self.stdout.write('🌱 Iniciando siembra de datos para ASICS Store...')

        # Limpiar datos existentes para evitar duplicados en cada ejecución
        self.stdout.write('🗑️ Limpiando datos antiguos...')
        User.objects.filter(is_superuser=False).delete()
        Orden.objects.all().delete()
        DetalleOrden.objects.all().delete()
        Producto.objects.all().delete()
        Categoria.objects.all().delete()

        # 1. Crear superusuario si no existe
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@asicstore.com',
                password='admin123'
            )
            self.stdout.write(self.style.SUCCESS('✅ Superusuario creado (admin/admin123)'))
        else:
            self.stdout.write('ℹ️ Superusuario "admin" ya existe.')

        # 2. Crear algunos usuarios normales
        usuarios_normales = []
        for i in range(1, 6):
            username = f'cliente{i}'
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': f'{username}@email.com',
                    'password': 'cliente123',
                    'first_name': f'Cliente',
                    'last_name': f'Usuario{i}'
                }
            )
            # Hay que setear el password de esta forma para que se hashee correctamente
            if created:
                user.set_password('cliente123')
                user.save()
                usuarios_normales.append(user)
        self.stdout.write(self.style.SUCCESS(f'✅ {len(usuarios_normales)} usuarios de prueba creados'))

        # 3. Crear categorías
        categorias_nombres = ['Running', 'Trail', 'Tenis', 'Voleibol', 'SportStyle']
        categorias = []
        for nombre in categorias_nombres:
            cat, created = Categoria.objects.get_or_create(nombre=nombre)
            if created:
                categorias.append(cat)
        self.stdout.write(self.style.SUCCESS(f'✅ {len(categorias)} categorías creadas'))
        
        # Asegurarnos de tener categorías para usar, incluso si ya existían
        if not categorias:
            categorias = list(Categoria.objects.all())

        # 4. Crear productos (Zapatillas ASICS)
        productos_data = [
            {'nombre': 'GEL-Kayano 30', 'precio': 160.00, 'stock': 25, 'destacado': True, 'categoria': 'Running'},
            {'nombre': 'GEL-Nimbus 25', 'precio': 160.00, 'stock': 18, 'destacado': True, 'categoria': 'Running'},
            {'nombre': 'Trabuco Max 2', 'precio': 150.00, 'stock': 12, 'destacado': True, 'categoria': 'Trail'},
            {'nombre': 'Solution Speed FF 2', 'precio': 140.00, 'stock': 20, 'destacado': False, 'categoria': 'Tenis'},
            {'nombre': 'Metaspeed Sky+', 'precio': 250.00, 'stock': 10, 'destacado': True, 'categoria': 'Running'},
            {'nombre': 'GEL-Resolution 9', 'precio': 150.00, 'stock': 15, 'destacado': False, 'categoria': 'Tenis'},
            {'nombre': 'EX89', 'precio': 110.00, 'stock': 30, 'destacado': False, 'categoria': 'SportStyle'},
            {'nombre': 'GEL-NYC', 'precio': 130.00, 'stock': 22, 'destacado': True, 'categoria': 'SportStyle'},
        ]
        
        productos_creados = []
        for i, data in enumerate(productos_data):
            categoria_obj = Categoria.objects.get(nombre=data['categoria'])
            producto, created = Producto.objects.get_or_create(
                nombre=data['nombre'],
                defaults={
                    'categoria': categoria_obj,
                    'descripcion': f'Descripción detallada para la zapatilla {data["nombre"]}. Diseñada para ofrecer el máximo confort y rendimiento.',
                    'precio': Decimal(data['precio']),
                    'stock': data['stock'],
                    'destacado': data['destacado'],
                    'imagen': f'productos/zapato_{i+1}.jpg'
                }
            )
            if created:
                productos_creados.append(producto)
        self.stdout.write(self.style.SUCCESS(f'✅ {len(productos_creados)} productos creados'))

        if not productos_creados:
            productos_creados = list(Producto.objects.all())

        # 5. Crear órdenes de ejemplo
        estados = ['Pendiente', 'Procesando', 'Enviado', 'Entregado']
        ordenes_creadas = 0
        all_users = User.objects.filter(is_superuser=False)

        for usuario in all_users:
            for _ in range(random.randint(1, 3)): # Crear entre 1 y 3 órdenes por usuario
                total_orden = Decimal(0)
                orden = Orden.objects.create(
                    cliente=usuario,
                    estado=random.choice(estados),
                    direccion_envio=f'Calle Ficticia {random.randint(100, 999)}, Ciudad',
                    total=total_orden, # Se actualizará después
                    fecha=datetime.now() - timedelta(days=random.randint(1, 60))
                )
                
                # Crear detalles para la orden
                num_productos_en_orden = random.randint(1, 4)
                productos_seleccionados = random.sample(productos_creados, min(num_productos_en_orden, len(productos_creados)))

                for producto in productos_seleccionados:
                    cantidad = random.randint(1, 2)
                    if producto.stock >= cantidad:
                        precio = producto.precio
                        total_detalle = cantidad * precio
                        DetalleOrden.objects.create(
                            orden=orden,
                            producto=producto,
                            cantidad=cantidad,
                            precio=precio
                        )
                        total_orden += total_detalle
                
                orden.total = total_orden
                orden.save()
                ordenes_creadas += 1

        self.stdout.write(self.style.SUCCESS(f'✅ {ordenes_creadas} órdenes creadas'))
        
        self.stdout.write(self.style.SUCCESS('\n🎉 ¡Siembra de datos completada exitosamente!'))
        self.stdout.write('\n📊 Resumen:')
        self.stdout.write(f'   • Usuarios: {User.objects.count()}')
        self.stdout.write(f'   • Categorías: {Categoria.objects.count()}')
        self.stdout.write(f'   • Productos: {Producto.objects.count()}')
        self.stdout.write(f'   • Órdenes: {Orden.objects.count()}')
        self.stdout.write('\n🔑 Credenciales para probar:')
        self.stdout.write('   • Admin: usuario=admin, password=admin123')
        self.stdout.write('   • Cliente: usuario=cliente1, password=cliente123')
