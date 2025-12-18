from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Producto, Categoria, Orden

class RegistroForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

class LoginForm(forms.Form):
    username = forms.CharField()
    password = forms.CharField(widget=forms.PasswordInput)

class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = ['nombre', 'descripcion', 'precio', 'imagen', 'categoria', 'stock', 'destacado', 'activo']

class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ['nombre', 'descripcion']

class CheckoutForm(forms.Form):
    direccion_envio = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}))
    metodo_pago = forms.ChoiceField(choices=Orden.METODO_PAGO_CHOICES)
    banco = forms.CharField(required=False)
    nombre_titular = forms.CharField(required=False)
    numero_tarjeta = forms.CharField(required=False, max_length=16)
    cvv = forms.CharField(required=False, max_length=4)
    fecha_expiracion = forms.CharField(required=False, max_length=7, help_text="Formato: MM/AAAA")
