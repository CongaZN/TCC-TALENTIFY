# Importa os construtores e validadores de formulário do Django.
from django import forms
# Importa os modelos que estes formulários criam ou atualizam.
from .models import Candidato, RecrutamentoGeral, RecrutamentoPorDepartamento, RecrutamentoPorColaborador, RelatorioDoCurriculo
# Importa o modelo de cargo para associar vagas e candidatos.
from Cargos_Salarios.models import Cargo, Departamento


# Define os campos e validações usados ao cadastrar um candidato.
class CandidatoForm(forms.ModelForm):
	# Ajusta campos conforme os dados e o modo de criação ou edição.
	def __init__(self, *args, **kwargs):
		# Deixa o Django configurar o ModelForm antes dos ajustes locais.
		super().__init__(*args, **kwargs)
		# Exige uma vaga para que o candidato pertença a um processo seletivo.
		self.fields['vaga'].required = True
		# Ordena opções para facilitar encontrar a vaga correta no formulário.
		self.fields['vaga'].queryset = RecrutamentoGeral.objects.all().order_by('titulo')
		# Exige currículo apenas na criação, não ao editar candidato já existente.
		self.fields['curriculo'].required = not self.instance.pk

	# Valida em conjunto os campos que dependem uns dos outros.
	def clean(self):
		# Mantém as validações padrão do ModelForm.
		cleaned_data = super().clean()
		# Recupera a vaga validada para derivar o cargo do candidato.
		vaga = cleaned_data.get('vaga')
		# Só associa um cargo quando o formulário contém uma vaga válida.
		if vaga:
			# Usa o cargo vinculado à vaga ou procura um cargo com o mesmo título.
			cargo = vaga.cargo or Cargo.objects.filter(nome__iexact=vaga.titulo.strip()).first()
			# Cria um cargo de apoio quando ainda não existe correspondência.
			if cargo is None:
				cargo = Cargo.objects.create(
					nome=vaga.titulo.strip(),
					descricao=f'Cargo criado a partir da vaga {vaga.titulo}.',
					salario_base=vaga.salario,
				)
			# Guarda o cargo encontrado ou criado no candidato que será salvo.
			self.instance.cargo = cargo
		# Retorna os valores validados para o fluxo normal do formulário.
		return cleaned_data

	# Restringe arquivos enviados ao formato PDF esperado pela análise.
	def clean_curriculo(self):
		# Obtém o arquivo que passou pelas validações básicas do campo.
		curriculo = self.cleaned_data.get('curriculo')
		# Recusa arquivos com extensão diferente de PDF.
		if curriculo and not curriculo.name.lower().endswith('.pdf'):
			raise forms.ValidationError('Envie o currículo em formato PDF.')
		# Retorna o arquivo validado para o salvamento.
		return curriculo

	# Informa ao Django como criar os campos a partir do modelo.
	class Meta:
		# Vincula o formulário ao registro de candidato.
		model = Candidato
		# Expõe somente os dados que a pessoa pode informar no cadastro.
		fields = ['vaga', 'nome', 'email', 'telefone', 'pretensao_salarial', 'curriculo']
		# Personaliza controles HTML para valores e arquivos.
		widgets = {
			'telefone': forms.TextInput(attrs={
				'type': 'tel',
				'inputmode': 'tel',
				'pattern': r'[0-9()+.\s-]+',
				'title': 'Use números e caracteres de formatação, sem letras.',
				'autocomplete': 'tel',
			}),
			# Configura a entrada monetária para aceitar centavos e não negativos.
			'pretensao_salarial': forms.NumberInput(attrs={'type': 'number', 'step': '0.01', 'min': '0'}),
			# Faz o seletor de arquivo oferecer PDFs como tipo aceito.
			'curriculo': forms.ClearableFileInput(attrs={'accept': '.pdf,application/pdf'}),
		}


