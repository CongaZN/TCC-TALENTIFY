# Fornece a data atual usada em novos registros salariais.
from datetime import date

# Importa construtores de formulários e validações do Django.
from django import forms
# Importa salários disponíveis para associar ao colaborador.
from Cargos_Salarios.models import Salario
# Importa os modelos que os formulários criam ou atualizam.
from Colaboradores.models import Colaborador, Bonificacao, Curriculo


# Define os campos e regras para cadastrar ou editar um colaborador.
class ColaboradorForm(forms.ModelForm):
    # Converte as opções da interface em valores booleanos usados no modelo.
    status = forms.TypedChoiceField(
        label='Status',
        choices=(('1', 'Ativo'), ('0', 'Inativo')),
        coerce=lambda value: value == '1',
    )
    # Exibe o salário do cargo sem permitir edição direta deste campo auxiliar.
    salario_cargo = forms.CharField(
        label='Salário do cargo',
        required=False,
        disabled=True,
    )
    # Envia a referência salarial como campo oculto, atualizada pelo salvamento.
    salario = forms.ModelChoiceField(
        queryset=Salario.objects.all(),
        required=False,
        widget=forms.HiddenInput,
    )
    # Define a ordem visual dos campos no formulário.
    field_order = ['nome', 'cpf', 'email', 'data_admissao', 'data_nascimento', 'telefone', 'status', 'foto', 'cargo', 'salario_cargo', 'salario']

    # Ajusta valores iniciais conforme o colaborador que está sendo editado.
    def __init__(self, *args, **kwargs):
        # Executa primeiro a configuração padrão do ModelForm.
        super().__init__(*args, **kwargs)
        # Converte o booleano salvo para a opção textual exibida no seletor.
        if self.instance and self.instance.pk:
            self.fields['status'].initial = '1' if self.instance.status else '0'
        # Mostra o salário-base do cargo ligado ao colaborador, se houver.
        if self.instance and self.instance.cargo_id:
            self.fields['salario_cargo'].initial = f'R$ {self.instance.cargo.salario_base:.2f}'

    # Garante que o colaborador aponte para o salário vigente do cargo escolhido.
    def save(self, commit=True):
        # Lê o cargo validado antes de persistir o colaborador.
        cargo = self.cleaned_data.get('cargo')
        # Só procura ou cria salário quando há um cargo selecionado.
        if cargo:
            # Reutiliza o salário vigente mais recente com o mesmo valor-base.
            salario = Salario.objects.filter(
                valor=cargo.salario_base,
                data_fim__isnull=True,
            ).order_by('-data_inicio').first()
            # Cria um registro de vigência quando ainda não existe salário correspondente.
            if salario is None:
                salario = Salario.objects.create(
                    valor=cargo.salario_base,
                    data_inicio=date.today(),
                )
            # Associa esse registro salarial ao colaborador antes do salvamento.
            self.instance.salario = salario
        # Mantém o comportamento normal do ModelForm e respeita a opção commit.
        return super().save(commit=commit)

    # Informa ao Django como construir os campos do formulário.
    class Meta:
        # Vincula os dados ao modelo de colaborador.
        model = Colaborador
        # Lista somente os campos editáveis por esta tela.
        fields = ['nome', 'cpf', 'email', 'data_admissao', 'data_nascimento', 'telefone', 'status', 'foto', 'cargo', 'salario']
        # Usa seletores de data nativos do navegador para facilitar a entrada.
        widgets = {
            'data_admissao': forms.DateInput(attrs={'type': 'date'}),
            'data_nascimento': forms.DateInput(attrs={'type': 'date'}),
            'telefone': forms.TextInput(attrs={
                'type': 'tel',
                'inputmode': 'tel',
                'pattern': r'[0-9()+.\s-]+',
                'title': 'Use números e caracteres de formatação, sem letras.',
                'autocomplete': 'tel',
            }),
        }


# Define os dados permitidos para registrar uma bonificação.
class BonificacaoForm(forms.ModelForm):
    # Configura a ligação com o modelo correspondente.
    class Meta:
        # Salva os valores no modelo de bonificação.
        model = Bonificacao
        # Pede colaborador, valor e data do registro.
        fields = ['colaborador', 'valor', 'data']


# Define os dados necessários para guardar um currículo de colaborador.
class CurriculoForm(forms.ModelForm):
    # Configura a ligação com o modelo correspondente.
    class Meta:
        # Salva os dados no modelo que guarda arquivos de currículo.
        model = Curriculo
        # Pede a pessoa a que pertence o arquivo e o próprio arquivo.
        fields = ['colaborador', 'arquivo']