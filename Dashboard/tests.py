# Obtém o token CSRF necessário para simular formulários protegidos.
from django.middleware.csrf import get_token
# Fornece cliente, fábrica de requisições e banco isolado para os testes.
from django.test import Client, RequestFactory, TestCase
# Resolve os nomes das rotas sem fixar os caminhos no teste.
from django.urls import reverse

# Importa o registro persistido quando uma conta envia presença.
from Dashboard.models import AdministradorPresenca
# Reaproveita a configuração autenticada usada pelos testes do projeto.
from tcc.testutils import AuthenticatedClientMixin


# Agrupa os testes de proteção CSRF dos endpoints de presença.
class PresenceEndpointCsrfTests(AuthenticatedClientMixin, TestCase):
	# Cria um cliente autenticado que exige token CSRF em cada POST.
    def authenticated_csrf_client(self):
        # Habilita a verificação que o cliente de teste normalmente desativa.
        client = Client(enforce_csrf_checks=True)
        # Abre a sessão usada pelo cliente.
        session = client.session
        # Identifica a conta e seu tipo para as views de presença.
        session['usuario_id'] = self.test_user.pk
        session['usuario_nome'] = self.test_user.username
        session['usuario_tipo'] = 'cadastrarusuario'
        session.save()
        # Devolve o cliente pronto para enviar requisições autenticadas.
        return client

    # Confirma que POSTs sem token são recusados pelos dois endpoints.
    def test_presence_post_endpoints_reject_missing_csrf_token(self):
        # Usa o cliente autenticado com validação CSRF ativa.
        client = self.authenticated_csrf_client()

        # Percorre heartbeat e desconexão para aplicar a mesma expectativa aos dois.
        for endpoint in ('presence_heartbeat', 'presence_disconnect'):
            # Envia POST sem cookie nem cabeçalho CSRF.
            response = client.post(reverse(endpoint), {'tab_id': 'test-tab'})
            # O Django deve bloquear a requisição antes da view alterar dados.
            self.assertEqual(response.status_code, 403)

    # Confirma que token válido cria e depois remove o sinal de presença.
    def test_heartbeat_and_disconnect_update_presence_with_valid_csrf_token(self):
        # Prepara um cliente autenticado com verificações CSRF ativas.
        client = self.authenticated_csrf_client()
        # Cria uma requisição de teste para obter cookie e token válidos.
        csrf_request = RequestFactory().get('/')
        csrf_token = get_token(csrf_request)
        client.cookies['csrftoken'] = csrf_request.META['CSRF_COOKIE']
        headers = {'HTTP_X_CSRFTOKEN': csrf_token}

        # Registra que a aba identificada continua aberta.
        heartbeat = client.post(
            reverse('presence_heartbeat'),
            {'tab_id': 'test-tab'},
            **headers,
        )

        # Confirma que a view aceitou o sinal.
        self.assertEqual(heartbeat.status_code, 200)
        # Confirma que a resposta lista a conta como online.
        self.assertIn(self.test_user.username, heartbeat.json()['online'])
        # Confirma que o sinal foi gravado no banco.
        self.assertTrue(
            AdministradorPresenca.objects.filter(
                usuario_nome=self.test_user.username,
            ).exists()
        )

        # Envia o encerramento do sinal para a mesma aba.
        disconnect = client.post(
            reverse('presence_disconnect'),
            {'tab_id': 'test-tab'},
            **headers,
        )

        # Confirma que a desconexão foi aceita.
        self.assertEqual(disconnect.status_code, 200)
        # Confirma que a conta deixou de aparecer na lista online.
        self.assertNotIn(self.test_user.username, disconnect.json()['online'])
        # Confirma que o registro de presença foi removido.
        self.assertFalse(
            AdministradorPresenca.objects.filter(
                usuario_nome=self.test_user.username,
            ).exists()
        )
