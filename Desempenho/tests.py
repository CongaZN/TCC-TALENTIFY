# Fornece datas fixas para avaliações reprodutíveis.
from datetime import date
# Mantém valores monetários e notas sem imprecisão de ponto flutuante.
from decimal import Decimal

# Importa a estrutura de testes do Django.
from django.test import TestCase
# Resolve caminhos a partir dos nomes das rotas.
from django.urls import reverse

# Reaproveita a configuração de autenticação dos testes do projeto.
from tcc.testutils import AuthenticatedClientMixin
# Importa cargo e salário necessários para colaboradores válidos.
from Cargos_Salarios.models import Cargo, Salario
# Importa o modelo usado para relacionar pessoas e cargos.
from Colaboradores.models import Colaborador
# Importa o modelo que guarda as notas individuais.
from .models import DesempenhoPorColaborador


# Agrupa os testes do gráfico de médias por cargo.
class PerformanceChartCargoTests(AuthenticatedClientMixin, TestCase):
	# Cria um cargo com valores mínimos para os cenários do gráfico.
	def create_cargo(self, nome):
		return Cargo.objects.create(
			nome=nome,
			descricao='',
			salario_base=Decimal('5000.00'),
		)

	# Cria salário e colaborador válidos para associar a avaliações.
	def create_colaborador(self, cargo, cpf):
		salario = Salario.objects.create(
			valor=Decimal('5000.00'),
			data_inicio=date(2026, 1, 1),
		)
		return Colaborador.objects.create(
			nome=f'Colaborador {cpf}',
			cpf=cpf,
			email=f'{cpf}@example.com',
			data_admissao=date(2026, 1, 1),
			data_nascimento=date(1990, 1, 1),
			telefone='11999999999',
			cargo=cargo,
			salario=salario,
		)

	# Confirma que o gráfico inclui cargos atuais e calcula a média de suas notas.
	def test_chart_uses_current_cargos_and_average_performance(self):
		desenvolvedor = self.create_cargo('Desenvolvedor')
		analista = self.create_cargo('Analista de Dados')
		colaborador_a = self.create_colaborador(desenvolvedor, '12345678901')
		colaborador_b = self.create_colaborador(desenvolvedor, '12345678902')
		DesempenhoPorColaborador.objects.create(
			colaborador=colaborador_a,
			data_avaliacao=date(2026, 10, 1),
			pontuacao=Decimal('80.00'),
		)
		DesempenhoPorColaborador.objects.create(
			colaborador=colaborador_b,
			data_avaliacao=date(2026, 10, 1),
			pontuacao=Decimal('60.00'),
		)

		response = self.client.get(reverse('desempenho:index'))

		self.assertEqual(response.context['medias_cargos'], [
			{'id': analista.id, 'cargo': 'Analista de Dados', 'media': None},
			{'id': desenvolvedor.id, 'cargo': 'Desenvolvedor', 'media': 70.0},
		])
		self.assertContains(response, 'Médias por Cargo')
		self.assertContains(response, '"cargo": "Analista de Dados"')
		self.assertContains(response, '"media": 70.0')

	# Garante que cargos apagados deixam de aparecer nos dados do gráfico.
	def test_deleted_cargo_is_removed_from_chart_data(self):
		cargo = self.create_cargo('Cargo removido')
		url = reverse('desempenho:index')

		self.assertEqual(
			self.client.get(url).context['medias_cargos'],
			[{'id': cargo.id, 'cargo': 'Cargo removido', 'media': None}],
		)
		cargo.delete()

		self.assertEqual(self.client.get(url).context['medias_cargos'], [])
