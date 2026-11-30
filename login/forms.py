
# Importa a base do Django que transforma campos de modelo em campos de formulário.
from django import forms
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

# Importa os modelos cujos dados os formulários vão receber.
from .models import login, CadastrarUsuario


class LoginForm(forms.ModelForm):
    class Meta:
        model = login
        fields = ['username', 'password', 'email']


class CadastrarUsuarioForm(forms.ModelForm):
    class Meta:
        model = CadastrarUsuario
        fields = ['username', 'password', 'email']
        widgets = {
            'password': forms.PasswordInput(
                attrs={'autocomplete': 'new-password'}
            ),
        }

    def clean_username(self):
        username = self.cleaned_data['username'].strip()

        if (
            login.objects.filter(username__iexact=username).exists()
            or CadastrarUsuario.objects.filter(
                username__iexact=username
            ).exclude(pk=self.instance.pk).exists()
        ):
            raise forms.ValidationError(
                'Este usuário já está cadastrado.'
            )

        return username

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()

        if (
            login.objects.filter(email__iexact=email).exists()
            or CadastrarUsuario.objects.filter(
                email__iexact=email
            ).exclude(pk=self.instance.pk).exists()
        ):
            raise forms.ValidationError(
                'Este e-mail já está cadastrado.'
            )

        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')

        if password:
            self.instance.username = cleaned_data.get('username', '')
            self.instance.email = cleaned_data.get('email', '')

            try:
                validate_password(password, self.instance)
            except ValidationError as exc:
                self.add_error('password', exc)

        return cleaned_data
