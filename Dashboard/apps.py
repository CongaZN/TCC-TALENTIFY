# Importa a classe base usada para configurar aplicativos Django.
from django.apps import AppConfig


# Define como o Django identifica este aplicativo.
class DashboardConfig(AppConfig):
    # Usa o nome da pasta do app para localizar seus módulos.
    name = 'Dashboard'
