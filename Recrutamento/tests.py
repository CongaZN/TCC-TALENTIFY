# Reúne testes de recrutamento, candidatura e análise assistida de currículos.
# Datas explícitas deixam previsíveis os registros usados na suíte.
from datetime import date
# Valores decimais evitam imprecisão em salários e porcentagens.
from decimal import Decimal
# Cria uma pasta temporária para verificar o armazenamento de PDFs sem usar mídia real.
import tempfile
# Monta objetos simples para testes que precisam de dados falsos controlados.
from types import SimpleNamespace
# Cria mocks para substituir serviços externos e chamadas difíceis de controlar.
from unittest.mock import Mock, patch

# Representa arquivos enviados como se viessem de um formulário.
from django.core.files.uploadedfile import SimpleUploadedFile
# Fornece a base de testes e substituição temporária de configurações.
from django.test import TestCase, override_settings
# Resolve nomes de rota sem fixar endereços no teste.
from django.urls import reverse

# Importa modelos de cargo necessários para criar vagas e candidatos válidos.
from Cargos_Salarios.models import Cargo, Cargo_Departamento, Departamento
from tcc.testutils import AuthenticatedClientMixin
# Importa formulários de entrada para validar campos aceitos e arquivos.
from .forms import CandidatoForm, RecrutamentoGeralForm
# Importa os registros de vaga e candidato que os testes criam.
from .models import Candidato, RecrutamentoGeral


