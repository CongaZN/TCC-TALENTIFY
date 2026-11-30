# Importa a classe base que configura aplicativos registrados no Django.
from django.apps import AppConfig


# Informa ao Django qual aplicativo deve ser carregado.
class RecrutamentoConfig(AppConfig):
    # Usa o nome da pasta do app para localizar seus módulos.
    name = 'Recrutamento'
