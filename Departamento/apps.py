# Importa a classe base que descreve aplicativos instalados no Django.
from django.apps import AppConfig


# Define configurações usadas quando o Django carrega o app.
class DepartamentoConfig(AppConfig):
    # Usa chaves numéricas grandes como padrão para novos modelos.
    default_auto_field = 'django.db.models.BigAutoField'
    # Identifica o app pelo nome da pasta Python.
    name = 'Departamento'