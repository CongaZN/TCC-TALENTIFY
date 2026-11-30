# Cria senhas no mesmo formato protegido usado pelo Django em produção.
from django.contrib.auth.hashers import make_password

# Usa o modelo de cadastro que os testes autenticam pela sessão customizada.
from login.models import CadastrarUsuario


# Reaproveita a criação de conta e sessão nos testes de views protegidas.
class AuthenticatedClientMixin:
    # Prepara usuário e cliente antes de cada teste que usa este mixin.
    def setUp(self):
        super().setUp()
        # Cria uma conta de teste com senha armazenada de forma segura.
        self.test_user = CadastrarUsuario.objects.create(
            username='test-user',
            password=make_password('Test-only-password-123!'),
            email='test-user@example.com',
        )
        # Abre a sessão associada ao cliente Django.
        session = self.client.session
        # Preenche os dados que o middleware e as views esperam encontrar.
        session['usuario_id'] = self.test_user.pk
        session['usuario_nome'] = self.test_user.username
        session['usuario_tipo'] = 'cadastrarusuario'
        session.save()
