# Importa a estrutura do Django que transforma campos em formulários validados.
from django import forms
# Importa os modelos que receberão os dados preenchidos.
from Cargos_Salarios.models import Cargo, Salario, Departamento

# Define os campos e opções usados para criar ou editar cargos.
class CargoForm(forms.ModelForm):
    # Limita o nível a valores conhecidos pela organização.
    nivel = forms.ChoiceField(
        label='Nível',
        choices=(
            ('Liderança (Y3)', 'Liderança (Y3)'),
            ('Técnico (Y2)', 'Técnico (Y2)'),
            ('Operacional (Y1)', 'Operacional (Y1)'),
        ),
    )
    # Exige uma referência de mercado e configura entrada numérica em centavos.
    salario_mercado = forms.DecimalField(
        label='Salário de mercado',
        min_value=0,
        required=True,
        widget=forms.NumberInput(attrs={'step': '0.01', 'min': '0'}),
    )

    # Informa ao Django como construir os campos do modelo Cargo.
    class Meta:
        # Vincula os dados do formulário ao modelo de cargos.
        model = Cargo
        # Expõe somente nome, nível, descrição e valores salariais.
        fields = ['nome', 'nivel', 'descricao', 'salario_base', 'salario_mercado']
        # Dá um rótulo claro ao valor interno exibido para a pessoa.
        labels = {'salario_base': 'Salário base / faixa interna'}
        # Aceita valores com centavos e impede números negativos no navegador.
        widgets = {'salario_base': forms.NumberInput(attrs={'step': '0.01', 'min': '0'})}
    
# Define os dados editáveis de um salário e seu período de vigência.
class SalarioForm(forms.ModelForm):
    # Configura a ligação entre campos e modelo.
    class Meta:
        # Salva os valores no modelo de salários.
        model = Salario
        # Permite editar valor e datas que delimitam sua vigência.
        fields = ['valor', 'data_inicio', 'data_fim']
    
# Define os dados básicos que podem ser editados em um departamento.
class DepartamentoForm(forms.ModelForm):
    # Informa ao Django como criar os campos do formulário.
    class Meta:
        # Vincula os campos ao modelo de departamentos.
        model = Departamento
        # Mantém a edição limitada a nome e descrição.
        fields = ['nome', 'descricao']