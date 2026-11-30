# Importa a classe base que configura aplicativos no Django.
from django.apps import AppConfig


# Informa ao Django qual aplicativo deve ser carregado.
class DesempenhoConfig(AppConfig):
    # Usa o nome da pasta do app para localizar seus módulos.
    name = 'Desempenho'
