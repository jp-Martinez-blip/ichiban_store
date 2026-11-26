from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.core.validators import RegexValidator

from .models import MensajeContacto, Producto, Resena

User = get_user_model()


class RegistroForm(UserCreationForm):
    username = forms.CharField(
        max_length=20,
        validators=[
            RegexValidator(
                regex=r"^[a-zA-Z0-9]{3,20}$",
                message="Usa entre 3 y 20 letras o números.",
            )
        ],
    )
    email = forms.EmailField(required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")


class PerfilForm(forms.ModelForm):
    username = forms.CharField(
        max_length=20,
        validators=[
            RegexValidator(
                regex=r"^[a-zA-Z0-9]{3,20}$",
                message="Usa entre 3 y 20 letras o números.",
            )
        ],
    )

    class Meta:
        model = User
        fields = ("username", "email")


class ResenaForm(forms.ModelForm):
    class Meta:
        model = Resena
        fields = ("comentario",)
        widgets = {
            "comentario": forms.Textarea(attrs={"rows": 3, "maxlength": 500}),
        }


class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = (
            "nombre",
            "categoria",
            "precio",
            "precio_anterior",
            "stock",
            "descripcion",
        )
        widgets = {
            "nombre": forms.TextInput(attrs={"maxlength": 150}),
            "precio": forms.NumberInput(attrs={"min": 0}),
            "precio_anterior": forms.NumberInput(attrs={"min": 0}),
            "stock": forms.NumberInput(attrs={"min": 0}),
            "descripcion": forms.Textarea(attrs={"rows": 4}),
        }


class MensajeContactoForm(forms.ModelForm):
    class Meta:
        model = MensajeContacto
        fields = ("email", "mensaje")
        widgets = {
            "mensaje": forms.Textarea(attrs={"rows": 4, "maxlength": 1000}),
        }
