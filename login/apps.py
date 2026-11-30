# Importa a classe usada para configurar como o Django reconhece um aplicativo.
from django.apps import AppConfig


# Informa ao Django qual nome de aplicativo deve ser carregado.
class TcczinhoConfig(AppConfig):
    # Usa o nome da pasta do app para localizar modelos e configurações.
    name = 'login'
