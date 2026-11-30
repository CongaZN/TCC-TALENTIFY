# Importa a estrutura do Django que prepara banco e cliente de teste.
from django.test import TestCase, override_settings
# Permite montar URLs pelos nomes registrados no app.
from django.urls import reverse
# Permite substituir a chamada externa de IA por uma função controlada no teste.
from unittest.mock import patch

# Importa o modelo usado para criar e consultar departamentos de teste.
from .models import Departamento
from tcc.testutils import AuthenticatedClientMixin


# Agrupa os testes relacionados ao cadastro de departamentos.
class DepartamentoTests(AuthenticatedClientMixin, TestCase):
    # Confere que a página inicial responde e usa o template esperado.
    def test_pagina_departamentos(self):
        # Faz uma requisição GET usando o nome da rota para não fixar o caminho.
        response = self.client.get(reverse('departamento:pagina'))

        # Confirma que a página foi exibida sem erro.
        self.assertEqual(response.status_code, 200)
        # Confirma qual template gerou a resposta.
        self.assertTemplateUsed(response, 'Departamento/main.html')
        # Confirma que a contagem inicial aparece zerada quando não há registros.
        self.assertContains(response, 'id="department-total">0</strong>')

    # Garante que a contagem da tela acompanha os registros guardados no banco.
    def test_pagina_exibe_numero_atualizado_de_departamentos(self):
        # Cria um primeiro registro para contar.
        Departamento.objects.create(nome='Tecnologia', descricao='Sistemas e infraestrutura')
        # Cria um segundo registro para verificar plural e total.
        Departamento.objects.create(nome='Recursos Humanos', descricao='Pessoas')

        # Abre a página depois de preparar os dados.
        response = self.client.get(reverse('departamento:pagina'))

        # Confirma que o contador numérico reflete os dois itens.
        self.assertContains(response, 'id="department-total">2</strong>')
        # Confirma que a interface também mostra o resumo em texto.
        self.assertContains(response, '2 no total')

    # Confirma que o formulário para novo departamento tem uma página própria.
    def test_pagina_novo_departamento(self):
        # Abre a rota do formulário sem enviar dados.
        response = self.client.get(reverse('departamento:novo_departamento'))

        # Verifica que a abertura foi bem-sucedida.
        self.assertEqual(response.status_code, 200)
        # Verifica que a página usa o template de novo departamento.
        self.assertTemplateUsed(response, 'Departamento/novo.html')

    # Confirma que a tela de edição mostra os dados do registro escolhido.
    def test_pagina_editar_departamento(self):
        # Prepara um departamento que possa ser carregado pela rota.
        departamento = Departamento.objects.create(nome='Tecnologia', descricao='Sistemas')

        # Abre o formulário de edição pelo identificador do registro.
        response = self.client.get(reverse('departamento:editar', args=[departamento.pk]))

        # Confirma que o formulário foi exibido.
        self.assertEqual(response.status_code, 200)
        # Confirma o template usado para a edição.
        self.assertTemplateUsed(response, 'Departamento/editar.html')
        # Confirma que o campo de nome veio preenchido.
        self.assertContains(response, 'value="Tecnologia"')
        # Confirma que a descrição atual também aparece.
        self.assertContains(response, 'Sistemas')

    # Verifica que um POST tradicional altera o registro e volta à listagem.
    def test_editar_departamento_pela_pagina(self):
        # Cria o registro que será modificado.
        departamento = Departamento.objects.create(nome='Tecnologia', descricao='Sistemas')

        # Envia novos valores para a rota de edição.
        response = self.client.post(
            reverse('departamento:editar', args=[departamento.pk]),
            {'nome': 'Engenharia', 'descricao': 'Infraestrutura'},
        )

        # Confirma o redirecionamento para a lista após salvar.
        self.assertRedirects(response, reverse('departamento:pagina'))
        # Recarrega o objeto para ler o que ficou gravado no banco.
        departamento.refresh_from_db()
        # Confirma que o nome enviado foi persistido.
        self.assertEqual(departamento.nome, 'Engenharia')
        # Confirma que a descrição enviada foi persistida.
        self.assertEqual(departamento.descricao, 'Infraestrutura')

    # Confirma que o formulário da nova página cria o registro e retorna à lista.
    def test_criar_departamento_pela_nova_pagina(self):
        # Envia dados válidos para o formulário tradicional.
        response = self.client.post(
            reverse('departamento:novo_departamento'),
            {'nome': 'Tecnologia', 'descricao': 'Sistemas e infraestrutura'},
        )

        # Confirma o redirecionamento esperado depois da criação.
        self.assertRedirects(response, reverse('departamento:pagina'))
        # Confirma que o novo nome realmente foi salvo no banco.
        self.assertTrue(Departamento.objects.filter(nome='Tecnologia').exists())

    # Verifica se a rota JSON inclui os departamentos já cadastrados.
    def test_listar_departamentos(self):
        # Cria um departamento que deverá aparecer na resposta.
        Departamento.objects.create(nome='Tecnologia', descricao='Equipe de tecnologia')

        # Faz uma requisição à rota que lista dados em JSON.
        response = self.client.get(reverse('departamento:listar'))

        # Confirma que a consulta foi respondida com sucesso.
        self.assertEqual(response.status_code, 200)
        # Confirma que o primeiro item contém o nome criado.
        self.assertEqual(response.json()['departamentos'][0]['nome'], 'Tecnologia')

    # Verifica que a rota JSON cria um departamento válido.
    def test_criar_departamento(self):
        # Envia nome e descrição para a rota de criação.
        response = self.client.post(
            reverse('departamento:criar'),
            {'nome': 'Financeiro', 'descricao': 'Equipe financeira'},
        )

        # Status 201 indica que um recurso novo foi criado.
        self.assertEqual(response.status_code, 201)
        # Confirma que o banco contém o registro solicitado.
        self.assertTrue(Departamento.objects.filter(nome='Financeiro').exists())

    # Garante que a rota recuse criação sem o nome obrigatório.
    def test_criar_departamento_sem_nome(self):
        # Envia somente descrição para exercitar a validação do nome.
        response = self.client.post(reverse('departamento:criar'), {'descricao': 'Sem nome'})

        # Status 400 indica que os dados enviados são inválidos.
        self.assertEqual(response.status_code, 400)
        # Confirma que a validação evitou criar qualquer registro.
        self.assertEqual(Departamento.objects.count(), 0)

    # Confirma o contrato da sugestão sem chamar a API externa de verdade.
    @override_settings(GROQ_API_KEY='test-key')
    @patch('Departamento.views.gerar_descricao_departamento')
    def test_sugerir_descricao_departamento(self, gerar_descricao):
        # Define uma resposta previsível para a função substituta.
        gerar_descricao.return_value = 'Cuida da infraestrutura tecnológica da empresa.'

        # Envia um nome e aciona a rota que solicita a descrição.
        response = self.client.post(
            reverse('departamento:gerar_descricao'),
            {'nome': 'Tecnologia'},
        )

        # Confirma que a sugestão foi entregue sem erro.
        self.assertEqual(response.status_code, 200)
        # Confirma que o JSON contém exatamente o texto preparado no mock.
        self.assertEqual(
            response.json()['descricao'],
            'Cuida da infraestrutura tecnológica da empresa.',
        )
        # Garante que o serviço recebeu o nome já validado.
        gerar_descricao.assert_called_once_with('Tecnologia')

    # Verifica atualização AJAX e exclusão para o mesmo registro.
    def test_editar_e_excluir_departamento(self):
        # Cria o departamento que será atualizado e removido.
        departamento = Departamento.objects.create(nome='RH', descricao='Recursos humanos')

        # Envia a atualização com cabeçalho que identifica o pedido como AJAX.
        response_edicao = self.client.post(
            reverse('departamento:editar', args=[departamento.pk]),
            {'nome': 'Pessoas'},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        # Envia POST para a rota de exclusão do mesmo registro.
        response_exclusao = self.client.post(
            reverse('departamento:excluir', args=[departamento.pk]),
        )

        # Confirma que a edição AJAX foi respondida com sucesso.
        self.assertEqual(response_edicao.status_code, 200)
        # Confirma que a resposta JSON contém o novo nome.
        self.assertEqual(response_edicao.json()['nome'], 'Pessoas')
        # Status 204 indica que a exclusão ocorreu sem corpo de resposta.
        self.assertEqual(response_exclusao.status_code, 204)
        # Confirma que o registro não existe mais no banco.
        self.assertFalse(Departamento.objects.filter(pk=departamento.pk).exists())