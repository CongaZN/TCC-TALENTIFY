# Lê a classe de usuário configurada pelo projeto Django.
from django.conf import settings
# Importa tipos de campo usados para guardar configurações.
from django.db import models

# Guarda uma preferência compartilhada representada por chave e valor.
class Configuracao(models.Model):
    # Identifica unicamente o nome da configuração.
    chave = models.CharField(max_length=100, unique=True)
    # Guarda o valor textual para permitir preferências de tipos diferentes.
    valor = models.CharField(max_length=255)

    # Mostra chave e valor ao identificar a configuração no admin.
    def __str__(self):
        return f"{self.chave}: {self.valor}"


# Guarda preferências individuais ligadas a uma única conta.
class ConfiguracaoUsuario(models.Model):
    # Define opções de tamanho de fonte compreendidas pela interface.
    class TamanhoFonte(models.TextChoices):
        # Opção de fonte compacta.
        PEQUENO = 'P', 'Pequeno'
        # Opção de fonte padrão.
        MEDIO = 'M', 'Médio'
        # Opção de fonte ampliada.
        GRANDE = 'G', 'Grande'

    # Garante um único conjunto de preferências por conta e acompanha o modelo de usuário configurado.
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='configuracao_usuario',
    )
    # Guarda se a pessoa prefere a paleta escura.
    modo_escuro = models.BooleanField(default=False)
    # Guarda se a pessoa precisa de contraste visual reforçado.
    modo_contraste = models.BooleanField(default=False)
    # Armazena uma das opções definidas em TamanhoFonte.
    tamanho_fonte = models.CharField(
        max_length=1,
        choices=TamanhoFonte.choices,
        default=TamanhoFonte.MEDIO,
    )
    # Define se a conta quer receber avisos do sistema.
    receber_notificacoes = models.BooleanField(default=True)
    # Controla se os dados do perfil podem ser exibidos publicamente.
    exibir_dados = models.BooleanField(default=False)

    # Identifica o conjunto de preferências pela conta proprietária.
    def __str__(self):
        return f'Configurações de {self.usuario}'