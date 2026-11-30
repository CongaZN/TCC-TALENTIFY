# Importa a classe base para configurar aplicativos Django.
from django.apps import AppConfig


# Informa ao Django como identificar este aplicativo.
class CargosSalariosConfig(AppConfig):
    # Usa o nome da pasta do app para localizar seus módulos.
    name = 'Cargos_Salarios'
