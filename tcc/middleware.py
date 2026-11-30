# Lê a configuração usada para ignorar arquivos estáticos.
from django.conf import settings
# Redireciona sessões inválidas para a entrada do sistema.
from django.shortcuts import redirect


# Confere se os dados salvos na sessão correspondem a uma conta ainda ativa.
def _session_user_is_active(request):
    # Recupera identificador, nome e tipo da conta guardados no login.
    user_id = request.session.get('usuario_id')
    username = request.session.get('usuario_nome')
    user_type = request.session.get('usuario_tipo')
    # Rejeita sessões sem identificador completo antes de consultar o banco.
    if user_id is None or not username:
        return False

    # Importa os dois modelos aceitos pelo fluxo de autenticação do projeto.
    from login.models import CadastrarUsuario, login

    # Mapeia nomes de tipo de sessão para seus modelos correspondentes.
    models = {
        'login': login,
        'cadastrarusuario': CadastrarUsuario,
    }
    # Usa o modelo conhecido quando a sessão informa seu tipo.
    if user_type in models:
        return models[user_type].objects.filter(
            pk=user_id,
            username=username,
            is_active=True,
        ).exists()

    # Sem tipo válido, verifica os dois modelos antes de rejeitar a sessão.
    return any(
        model.objects.filter(pk=user_id, username=username, is_active=True).exists()
        for model in (login, CadastrarUsuario)
    )


# Protege páginas internas com a conta salva na sessão personalizada.
class SessionAuthenticationMiddleware:
    # Permite acesso sem autenticação às páginas públicas de entrada e cadastro.
    public_paths = frozenset({'/', '/entrar/', '/cadastrar/'})

    # Guarda a próxima etapa do middleware Django.
    def __init__(self, get_response):
        self.get_response = get_response

    # Decide se a requisição pode seguir para a aplicação.
    def __call__(self, request):
        # Lê o caminho já normalizado pelo Django.
        path = request.path_info
        # Ignora autenticação para arquivos estáticos configurados.
        asset_prefixes = (settings.STATIC_URL,)
        # Reconhece URLs que servem recursos estáticos.
        is_asset = any(
            path == prefix.rstrip('/') or path.startswith(prefix)
            for prefix in asset_prefixes
            if prefix
        )

        # Redireciona páginas privadas quando a sessão não pertence a conta ativa.
        if (
            path not in self.public_paths
            and not path.startswith('/admin/')
            and not is_asset
            and not _session_user_is_active(request)
        ):
            # Limpa credenciais de sessão vencidas antes de redirecionar.
            if request.session.get('usuario_id') is not None:
                request.session.flush()
            # Envia a pessoa à rota pública de login.
            return redirect('login')

        # Continua o ciclo normal do Django para sessão autorizada ou recurso público.
        return self.get_response(request)
