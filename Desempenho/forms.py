# Importa os controles e validadores de formulário do Django.
from django import forms
# Importa os modelos persistidos pelos formulários de desempenho.
from Desempenho.models import DesempenhoGeral, DesempenhoPorDepartamento, DesempenhoPorColaborador


# Define os campos para registrar uma avaliação média geral.
class DesempenhoGeralForm(forms.ModelForm):
	# Configura a ligação entre campos e modelo.
	class Meta:
		# Salva os dados no modelo de avaliação geral.
		model = DesempenhoGeral
		# Pede data, nota média e comentário opcional.
		fields = ['data_avaliacao', 'pontuacao_media', 'comentarios']


# Define os campos para avaliar o desempenho médio de uma área.
class DesempenhoPorDepartamentoForm(forms.ModelForm):
	# Configura o formulário a partir do modelo por departamento.
	class Meta:
		# Persiste os valores no modelo de avaliação departamental.
		model = DesempenhoPorDepartamento
		# Pede área, data, média e comentário opcional.
		fields = ['departamento', 'data_avaliacao', 'pontuacao_media', 'comentarios']


# Define e valida uma avaliação individual de colaborador.
class DesempenhoPorColaboradorForm(forms.ModelForm):
	# Usa um seletor de data nativo para evitar formatos digitados inconsistentes.
	data_avaliacao = forms.DateField(
		widget=forms.DateInput(attrs={'type': 'date'})
	)
	# Restringe a nota ao intervalo de zero a cem e permite duas casas decimais.
	pontuacao = forms.DecimalField(
		max_digits=5,
		decimal_places=2,
		min_value=0,
		max_value=100,
		widget=forms.NumberInput(attrs={
			'min': '0',
			'max': '100',
			'step': '0.01',
		})
	)

	# Informa ao Django como construir os campos restantes do formulário.
	class Meta:
		# Salva dados no modelo de avaliação individual.
		model = DesempenhoPorColaborador
		# Pede colaborador, data, nota e comentário opcional.
		fields = ['colaborador', 'data_avaliacao', 'pontuacao', 'comentarios']