# Agrupa testes da média de compatibilidade e do ciclo de análise de currículos.
class CandidatoMatchTests(AuthenticatedClientMixin, TestCase):
	# Prepara uma vaga, cargo e candidatos que serão reutilizados nos cenários.
	def setUp(self):
		super().setUp()
		# Cria uma vaga com valores válidos para relatórios e formulários.
		self.vaga = RecrutamentoGeral.objects.create(
			titulo='Desenvolvedor',
			departamento='Tecnologia',
			status='Aberta',
			data_recrutamento=date(2026, 9, 29),
			salario=Decimal('5000.00'),
			numero_candidatos=2,
		)
		# Cria o cargo ligado aos candidatos de teste.
		self.cargo = Cargo.objects.create(
			nome='Desenvolvedor',
			descricao='',
			salario_base=Decimal('5000.00'),
		)
		# Cria dois candidatos com notas distintas para testar o cálculo da média.
		for index, match_ai in enumerate((Decimal('80.00'), Decimal('70.00'))):
			Candidato.objects.create(
				vaga=self.vaga,
				nome=f'Candidato {index}',
				email=f'candidato{index}@example.com',
				telefone='11999999999',
				cargo=self.cargo,
				pretensao_salarial=Decimal('5000.00'),
				match_ai=match_ai,
			)

	# Confirma que a vaga mostra a média dos candidatos e ações de análise.
	def test_job_displays_average_candidate_match(self):
		response = self.client.get(reverse('vagas:index'))

		self.assertEqual(response.context['gerais'][0].media_match, Decimal('75'))
		self.assertContains(response, '75%')
		self.assertContains(response, 'Analisar currículo com IA')
		self.assertContains(response, 'Ver análise do currículo')
		self.assertContains(response, 'candidate-analysis-modal')

	# Garante que o modal usa a pontuação salva, em vez de um valor inventado.
	def test_candidate_modal_uses_saved_ai_match(self):
		response = self.client.get(reverse('vagas:index'))

		self.assertContains(response, 'data-match="80.00"')
		self.assertContains(response, 'candidate.dataset.match')
		self.assertNotContains(response, '84%')

	# Garante que a interface mostra estado vazio sem inventar uma pessoa candidata.
	def test_candidate_modal_shows_empty_state_without_fake_candidate(self):
		Candidato.objects.all().delete()

		response = self.client.get(reverse('vagas:index'))

		self.assertContains(response, 'id="candidate-match-score">0%</span>')
		self.assertContains(response, 'Nenhum candidato foi adicionado a esta vaga.')
		self.assertNotContains(response, 'Matheus Teixeira')

	# Confirma que a análise armazenada é exposta ao navegador como JSON válido.
	def test_candidate_analysis_is_serialized_as_valid_json(self):
		analysis = {
			'match': 88.0,
			'resumo': 'Experiência com Python e Django.',
			'pontos_compativeis': ['Python'],
			'requisitos': [],
			'pontos_para_verificar': [],
		}
		candidato = Candidato.objects.create(
			vaga=self.vaga,
			nome='Candidato com Análise',
			email='analise-json@example.com',
			telefone='11999999999',
			cargo=self.cargo,
			pretensao_salarial=Decimal('5000.00'),
			status_analise='Analisado',
			analise_ia=analysis,
		)

		response = self.client.get(reverse('vagas:index'))

		self.assertEqual(response.context['analises_candidatos'][str(candidato.pk)], analysis)
		self.assertContains(response, 'id="candidate-analyses-data"')
		self.assertContains(response, '"match": 88.0')

	# Confirma que a seleção de vaga informa quantos currículos PDF estão anexados.
	def test_job_selector_shows_count_of_attached_pdf_resumes(self):
		Candidato.objects.create(
			vaga=self.vaga,
			nome='Candidato com PDF',
			email='pdf@example.com',
			telefone='11999999999',
			cargo=self.cargo,
			pretensao_salarial=Decimal('5000.00'),
			curriculo='curriculos/curriculo.pdf',
		)

		response = self.client.get(reverse('vagas:index'))

		self.assertEqual(response.context['gerais'][0].curriculos_disponiveis, 1)
		self.assertContains(response, 'Desenvolvedor (1 currículo PDF)')

	# Confirma que a ação em lote processa os currículos da vaga selecionada.
	def test_ai_analysis_command_processes_resumes_for_selected_job(self):
		candidato = Candidato.objects.create(
			vaga=self.vaga,
			nome='Candidato para Comando IA',
			email='comando-ia@example.com',
			telefone='11999999999',
			cargo=self.cargo,
			pretensao_salarial=Decimal('5000.00'),
			curriculo='curriculos/curriculo.pdf',
		)
		resultado = {
			'match': 85.0,
			'resumo': 'Resumo analisado.',
			'pontos_compativeis': [],
			'requisitos': [],
			'pontos_para_verificar': [],
		}
		with override_settings(GROQ_API_KEY='test-key'), patch('Recrutamento.views.analisar_curriculo', return_value=resultado) as analisar:
			response = self.client.post(reverse('vagas:analisar_ia', args=[self.vaga.pk]))

		self.assertRedirects(response, reverse('vagas:index'))
		analisar.assert_called_once_with(candidato, self.vaga)
		candidato.refresh_from_db()
		self.assertEqual(candidato.status_analise, 'Analisado')

	# Confirma que a ausência de chave impede a análise e mantém o candidato sem análise.
	def test_ai_analysis_reports_missing_api_key(self):
		candidato = Candidato.objects.create(
			vaga=self.vaga,
			nome='Candidato sem Configuracao IA',
			email='sem-configuracao@example.com',
			telefone='11999999999',
			cargo=self.cargo,
			pretensao_salarial=Decimal('5000.00'),
			curriculo='curriculos/curriculo.pdf',
		)
		with override_settings(GROQ_API_KEY=''):
			response = self.client.post(reverse('vagas:analisar_ia', args=[self.vaga.pk]), follow=True)

		self.assertContains(response, 'GROQ_API_KEY')
		candidato.refresh_from_db()
		self.assertEqual(candidato.status_analise, 'Não analisado')

	# Garante que erros do provedor sejam mostrados sem revelar a chave configurada.
	def test_ai_analysis_shows_provider_error_without_api_key(self):
		Candidato.objects.create(
			vaga=self.vaga,
			nome='Candidato com Erro Groq',
			email='erro-groq@example.com',
			telefone='11999999999',
			cargo=self.cargo,
			pretensao_salarial=Decimal('5000.00'),
			curriculo='curriculos/curriculo.pdf',
		)
		with override_settings(GROQ_API_KEY='test-key'), patch(
			'Recrutamento.views.analisar_curriculo',
			side_effect=RuntimeError('Groq 400: invalid request test-key'),
		):
			response = self.client.post(reverse('vagas:analisar_ia', args=[self.vaga.pk]), follow=True)

		self.assertContains(response, 'RuntimeError: Groq 400: invalid request [chave oculta]')
		self.assertNotContains(response, 'test-key')

	# Garante que o formulário exige PDF e não aceita pontuação inserida manualmente.
	def test_candidate_form_requires_pdf_and_does_not_accept_manual_match(self):
		form = CandidatoForm(data={
			'vaga': self.vaga.pk,
			'nome': 'Novo Candidato',
			'email': 'novo@example.com',
			'telefone': '11999999999',
			'pretensao_salarial': '5000.00',
			'match_ai': '87.50',
			'resumo': '',
		}, files={
			'curriculo': SimpleUploadedFile(
				'curriculo.pdf',
				b'%PDF-1.4\nResume\n%%EOF',
				content_type='application/pdf',
			),
		})

		self.assertTrue(form.is_valid(), form.errors)
		self.assertNotIn('match_ai', form.fields)
		self.assertNotIn('resumo', form.fields)
		self.assertIsNone(form.save().match_ai)

	def test_candidate_form_rejects_letters_in_phone_number(self):
		form = CandidatoForm(data={
			'vaga': self.vaga.pk,
			'nome': 'Candidato com Telefone Inválido',
			'email': 'telefone-invalido@example.com',
			'telefone': '11ABC99999999',
			'pretensao_salarial': '5000.00',
		})

		self.assertFalse(form.is_valid())
		self.assertIn('telefone', form.errors)

	# Confirma que o cadastro salva o PDF e persiste a análise retornada pelo mock.
	def test_candidate_create_saves_uploaded_resume_pdf(self):
		pdf_content = b'%PDF-1.4\nResume\n%%EOF'
		analise = {
			'match': 87.5,
			'resumo': 'Experiência alinhada aos requisitos da vaga.',
			'pontos_compativeis': ['Desenvolvimento de software'],
			'requisitos': [],
			'pontos_para_verificar': [],
		}
		with tempfile.TemporaryDirectory() as media_root:
			with override_settings(MEDIA_ROOT=media_root, GROQ_API_KEY='test-key'), patch(
				'Recrutamento.views.analisar_arquivo_curriculo',
				return_value=analise,
			) as analisar:
				response = self.client.post(reverse('vagas:novo_candidato'), {
					'vaga': self.vaga.pk,
					'nome': 'Candidato com Curriculo',
					'email': 'curriculo@example.com',
					'telefone': '11999999999',
					'pretensao_salarial': '5000.00',
					'curriculo': SimpleUploadedFile('curriculo.pdf', pdf_content, content_type='application/pdf'),
				})

				self.assertRedirects(response, reverse('vagas:index'))
				candidato = Candidato.objects.get(email='curriculo@example.com')
				analisar.assert_called_once()
				self.assertEqual(analisar.call_args.args[1], self.vaga)
				self.assertEqual(candidato.match_ai, Decimal('87.5'))
				self.assertEqual(candidato.resumo, analise['resumo'])
				self.assertEqual(candidato.analise_ia, analise)
				self.assertEqual(candidato.status_analise, 'Analisado')
				with candidato.curriculo.open('rb') as arquivo:
					self.assertEqual(arquivo.read(), pdf_content)

	# Confirma que o PDF pode ser analisado antes de concluir os dados do candidato.
	def test_resume_can_be_analyzed_before_candidate_fields_are_completed(self):
		pdf_content = b'%PDF-1.4\nResume\n%%EOF'
		analysis = {
			'match': 91.25,
			'resumo': 'Experiência consistente com a vaga.',
			'pontos_compativeis': ['Experiência relevante'],
			'requisitos': [],
			'pontos_para_verificar': [],
		}
		with tempfile.TemporaryDirectory() as media_root:
			with override_settings(MEDIA_ROOT=media_root, GROQ_API_KEY='test-key'), patch(
				'Recrutamento.views.analisar_arquivo_curriculo',
				return_value=analysis,
			) as analisar:
				analysis_response = self.client.post(
					reverse('vagas:analisar_curriculo_upload'),
					{
						'vaga': self.vaga.pk,
						'curriculo': SimpleUploadedFile(
							'curriculo.pdf',
							pdf_content,
							content_type='application/pdf',
						),
					},
				)

				self.assertEqual(analysis_response.status_code, 200)
				self.assertEqual(analysis_response.json(), {
					'match': 91.25,
					'resumo': analysis['resumo'],
				})

				candidate_response = self.client.post(
					reverse('vagas:novo_candidato'),
					{
						'vaga': self.vaga.pk,
						'nome': 'Candidato analisado',
						'email': 'analisado@example.com',
						'telefone': '11999999999',
						'pretensao_salarial': '5000.00',
						'curriculo': SimpleUploadedFile(
							'curriculo.pdf',
							pdf_content,
							content_type='application/pdf',
						),
					},
				)

		self.assertRedirects(candidate_response, reverse('vagas:index'))
		candidato = Candidato.objects.get(email='analisado@example.com')
		self.assertEqual(candidato.match_ai, Decimal('91.25'))
		self.assertEqual(candidato.analise_ia, analysis)
		analisar.assert_called_once()

	@override_settings(GROQ_API_KEY='test-key')
	def test_resume_analysis_endpoint_requires_vacancy_and_pdf(self):
		response = self.client.post(
			reverse('vagas:analisar_curriculo_upload'),
			{'vaga': self.vaga.pk},
		)

		self.assertEqual(response.status_code, 400)
		self.assertIn('PDF', response.json()['error'])

	@override_settings(GROQ_API_KEY='')
	def test_candidate_creation_reports_missing_ai_configuration_without_saving(self):
		response = self.client.post(reverse('vagas:novo_candidato'), {
			'vaga': self.vaga.pk,
			'nome': 'Candidato sem IA',
			'email': 'sem-ia@example.com',
			'telefone': '11999999999',
			'pretensao_salarial': '5000.00',
			'curriculo': SimpleUploadedFile(
				'curriculo.pdf',
				b'%PDF-1.4\nResume\n%%EOF',
				content_type='application/pdf',
			),
		})

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'configure GROQ_API_KEY')
		self.assertFalse(Candidato.objects.filter(email='sem-ia@example.com').exists())

	def test_ai_service_reads_attached_resume_from_field_storage(self):
		pdf_content = b'%PDF-1.4\nResume\n%%EOF'
		with tempfile.TemporaryDirectory() as media_root:
			with override_settings(MEDIA_ROOT=media_root):
				candidato = Candidato.objects.create(
					vaga=self.vaga,
					nome='Candidato para Analise',
					email='analise@example.com',
					telefone='11999999999',
					cargo=self.cargo,
					pretensao_salarial=Decimal('5000.00'),
					curriculo=SimpleUploadedFile('curriculo.pdf', pdf_content, content_type='application/pdf'),
				)
				client = Mock()
				client.chat.completions.create.return_value = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=(
					'{"match":80.0,"resumo":"Resumo detalhado.","experiencias_relevantes":[],'
					'"competencias_tecnicas":["Python"],"formacao_certificacoes":[],"pontos_compativeis":[], '
					'"requisitos":[],"pontos_para_verificar":[]}'
				)))])
				pagina = SimpleNamespace(extract_text=lambda: 'Experiência com Python e Django.')
				with patch('Recrutamento.ai_service.PdfReader', return_value=SimpleNamespace(pages=[pagina])), patch('Recrutamento.ai_service._client', return_value=client):
					from .ai_service import analisar_curriculo
					resultado = analisar_curriculo(candidato, self.vaga)

				request = client.chat.completions.create.call_args.kwargs
				self.assertEqual(request['model'], 'openai/gpt-oss-120b')
				self.assertEqual(request['response_format'], {'type': 'json_object'})
				self.assertIn('Experiência com Python e Django.', request['messages'][1]['content'])
				self.assertIn('Detalhe experiências, competências técnicas', request['messages'][1]['content'])
				self.assertEqual(resultado['match'], 80.0)
				self.assertEqual(resultado['competencias_tecnicas'], ['Python'])

	def test_ai_service_retries_temporary_groq_503(self):
		with tempfile.TemporaryDirectory() as media_root:
			with override_settings(MEDIA_ROOT=media_root, GROQ_MODEL='openai/gpt-oss-120b'):
				candidato = Candidato.objects.create(
					vaga=self.vaga,
					nome='Candidato com Instabilidade Groq',
					email='retry-groq@example.com',
					telefone='11999999999',
					cargo=self.cargo,
					pretensao_salarial=Decimal('5000.00'),
					curriculo=SimpleUploadedFile('curriculo.pdf', b'%PDF-1.4\n%%EOF', content_type='application/pdf'),
				)
				client = Mock()
				unavailable_error = RuntimeError('Groq temporarily unavailable')
				unavailable_error.status_code = 503
				client.chat.completions.create.side_effect = [
					unavailable_error,
					SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=(
						'{"match":80.0,"resumo":"Resumo detalhado.","experiencias_relevantes":[],'
						'"competencias_tecnicas":[],"formacao_certificacoes":[],"pontos_compativeis":[],'
						'"requisitos":[],"pontos_para_verificar":[]}'
					))) ]),
				]
				pagina = SimpleNamespace(extract_text=lambda: 'Currículo de teste.')
				with patch('Recrutamento.ai_service.PdfReader', return_value=SimpleNamespace(pages=[pagina])), patch('Recrutamento.ai_service._client', return_value=client), patch('Recrutamento.ai_service.time.sleep') as wait:
					from .ai_service import analisar_curriculo
					resultado = analisar_curriculo(candidato, self.vaga)

				self.assertEqual(resultado['match'], 80.0)
				self.assertEqual(client.chat.completions.create.call_count, 2)
				self.assertEqual(client.chat.completions.create.call_args.kwargs['model'], 'openai/gpt-oss-120b')
				wait.assert_called_once_with(1)

	def test_candidate_form_rejects_non_pdf_resume(self):
		form = CandidatoForm(data={
			'vaga': self.vaga.pk,
			'nome': 'Candidato sem PDF',
			'email': 'sem-pdf@example.com',
			'telefone': '11999999999',
			'pretensao_salarial': '5000.00',
			'match_ai': '0',
			'resumo': '',
		}, files={
			'curriculo': SimpleUploadedFile('curriculo.txt', b'not a pdf', content_type='text/plain'),
		})

		self.assertFalse(form.is_valid())
		self.assertIn('curriculo', form.errors)