# Define os dados e regras do formulário para criar ou editar uma vaga.
class RecrutamentoGeralForm(forms.ModelForm):
	# Permite informar um título manual em registros sem cargo associado.
	titulo = forms.CharField(required=False)
	# Preenche as áreas diretamente da mesma tabela usada pela aba Departamentos.
	departamento = forms.ChoiceField(
		choices=(),
		label='Departamento',
	)
	# Oferece cargos cadastrados sem consultar opções antes de inicializar o formulário.
	cargo = forms.ModelChoiceField(
		queryset=Cargo.objects.none(),
		label='Cargo',
		required=False,
		empty_label='Selecione um cargo cadastrado',
	)

	# Ajusta opções de cargo e valor inicial conforme o registro editado.
	def __init__(self, *args, **kwargs):
		# Executa a configuração padrão do ModelForm primeiro.
		super().__init__(*args, **kwargs)
		# Reflete inclusões e exclusões feitas na tela de departamentos.
		departamentos = list(Departamento.objects.order_by('nome').values_list('nome', flat=True))
		choices = [('', 'Selecione um departamento cadastrado')]
		choices.extend((nome, nome) for nome in departamentos)
		# Mantém editáveis vagas antigas cujo departamento já não existe no cadastro.
		if self.instance.pk and self.instance.departamento not in departamentos:
			choices.append((
				self.instance.departamento,
				f'{self.instance.departamento} (não cadastrado)',
			))
		self.fields['departamento'].choices = choices
		# Preenche o seletor com cargos cadastrados em ordem alfabética.
		self.fields['cargo'].queryset = Cargo.objects.order_by('nome')
		# Exige cargo em novas vagas e quando uma vaga existente já o possui.
		self.fields['cargo'].required = not self.instance.pk or bool(self.instance.cargo_id)
		# Mostra no seletor o cargo ligado ao registro que está sendo editado.
		if self.instance.pk:
			self.initial['cargo'] = self.instance.cargo_id

	# Declara modelo, campos editáveis e controles HTML adequados.
	class Meta:
		# Associa os dados ao modelo de vaga geral.
		model = RecrutamentoGeral
		# Limita a edição aos campos usados pelo processo seletivo.
		fields = ['cargo', 'titulo', 'departamento', 'status', 'data_recrutamento', 'salario', 'numero_candidatos', 'comentarios']
		# Escolhe widgets compatíveis com datas, números e texto longo.
		widgets = {
			'data_recrutamento': forms.DateInput(attrs={'type': 'date'}),
			'salario': forms.NumberInput(attrs={'type': 'number', 'step': '0.01', 'min': '0'}),
			'numero_candidatos': forms.NumberInput(attrs={'type': 'number', 'min': '0'}),
			'comentarios': forms.Textarea(attrs={'placeholder': 'Adicione requisitos, observações ou informações importantes sobre a oportunidade.'}),
		}

	# Confere campos relacionados antes de aceitar o formulário.
	def clean(self):
		# Reúne os valores que já passaram pelas validações individuais.
		cleaned_data = super().clean()
		# Exige cargo no cadastro inicial, mantendo edições antigas compatíveis.
		if not self.instance.pk and not cleaned_data.get('cargo'):
			self.add_error('cargo', 'Selecione um cargo para criar a vaga.')
		# Devolve os valores para o restante do processo de salvamento.
		return cleaned_data

	# Sincroniza título e cargo antes de gravar uma vaga.
	def save(self, commit=True):
		# Cria a instância sem gravar para poder ajustar campos relacionados.
		instance = super().save(commit=False)
		# Lê o cargo escolhido depois da validação.
		cargo = self.cleaned_data.get('cargo')
		# Se há cargo, usa seu nome como título canônico da vaga.
		if cargo:
			instance.cargo = cargo
			instance.titulo = cargo.nome
		# Permite manter título digitado quando não há cargo selecionado.
		elif self.cleaned_data.get('titulo'):
			instance.titulo = self.cleaned_data['titulo']
		# Só grava quando o chamador pediu salvamento imediato.
		if commit:
			instance.save()
			# Persiste também relações ManyToMany geradas pelo formulário.
			self.save_m2m()
		# Retorna o objeto para o chamador continuar o fluxo.
		return instance

# Define campos permitidos para registrar métricas por departamento.
class RecrutamentoPorDepartamentoForm(forms.ModelForm):
	# Associa os campos ao modelo correspondente.
	class Meta:
		model = RecrutamentoPorDepartamento
		fields = ['departamento', 'data_recrutamento', 'numero_candidatos', 'comentarios']


# Define campos permitidos para registrar métricas por colaborador.
class RecrutamentoPorColaboradorForm(forms.ModelForm):
	# Associa os campos ao modelo correspondente.
	class Meta:
		model = RecrutamentoPorColaborador
		fields = ['colaborador', 'data_recrutamento', 'numero_candidatos', 'comentarios']


# Define campos permitidos para registrar um relatório de currículo.
class RelatorioDoCurriculoForm(forms.ModelForm):
	# Associa os campos ao modelo correspondente.
	class Meta:
		model = RelatorioDoCurriculo
		fields = ['colaborador', 'data_analise', 'resultado', 'comentarios']
