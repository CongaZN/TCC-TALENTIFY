# Substitui o serviço externo para deixar o resultado previsível e sem rede.
from unittest.mock import patch

# Usa a base de testes do Django para validar a view JSON com a sessão autenticada.
from django.test import TestCase, override_settings
# Resolve a rota pelo nome para não fixar o caminho no teste.
from django.urls import reverse
from tcc.testutils import AuthenticatedClientMixin


# Agrupa os cenários do endpoint de sugestão salarial.
class SalarySuggestionViewTests(AuthenticatedClientMixin, TestCase):
    # Configura chave e resposta simulada para testar o caminho de sucesso.
    @override_settings(GROQ_API_KEY='test-key')
    @patch('Cargos_Salarios.views.sugerir_salarios')
    def test_suggests_base_and_market_salary(self, suggest_salaries):
        # Define valores controlados que a view deverá devolver ao cliente.
        suggest_salaries.return_value = {
            'salario_base': 7200.0,
            'salario_mercado': 7600.0,
            'descricao': 'Planeja e executa projetos de desenvolvimento de software.',
        }

        # Envia dados válidos para o endpoint JSON.
        response = self.client.post(
            reverse('cargo_salario:salary_suggestion'),
            {
                'nome': 'Engenheiro de Software',
                'nivel': 'Técnico (Y2)',
                'descricao': 'Desenvolvimento de sistemas web.',
            },
        )

        # Confirma que o pedido foi aceito.
        self.assertEqual(response.status_code, 200)
        # Confirma que a view devolveu a mesma sugestão produzida pelo mock.
        self.assertEqual(response.json(), suggest_salaries.return_value)
        # Garante que nome, nível e descrição foram encaminhados sem alteração.
        suggest_salaries.assert_called_once_with(
            'Engenheiro de Software',
            'Técnico (Y2)',
            'Desenvolvimento de sistemas web.',
        )

    # Confirma que a view rejeita nome vazio antes de chamar o serviço.
    def test_rejects_empty_job_name(self):
        # Envia espaços para exercitar a validação de conteúdo vazio.
        response = self.client.post(
            reverse('cargo_salario:salary_suggestion'),
            {'nome': '   '},
        )

        # Um pedido inválido recebe status de erro de cliente.
        self.assertEqual(response.status_code, 400)
        # A resposta estruturada inclui um campo que explica a falha.
        self.assertIn('error', response.json())

    # Confirma que o endpoint informa configuração ausente sem chamar o provedor.
    @override_settings(GROQ_API_KEY='')
    def test_reports_missing_ai_configuration(self):
        # Envia um nome válido com a chave temporariamente vazia.
        response = self.client.post(
            reverse('cargo_salario:salary_suggestion'),
            {'nome': 'Analista de Dados'},
        )

        # Status 503 comunica que o serviço está indisponível por configuração.
        self.assertEqual(response.status_code, 503)
        # A mensagem indica qual variável precisa ser configurada.
        self.assertIn('GROQ_API_KEY', response.json()['error'])
        self.assertEqual(response.status_code, 503)
        self.assertIn('GROQ_API_KEY', response.json()['error'])
