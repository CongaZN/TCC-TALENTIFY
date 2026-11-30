# Cria diretórios temporários para testar arquivos sem usar mídia real.
from tempfile import TemporaryDirectory
# Monta caminhos de arquivo de forma compatível com o sistema operacional.
from pathlib import Path

# Usa exceção, cliente e substituição de configuração do Django nos testes.
from django.http import Http404
# Cria requisições e uma suíte sem necessidade de banco de dados.
from django.test import RequestFactory, SimpleTestCase, override_settings

# Importa a view cuja permissão de caminhos será verificada.
from .media_views import serve_uploaded_media


# Agrupa os testes de segurança da entrega de arquivos enviados.
class UploadedMediaServingTests(SimpleTestCase):
    # Confirma que pastas de upload aceitas são servidas e caminhos internos são negados.
    def test_only_upload_directories_are_served(self):
        # Isola os arquivos criados pelo teste e remove tudo ao terminar.
        with TemporaryDirectory() as directory:
            # Usa o diretório temporário como raiz de mídia para a requisição.
            root = Path(directory)
            # Prepara um PDF dentro de uma pasta explicitamente permitida.
            resume = root / 'curriculos' / 'sample.pdf'
            resume.parent.mkdir()
            resume.write_bytes(b'pdf-content')
            # Cria um arquivo sensível fora das pastas permitidas para checar o bloqueio.
            (root / '.env').write_text('must-not-be-served', encoding='utf-8')

            # Substitui MEDIA_ROOT apenas durante este cenário.
            with override_settings(MEDIA_ROOT=root):
                # Solicita um arquivo dentro da pasta de currículos permitida.
                response = serve_uploaded_media(
                    RequestFactory().get('/media/curriculos/sample.pdf'),
                    'curriculos/sample.pdf',
                )
                # Confirma que o arquivo permitido foi entregue sem alterações.
                self.assertEqual(response.status_code, 200)
                self.assertEqual(b''.join(response.streaming_content), b'pdf-content')
                response.close()

                # Rejeita arquivos fora das pastas de upload aceitas.
                with self.assertRaises(Http404):
                    serve_uploaded_media(RequestFactory().get('/media/.env'), '.env')

                # Rejeita tentativas de subir diretórios até um arquivo sensível.
                with self.assertRaises(Http404):
                    serve_uploaded_media(
                        RequestFactory().get('/media/curriculos/../../.env'),
                        'curriculos/../../.env',
                    )
