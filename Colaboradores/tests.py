from datetime import date
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from Cargos_Salarios.models import Cargo, Salario
from tcc.testutils import AuthenticatedClientMixin
from .models import Colaborador


class ColaboradorViewsTests(AuthenticatedClientMixin, TestCase):
    def setUp(self):
        super().setUp()
        self.cargo = Cargo.objects.create(
            nome='Analista de Dados',
            descricao='Analisa indicadores e dados.',
            salario_base=Decimal('5000.00'),
        )

    def colaborador_data(self, **overrides):
        data = {
            'nome': 'Ana Silva',
            'cpf': '12345678901',
            'email': 'ana@example.com',
            'data_admissao': '2024-01-15',
            'data_nascimento': '1990-06-20',
            'telefone': '11999999999',
            'status': '1',
            'cargo': str(self.cargo.pk),
            'salario': '',
        }
        data.update(overrides)
        return data

    def criar_colaborador(self, **overrides):
        return Colaborador.objects.create(
            nome=overrides.get('nome', 'Ana Silva'),
            cpf=overrides.get('cpf', '12345678901'),
            email=overrides.get('email', 'ana@example.com'),
            data_admissao=date(2024, 1, 15),
            data_nascimento=date(1990, 6, 20),
            telefone='11999999999',
            cargo=self.cargo,
            salario=Salario.objects.create(
                valor=self.cargo.salario_base,
                data_inicio=date(2024, 1, 1),
            ),
        )

    def test_index_shows_employee_counts_and_empty_state(self):
        response = self.client.get(reverse('colaboradores:index'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_colaboradores'], 0)
        self.assertEqual(response.context['colaboradores_ativos'], 0)
        self.assertEqual(response.context['colaboradores_inativos'], 0)

    def test_create_saves_employee_with_current_salary_for_selected_job(self):
        response = self.client.post(
            reverse('colaboradores:colaborador_create'),
            self.colaborador_data(),
        )

        self.assertRedirects(response, reverse('colaboradores:index'))
        colaborador = Colaborador.objects.get(cpf='12345678901')
        self.assertEqual(colaborador.cargo, self.cargo)
        self.assertEqual(colaborador.salario.valor, self.cargo.salario_base)
        self.assertTrue(colaborador.status)

    def test_create_rejects_duplicate_email(self):
        self.criar_colaborador()

        response = self.client.post(
            reverse('colaboradores:colaborador_create'),
            self.colaborador_data(cpf='12345678902'),
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'email')
        self.assertEqual(Colaborador.objects.count(), 1)

    def test_create_rejects_letters_in_phone_number(self):
        response = self.client.post(
            reverse('colaboradores:colaborador_create'),
            self.colaborador_data(telefone='11ABCD99999999'),
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn('telefone', response.context['form'].errors)
        self.assertFalse(Colaborador.objects.exists())

    def test_search_matches_employee_name_and_job_title(self):
        employee = self.criar_colaborador()
        other_cargo = Cargo.objects.create(
            nome='Designer',
            descricao='Cria interfaces.',
            salario_base=Decimal('4500.00'),
        )
        Colaborador.objects.create(
            nome='Bruno Souza',
            cpf='12345678902',
            email='bruno@example.com',
            data_admissao=date(2023, 5, 1),
            data_nascimento=date(1992, 8, 12),
            telefone='11888888888',
            cargo=other_cargo,
            salario=Salario.objects.create(
                valor=other_cargo.salario_base,
                data_inicio=date(2023, 1, 1),
            ),
        )

        by_name = self.client.get(reverse('colaboradores:index'), {'q': 'Ana'})
        by_job = self.client.get(reverse('colaboradores:index'), {'q': 'Designer'})

        self.assertEqual(list(by_name.context['colaboradores']), [employee])
        self.assertEqual(
            [colaborador.nome for colaborador in by_job.context['colaboradores']],
            ['Bruno Souza'],
        )

    def test_update_changes_employee_status(self):
        employee = self.criar_colaborador()

        response = self.client.post(
            reverse('colaboradores:colaborador_update', args=[employee.pk]),
            self.colaborador_data(status='0', nome='Ana Silva Atualizada'),
        )

        self.assertRedirects(response, reverse('colaboradores:index'))
        employee.refresh_from_db()
        self.assertEqual(employee.nome, 'Ana Silva Atualizada')
        self.assertFalse(employee.status)

    def test_delete_requires_post_confirmation(self):
        employee = self.criar_colaborador()
        url = reverse('colaboradores:colaborador_delete', args=[employee.pk])

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertTrue(Colaborador.objects.filter(pk=employee.pk).exists())

        response = self.client.post(url)

        self.assertRedirects(response, reverse('colaboradores:index'))
        self.assertFalse(Colaborador.objects.filter(pk=employee.pk).exists())
