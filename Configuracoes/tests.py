from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from tcc.testutils import AuthenticatedClientMixin
from .models import Configuracao, ConfiguracaoUsuario


class ConfiguracoesViewsTests(AuthenticatedClientMixin, TestCase):
    def setUp(self):
        super().setUp()
        self.settings_user, _ = get_user_model().objects.get_or_create(
            username='test-user',
            defaults={'email': 'test-user@example.com'},
        )

    def test_settings_page_creates_default_user_preferences(self):
        response = self.client.get(reverse('configuracoes:index'))

        self.assertEqual(response.status_code, 200)
        preferences = ConfiguracaoUsuario.objects.get(usuario=self.settings_user)
        self.assertFalse(preferences.modo_escuro)

    def test_settings_form_saves_user_preferences(self):
        response = self.client.post(
            reverse('configuracoes:index'),
            {
                'modo_escuro': 'on',
                'modo_contraste': 'on',
                'tamanho_fonte': 'G',
                'receber_notificacoes': 'on',
                'exibir_dados': 'on',
            },
        )

        self.assertRedirects(response, reverse('configuracoes:index'))
        preferences = ConfiguracaoUsuario.objects.get(usuario=self.settings_user)
        self.assertTrue(preferences.modo_escuro)
        self.assertTrue(preferences.modo_contraste)
        self.assertEqual(preferences.tamanho_fonte, 'G')
        self.assertTrue(preferences.receber_notificacoes)
        self.assertTrue(preferences.exibir_dados)

    def test_settings_form_rejects_unknown_font_size(self):
        response = self.client.post(
            reverse('configuracoes:index'),
            {'tamanho_fonte': 'gigante'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn('form', response.context)
        self.assertIn('tamanho_fonte', response.context['form'].errors)
        preferences = ConfiguracaoUsuario.objects.get(usuario=self.settings_user)
        self.assertNotEqual(preferences.tamanho_fonte, 'gigante')

    def test_global_preference_toggle_changes_boolean_and_rejects_unknown_key(self):
        toggle_url = reverse('configuracoes:preference_toggle')

        response = self.client.post(toggle_url, {'chave': 'modo_escuro'})

        self.assertRedirects(response, reverse('configuracoes:index'))
        setting = Configuracao.objects.get(chave='modo_escuro')
        self.assertEqual(setting.valor, 'true')

        response = self.client.post(toggle_url, {'chave': 'nao_existe'})

        self.assertRedirects(response, reverse('configuracoes:index'))
        self.assertFalse(Configuracao.objects.filter(chave='nao_existe').exists())

    def test_global_configuration_can_be_created_updated_and_deleted(self):
        create_url = reverse('configuracoes:create')
        response = self.client.post(
            create_url,
            {'chave': 'tema_personalizado', 'valor': 'azul'},
        )

        self.assertRedirects(response, reverse('configuracoes:index'))
        setting = Configuracao.objects.get(chave='tema_personalizado')

        response = self.client.post(
            reverse('configuracoes:update', args=[setting.pk]),
            {'chave': 'tema_personalizado', 'valor': 'verde'},
        )

        self.assertRedirects(response, reverse('configuracoes:index'))
        setting.refresh_from_db()
        self.assertEqual(setting.valor, 'verde')

        response = self.client.post(
            reverse('configuracoes:delete', args=[setting.pk]),
        )

        self.assertRedirects(response, reverse('configuracoes:index'))
        self.assertFalse(Configuracao.objects.filter(pk=setting.pk).exists())
