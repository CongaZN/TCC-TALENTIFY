# Importa a base do Django que transforma campos de modelo em campos de formulário.
from django import forms
# Importa os modelos cujos dados os formulários vão receber.
from .models import login, CadastrarUsuario


# Define quais campos do modelo de conta podem ser apresentados como formulário.
class LoginForm(forms.ModelForm):
	# O Django lê estas opções para montar o formulário automaticamente.
	class Meta:
		# Liga o formulário ao modelo de contas já existente.
		model = login
		# Limita os campos exibidos aos dados necessários da conta.
		fields = ['username', 'password', 'email']


# Valida os dados necessários para criar uma conta de usuário.
class CadastrarUsuarioForm(forms.ModelForm):
	# Reúne as opções que o Django usa para construir o formulário.
	class Meta:
		# Salva os dados do formulário no modelo usado por novos cadastros.
		model = CadastrarUsuario
		# Apresenta somente os dados que a pessoa precisa informar.
		fields = ['username', 'password', 'email']
		# Personaliza os elementos HTML que o Django cria para esses campos.
		widgets = {
			# Esconde a senha digitada e indica ao navegador que é uma senha nova.
			'password': forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
		}

	# Limpa e verifica o nome antes de permitir que o formulário seja salvo.
	def clean_username(self):
		# Remove espaços externos para não criar nomes com espaços acidentais.
		username = self.cleaned_data['username'].strip()
		# Procura um nome igual sem diferenciar letras maiúsculas de minúsculas.
		if login.objects.filter(username__iexact=username).exists():
			# Para a validação e exibe uma mensagem junto ao campo.
			raise forms.ValidationError('Este usuário já está cadastrado.')
		# Devolve o nome limpo para a próxima etapa do formulário.
		return username

	# Limpa e verifica o e-mail antes de permitir que o formulário seja salvo.
	def clean_email(self):
		# Remove espaços externos e padroniza as letras para minúsculas.
		email = self.cleaned_data['email'].strip().lower()
		# Procura e-mails iguais sem diferenciar maiúsculas de minúsculas.
		if login.objects.filter(email__iexact=email).exists():
			# Impede a duplicação e explica o problema no próprio formulário.
			raise forms.ValidationError('Este e-mail já está cadastrado.')
		# Devolve o e-mail normalizado para a etapa de salvamento.
		return email
		email = self.cleaned_data['email'].strip().lower()
		# Verifica uma condição antes de executar o bloco abaixo.
		if (
			login.objects.filter(email__iexact=email).exists()
			or CadastrarUsuario.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists()
		):
			raise forms.ValidationError('Este e-mail já está cadastrado.')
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
