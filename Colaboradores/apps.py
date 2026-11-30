# Importa a classe base que configura aplicativos do Django.
from django.apps import AppConfig


# Define como o Django identifica este aplicativo.
class ColaboradoresConfig(AppConfig):
    # Usa o nome da pasta do app para localizar seus módulos.
    name = 'Colaboradores'
