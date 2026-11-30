# Importa a classe do Django usada para descrever um aplicativo instalado.
from django.apps import AppConfig


# Configura o nome do aplicativo para o carregador do Django.
class PerfilConfig(AppConfig):
    # Usa o nome da pasta do app para localizar seus módulos.
    name = 'Perfil'