class VacancyCreationWithCargoTests(AuthenticatedClientMixin, TestCase):
	def setUp(self):
		super().setUp()
		self.department = Departamento.objects.create(
			nome='Tecnologia',
			descricao='Tecnologia e sistemas.',
		)
		self.cargo = Cargo.objects.create(
			nome='Analista de Dados',
			descricao='Analisa dados e desenvolve relatórios.',
			salario_base=Decimal('6000.00'),
			nivel='Técnico (Y2)',
			salario_mercado=Decimal('6500.00'),
		)

	def test_new_vacancy_page_offers_existing_cargo(self):
		response = self.client.get(reverse('vagas:nova_vaga'))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'Cargo de Cargos e Salários')
		self.assertContains(response, 'Analista de Dados')
		self.assertContains(response, 'Gerar vaga com IA')

	def test_vacancy_form_requires_and_links_existing_cargo(self):
		form = RecrutamentoGeralForm(data={
			'cargo': self.cargo.pk,
			'departamento': 'Tecnologia',
			'status': 'Aberta',
			'data_recrutamento': '2026-10-27',
			'salario': '6800.00',
			'numero_candidatos': '0',
			'comentarios': 'Analisar dados e desenvolver indicadores.',
		})

		self.assertTrue(form.is_valid(), form.errors)
		vaga = form.save()
		self.assertEqual(vaga.cargo, self.cargo)
		self.assertEqual(vaga.titulo, self.cargo.nome)
		self.assertEqual(vaga.departamento, self.department.nome)

	def test_department_tab_changes_vacancy_department_options(self):
		create_response = self.client.post(
			reverse('departamento:criar'),
			{'nome': 'Produto', 'descricao': 'Departamento de produto.'},
		)

		self.assertEqual(create_response.status_code, 201)
		vacancy_page = self.client.get(reverse('vagas:nova_vaga'))
		self.assertContains(vacancy_page, 'Tecnologia')
		self.assertContains(vacancy_page, 'Produto')

		vacancy_response = self.client.post(
			reverse('vagas:nova_vaga'),
			{
				'cargo': self.cargo.pk,
				'departamento': 'Produto',
				'status': 'Aberta',
				'data_recrutamento': '2026-11-03',
				'salario': '6000.00',
				'numero_candidatos': '0',
				'comentarios': '',
			},
		)

		self.assertRedirects(vacancy_response, reverse('vagas:index'))
		vaga = RecrutamentoGeral.objects.get(departamento='Produto')
		self.assertEqual(vaga.cargo, self.cargo)

		department_id = create_response.json()['id']
		delete_response = self.client.post(
			reverse('departamento:excluir', args=[department_id]),
		)

		self.assertEqual(delete_response.status_code, 204)
		vacancy_page = self.client.get(reverse('vagas:nova_vaga'))
		self.assertContains(vacancy_page, 'Tecnologia')
		self.assertNotContains(vacancy_page, 'Produto')
		self.assertTrue(RecrutamentoGeral.objects.filter(pk=vaga.pk).exists())

	def test_vacancy_form_rejects_missing_cargo(self):
		form = RecrutamentoGeralForm(data={
			'departamento': 'Tecnologia',
			'status': 'Aberta',
			'data_recrutamento': '2026-10-27',
			'salario': '0',
			'numero_candidatos': '0',
			'comentarios': '',
		})

		self.assertFalse(form.is_valid())
		self.assertIn('cargo', form.errors)

	@override_settings(GROQ_API_KEY='test-key')
	@patch('Recrutamento.views.sugerir_salarios')
	def test_ai_suggests_vacancy_salary_comments_and_linked_department(self, suggest_salaries):
		Cargo_Departamento.objects.create(cargo=self.cargo, departamento=self.department)
		suggest_salaries.return_value = {
			'salario_base': 7200.0,
			'salario_mercado': 7600.0,
			'descricao': 'Analisar dados, criar relatórios e comunicar resultados.',
		}

		response = self.client.post(
			reverse('vagas:sugerir_dados_vaga'),
			{'cargo': self.cargo.pk},
		)

		self.assertEqual(response.status_code, 200)
		self.assertEqual(response.json(), {
			'titulo': self.cargo.nome,
			'salario': 7200.0,
			'comentarios': suggest_salaries.return_value['descricao'],
			'departamentos': ['Tecnologia'],
		})
		suggest_salaries.assert_called_once_with(
			self.cargo.nome,
			self.cargo.nivel,
			'Analisa dados e desenvolve relatórios.\n'
			'Salário-base atual: R$ 6000.00. Salário de mercado cadastrado: 6500.00.',
		)

	def test_ai_vacancy_suggestion_rejects_unknown_cargo(self):
		response = self.client.post(
			reverse('vagas:sugerir_dados_vaga'),
			{'cargo': 999999},
		)

		self.assertEqual(response.status_code, 404)