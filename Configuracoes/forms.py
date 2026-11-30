# Importa campos e widgets para criar formulários do Django.
from django import forms
# Importa os modelos persistidos por estes formulários.
from Configuracoes.models import Configuracao, ConfiguracaoUsuario

# Define os campos para editar uma configuração global.
class ConfiguracaoForm(forms.ModelForm):
    # Informa ao Django como criar os campos do formulário.
    class Meta:
        # Salva os dados no modelo de chave e valor global.
        model = Configuracao
        # Permite editar a identificação e o valor da preferência.
        fields = ['chave', 'valor']


# Define as preferências que pertencem a uma conta específica.
class ConfiguracaoUsuarioForm(forms.ModelForm):
    # Configura campos, rótulos e controles do formulário pessoal.
    class Meta:
        # Persiste as opções no registro de preferências do usuário.
        model = ConfiguracaoUsuario
        # Limita os campos às opções configuráveis pela pessoa.
        fields = [
            'modo_escuro',
            'modo_contraste',
            'tamanho_fonte',
            'receber_notificacoes',
            'exibir_dados',
        ]
        # Usa nomes legíveis em vez dos nomes internos dos campos.
        labels = {
            'modo_escuro': 'Modo escuro',
            'modo_contraste': 'Modo de alto contraste',
            'tamanho_fonte': 'Tamanho da fonte',
            'receber_notificacoes': 'Receber notificações',
            'exibir_dados': 'Exibir dados publicamente',
        }
        # Escolhe checkbox para opções liga/desliga e rádio para tamanho de fonte.
        widgets = {
            'modo_escuro': forms.CheckboxInput(),
            'modo_contraste': forms.CheckboxInput(),
            'tamanho_fonte': forms.RadioSelect(),
            'receber_notificacoes': forms.CheckboxInput(),
            'exibir_dados': forms.CheckboxInput(),
        }