from django.test import TestCase
from django.urls import reverse

from Perfil.forms import PerfilForm
from Perfil.models import Perfil
from tcc.testutils import AuthenticatedClientMixin


class PerfilViewsTests(AuthenticatedClientMixin, TestCase):
    def test_profile_form_rejects_letters_in_phone_number(self):
        form = PerfilForm(data={
            'nome': 'Ana Silva',
            'email': 'ana@example.com',
            'telefone': 'telefone123',
            'endereco': '',
        })

        self.assertFalse(form.is_valid())
        self.assertIn('telefone', form.errors)

    def test_profile_page_displays_authenticated_account(self):
        response = self.client.get(reverse('perfil:index'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['usuario'], self.test_user)
        self.assertIsNone(response.context['perfil'])

    def test_profile_edit_saves_display_name_and_bio_without_changing_login_session(self):
        response = self.client.post(
            reverse('perfil:editar'),
            {'nome': 'Ana Silva', 'bio': 'Desenvolvedora de software.'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                'nome': 'Ana Silva',
                'bio': 'Desenvolvedora de software.',
                'foto_url': '',
                'iniciais': 'AS',
            },
        )
        self.assertEqual(self.client.session['usuario_nome'], self.test_user.username)

        profile = Perfil.objects.get(email=self.test_user.email)
        self.assertEqual(profile.nome, 'Ana Silva')
        self.assertEqual(profile.bio, 'Desenvolvedora de software.')

        next_response = self.client.get(reverse('perfil:index'))
        self.assertEqual(next_response.status_code, 200)
        self.assertEqual(next_response.context['usuario'], self.test_user)

    def test_profile_edit_rejects_non_post_requests(self):
        response = self.client.get(reverse('perfil:editar'))

        self.assertEqual(response.status_code, 405)

    def test_profile_edit_redirects_when_session_user_is_invalid(self):
        session = self.client.session
        session['usuario_nome'] = 'missing-user'
        session.save()

        response = self.client.post(
            reverse('perfil:editar'),
            {'nome': 'Ana Silva'},
        )

        self.assertRedirects(response, reverse('login'), fetch_redirect_response=False)
        self.assertFalse(Perfil.objects.exists())
