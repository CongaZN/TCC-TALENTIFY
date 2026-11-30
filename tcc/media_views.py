# Manipula caminhos POSIX independentemente do sistema operacional do servidor.
from pathlib import PurePosixPath

# Lê a raiz onde arquivos enviados são armazenados.
from django.conf import settings
# Devolve 404 quando o arquivo solicitado não deve ser servido.
from django.http import Http404
# Reaproveita a resposta de arquivo do Django após validar o caminho.
from django.views.static import serve


# Limita mídia pública às pastas usadas por uploads conhecidos do sistema.
ALLOWED_UPLOAD_DIRECTORIES = frozenset({
    'curriculos',
    'fotos_colaboradores',
    'fotos_perfil',
})


# Serve arquivos enviados apenas depois de validar o caminho recebido.
def serve_uploaded_media(request, path):
    # Recusa separadores e esquemas que poderiam escapar do caminho esperado.
    if '\\' in path or ':' in path:
        raise Http404

    # Divide o caminho em partes para verificar traversal e diretório inicial.
    media_path = PurePosixPath(path)
    # Recusa caminhos absolutos, tentativa de subir diretórios e pastas não permitidas.
    if (
        media_path.is_absolute()
        or '..' in media_path.parts
        or not media_path.parts
        or media_path.parts[0] not in ALLOWED_UPLOAD_DIRECTORIES
    ):
        raise Http404

    # Delega o envio ao Django usando a raiz de mídia configurada.
    return serve(request, str(media_path), document_root=settings.MEDIA_ROOT)
