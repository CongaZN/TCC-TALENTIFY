# Importa as ferramentas do Django para descrever e guardar dados no banco.
from django.db import models

# Guarda uma conta criada pelo sistema de login original.
class login(models.Model):
    # O nome identifica a conta e não pode se repetir.
    username = models.CharField(max_length=150, unique=True)
    # A senha fica em texto limitado; as views salvam a versão protegida dela.
    password = models.CharField(max_length=128)
    # O e-mail precisa ter formato válido e ser único para encontrar a conta.
    email = models.EmailField(unique=True)
    # Permite bloquear a conta sem apagar seus dados.
    is_active = models.BooleanField(default=True)
    # O banco preenche a data uma única vez, quando cria o registro.
    date_joined = models.DateTimeField(auto_now_add=True)

    # Mostra o nome da conta em telas e ferramentas administrativas do Django.
    def __str__(self):
        return self.username
    
# Guarda contas registradas pelo formulário de cadastro.
class CadastrarUsuario(models.Model):
    # O nome identifica a conta e não pode se repetir.
    username = models.CharField(max_length=150, unique=True)
    # A senha fica em texto limitado; o cadastro deve salvá-la protegida.
    password = models.CharField(max_length=128)
    # O e-mail precisa ter formato válido e ser único para encontrar a conta.
    email = models.EmailField(unique=True)
    # Permite desativar a conta mantendo seu histórico.
    is_active = models.BooleanField(default=True)
    # O banco registra automaticamente quando a conta foi criada.
    date_joined = models.DateTimeField(auto_now_add=True)

    # Usa o nome como representação legível da conta.
    def __str__(self):
        return self.username