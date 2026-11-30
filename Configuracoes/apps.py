# Importa a classe base para configurar aplicativos Django.
from django.apps import AppConfig


# Define configurações necessárias para carregar este app.
class ConfiguracoesConfig(AppConfig):
    # Usa o nome da pasta do app para localizar seus módulos.
    name = 'Configuracoes'

    # Importa sinais quando o Django termina de carregar o aplicativo.
    def ready(self):
        from . import signals  # O import registra os receptores de criação de usuário.
