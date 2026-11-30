# Importa os modelos de perfil usados para encontrar nome e imagem da conta.
from .models import Perfil, FotoPerfil
# Importa os dois modelos de conta consultados pelo sistema de login.
from login.models import CadastrarUsuario, login


# Prepara informações de perfil que os templates da barra lateral podem reutilizar.
def sidebar_profile(request):
	# Lê o nome da conta guardado na sessão durante o login.
	usuario_nome = request.session.get('usuario_nome', '')
	# Procura uma conta ativa no modelo de autenticação antigo.
	usuario = login.objects.filter(username=usuario_nome, is_active=True).first()
	# Se a busca antiga falhar, tenta o modelo usado nos cadastros recentes.
	if usuario is None:
		usuario = CadastrarUsuario.objects.filter(username=usuario_nome, is_active=True).first()

	# Busca o perfil pelo e-mail da conta, quando existe uma pessoa autenticada.
	perfil = Perfil.objects.filter(email=usuario.email).first() if usuario else None
	# Prioriza o nome do perfil, depois o da sessão e usa um rótulo de reserva.
	nome = perfil.nome if perfil and perfil.nome else usuario_nome or 'Usuário'
	# Usa até duas iniciais como alternativa visual à foto.
	iniciais = ''.join(parte[0] for parte in nome.split()[:2]).upper() or 'US'
	# Começa sem imagem para que a barra lateral tenha uma alternativa válida.
	foto_url = ''
	# Só procura imagens quando já encontrou um perfil.
	if perfil:
		# Tenta primeiro a URL externa salva diretamente no perfil.
		foto_url = perfil.foto_url
		# Se não há URL externa, procura uma imagem enviada ao sistema.
		if not foto_url:
			# Busca o registro de arquivo vinculado ao perfil.
			foto_perfil = FotoPerfil.objects.filter(perfil=perfil).first()
			# Lê a URL do arquivo apenas quando um registro foi localizado.
			if foto_perfil:
				foto_url = foto_perfil.imagem.url

	# Disponibiliza os valores com nomes previsíveis em todos os templates.
	return {
		# Permite que templates consultem o objeto da conta atual.
		'sidebar_user': usuario,
		# Permite que templates acessem o registro de perfil encontrado.
		'sidebar_profile': perfil,
		# Fornece o nome final escolhido para exibição.
		'sidebar_name': nome,
		# Fornece iniciais para o estado sem foto.
		'sidebar_initials': iniciais,
		# Fornece o endereço da imagem, se disponível.
		'sidebar_photo_url': foto_url,
	}