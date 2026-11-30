# Disponibiliza a aplicação Django para servidores que usam ASGI.
"""
ASGI config for tcc project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.0/howto/deployment/asgi/
"""

# Lê variáveis de ambiente para escolher a configuração do projeto.
import os

# Cria a aplicação ASGI a partir das configurações Django.
from django.core.asgi import get_asgi_application

# Define o módulo de configuração caso o ambiente ainda não o tenha feito.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tcc.settings')

# Expõe o callable que o servidor ASGI procura ao iniciar.
application = get_asgi_application()
