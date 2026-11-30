#!/usr/bin/env python
# Permite executar este arquivo diretamente com um interpretador Python encontrado no ambiente.
"""Django's command-line utility for administrative tasks."""
# Lê e define variáveis do processo atual.
import os
# Fornece argumentos passados pelo terminal para o comando do Django.
import sys


# Prepara o ambiente e encaminha argumentos ao executor de comandos do Django.
def main():
    """Prepara a configuração e executa o comando administrativo solicitado."""
    # Informa ao Django qual módulo contém as configurações do projeto.
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tcc.settings')
    # Trata a ausência do Django com uma orientação mais clara para o terminal.
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    # Entrega ao Django o comando e os argumentos recebidos pelo processo.
    execute_from_command_line(sys.argv)


# Executa main somente quando este arquivo é chamado diretamente.
if __name__ == '__main__':
    main()
