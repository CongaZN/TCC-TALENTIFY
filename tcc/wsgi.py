"""
WSGI config for tcc project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.0/howto/deployment/wsgi/
"""

import os

# Cria a aplicação WSGI para servidores síncronos compatíveis.
# `django` é uma dependência do ambiente de execução; o warning abaixo é
# um falso positivo do analisador quando a instalação do projeto ainda não
# foi resolvida no ambiente do editor.
from django.core.wsgi import get_wsgi_application  # type: ignore[reportMissingModuleSource]

# Define o módulo de configuração caso o servidor ainda não o tenha informado.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tcc.settings')

# Expõe a aplicação que o servidor WSGI importa.
application = get_wsgi_application()
