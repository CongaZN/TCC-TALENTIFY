# Importa a base de testes do Django para que casos de teste possam ser escritos neste módulo.
from django.test import TestCase
from django.contrib.auth.hashers import check_password
from django.urls import reverse


from tcc.testutils import AuthenticatedClientMixin


class SessionAuthenticationTests(TestCase):
    def test_dashboard_redirects_to_login_without_session(self):
        response = self.client.get('/Dashboard/')

        self.assertRedirects(response, '/entrar/', fetch_redirect_response=False)

    def test_login_page_remains_public(self):
        response = self.client.get('/entrar/')

        self.assertEqual(response.status_code, 200)

    def test_password_change_page_requires_login(self):
        response = self.client.get(reverse('alterar_senha'))

        self.assertRedirects(response, reverse('login'), fetch_redirect_response=False)


class PasswordChangeTests(AuthenticatedClientMixin, TestCase):
    def test_password_change_requires_current_password(self):
        response = self.client.post(reverse('alterar_senha'), {
            'current_password': 'wrong-password',
            'new_password': 'A-strong-new-password-456!',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'A senha atual está incorreta.')
        self.test_user.refresh_from_db()
        self.assertTrue(check_password('Test-only-password-123!', self.test_user.password))

    def test_password_change_validates_and_saves_new_password(self):
        response = self.client.post(reverse('alterar_senha'), {
            'current_password': 'Test-only-password-123!',
            'new_password': 'A-strong-new-password-456!',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Senha atualizada com sucesso.')
        self.test_user.refresh_from_db()
        self.assertTrue(check_password('A-strong-new-password-456!', self.test_user.password))
