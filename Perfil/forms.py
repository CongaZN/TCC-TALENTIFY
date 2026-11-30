# Importa a estrutura do Django que gera e valida formulários.
from django import forms
# Importa os modelos que receberão os dados informados pela pessoa.
from .models import Perfil, FotoPerfil


# Define os campos do perfil que podem ser editados pelo formulário.
class PerfilForm(forms.ModelForm):
	# Reúne as opções que o Django usa para montar o formulário.
	class Meta:
		# Salva as informações no modelo Perfil.
		model = Perfil
		# Expõe somente os campos pessoais e profissionais permitidos aqui.
		fields = ['nome', 'email', 'telefone', 'endereco', 'cargo', 'departamento']
		widgets = {
			'telefone': forms.TextInput(attrs={
				'type': 'tel',
				'inputmode': 'tel',
				'pattern': r'[0-9()+.\s-]*',
				'title': 'Use números e caracteres de formatação, sem letras.',
				'autocomplete': 'tel',
			}),
		}


# Define os campos usados para vincular uma imagem a um perfil.
class FotoPerfilForm(forms.ModelForm):
	# Informa ao Django como construir o formulário de imagem.
	class Meta:
		# Salva os dados no modelo que guarda fotos de perfil.
		model = FotoPerfil
		# Pede a pessoa e o arquivo que serão ligados pelo formulário.
		fields = ['perfil', 'imagem']
