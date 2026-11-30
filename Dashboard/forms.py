# Importa a estrutura do Django que gera e valida formulários.
from django import forms
# Importa os modelos persistidos pelos formulários do dashboard.
from Dashboard.models import Dashboard, ExportarRelatorio, TaxaSalarialPorDepartamento


# Define os campos editáveis de um painel personalizado.
class DashboardForm(forms.ModelForm):
    # Informa ao Django como criar os campos do formulário.
    class Meta:
        # Salva os dados no modelo Dashboard.
        model = Dashboard
        # Permite nome, descrição e vínculo com colaboradores.
        fields = ['nome', 'descricao', 'colaboradores']


# Define os dados necessários para registrar uma exportação.
class ExportarRelatorioForm(forms.ModelForm):
    # Configura os campos do registro de exportação.
    class Meta:
        # Salva os dados no modelo que registra relatórios exportados.
        model = ExportarRelatorio
        # Registra quem exporta e o formato escolhido.
        fields = ['colaborador', 'formato']


# Define os campos para registrar uma taxa salarial por área.
class TaxaSalarialPorDepartamentoForm(forms.ModelForm):
    # Configura a ligação entre campos e modelo.
    class Meta:
        # Salva os dados no modelo de taxas departamentais.
        model = TaxaSalarialPorDepartamento
        # Solicita o departamento e sua taxa salarial.
        fields = ['departamento', 'taxa_salarial']