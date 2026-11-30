# `render` monta uma página, `redirect` muda de endereço e `get_object_or_404` procura um registro com resposta 404.
from django.shortcuts import render, redirect, get_object_or_404
# Estas funções comparam senhas guardadas e transformam novas senhas em valores protegidos.
from django.contrib.auth.hashers import check_password, make_password
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
# Os modelos representam os dois formatos de conta que este app aceita.
from .models import login, CadastrarUsuario
# Os formulários organizam e validam os dados enviados pelas páginas.
from .forms import LoginForm, CadastrarUsuarioForm


# Confere uma senha normal contra a versão protegida ou migra uma senha antiga.
def _senha_valida(usuario, senha):
	# Senhas protegidas são comparadas com a função própria do Django.
	if check_password(senha, usuario.password):
		# Informa que a senha recebida corresponde à senha salva.
		return True
	# Reconhece contas antigas cuja senha ainda foi salva sem proteção.
	if usuario.password == senha:
		# Protege a senha antiga antes de gravá-la novamente.
		usuario.password = make_password(senha)
		# Atualiza só a senha para evitar gravar campos sem necessidade.
		usuario.save(update_fields=['password'])
		# A senha antiga foi aceita e agora está protegida.
		return True
	# Nenhuma das comparações encontrou uma senha válida.
	return False


# Abre a página inicial do app e fornece a lista de usuários cadastrados.
def index(request):
	# Busca os cadastros para que o template possa usá-los, se necessário.
	usuarios = CadastrarUsuario.objects.all()
	# Renderiza a página inicial enviando a lista no contexto do template.
	return render(request, 'login/main.html', {'usuarios': usuarios})


# Mostra o cadastro e salva uma nova conta quando o formulário é válido.
def cadastrar(request):
	# Usa dados enviados no POST; sem POST, cria um formulário vazio.
	form = CadastrarUsuarioForm(request.POST or None)
	# Só salva quando a requisição enviou dados e todos os campos passaram na validação.
	if request.method == 'POST' and form.is_valid():
		# Cria o objeto sem gravá-lo ainda para proteger a senha primeiro.
		usuario = form.save(commit=False)
		# Guarda a senha em formato protegido em vez de texto legível.
		usuario.password = make_password(usuario.password)
		# Grava a conta pronta no banco de dados.
		usuario.save()
		# Leva a pessoa à tela de login depois do cadastro.
		return redirect('login')
	# Mostra novamente o formulário, inclusive erros, quando não foi salvo.
	return render(request, 'login/cadastrar.html', {'form': form})


# Confere as credenciais enviadas e abre uma sessão para uma conta válida.
def login_view(request):
	# Só existe tentativa de autenticação quando o formulário foi enviado.
	if request.method == 'POST':
		# Remove espaços acidentais do começo e do fim do nome digitado.
		username = request.POST.get('username', '').strip()
		# Lê a senha sem remover espaços, que podem fazer parte dela.
		password = request.POST.get('password', '')

		# Procura primeiro no modelo de contas original e ignora contas desativadas.
		usuario = login.objects.filter(username=username, is_active=True).first()
		# Se não achou no primeiro modelo, tenta os cadastros feitos pelo formulário.
		if usuario is None:
			usuario = CadastrarUsuario.objects.filter(username=username, is_active=True).first()

		# Só cria a sessão se encontrou uma conta e a senha foi confirmada.
		if usuario is not None and _senha_valida(usuario, password):
			# Guarda o identificador para reconhecer a conta nas próximas requisições.
			request.session['usuario_id'] = usuario.id
			# Guarda o nome para a interface poder identificar a pessoa conectada.
			request.session['usuario_nome'] = usuario.username
			# Persiste imediatamente os dados da sessão.
			request.session.save()
			# Envia a pessoa para a página principal depois da autenticação.
			return redirect('main')

		# Mostra uma mensagem única para usuário ou senha incorretos.
		return render(request, 'login/main.html', {
			# Evita revelar se o usuário existe quando a tentativa falha.
			'login_error': 'Usuário ou senha inválidos.'
		})

	# Abre o formulário vazio quando a pessoa ainda não enviou credenciais.
	return render(request, 'login/main.html')


# Encerra a sessão ativa e limpa os registros de presença vinculados a ela.
def logout_view(request):
	# Exige POST para evitar que uma visita ou link encerre a sessão sem intenção.
	if request.method == 'POST':
		# Importa o modelo apenas quando o logout precisa limpar presenças.
		from Dashboard.models import AdministradorPresenca
		# Remove presenças cuja chave identifica a sessão que está sendo encerrada.
		AdministradorPresenca.objects.filter(sessao_key__startswith=f'{request.session.session_key}:').delete()
		# Descarta os dados da sessão no servidor.
		request.session.flush()
	# Volta à tela de entrada mesmo quando o pedido não era POST.
	return redirect('login')


# Permite localizar uma conta e salvar uma nova senha protegida.
def esqueci_senha(request):
	# Começa sem mensagem de sucesso, pois nenhuma alteração foi feita ainda.
	mensagem = None
	# Começa sem erro; uma mensagem só aparece se a validação falhar.
	erro = None

	# Só processa os campos quando a pessoa envia o formulário.
	if request.method == 'POST':
		# Lê o nome da conta e tira espaços externos para facilitar a busca.
		username = request.POST.get('username', '').strip()
		# Lê o valor da nova senha enviado pelo formulário.
		nova_senha = request.POST.get('new_password', '')

		# Procura primeiro a conta no modelo de login antigo.
		usuario = login.objects.filter(username=username).first()
		# Tenta o segundo modelo se o primeiro não encontrou a conta.
		if usuario is None:
			usuario = CadastrarUsuario.objects.filter(username=username).first()

		# Recusa o envio se algum dos dois campos obrigatórios estiver vazio.
		if not username or not nova_senha:
			erro = 'Preencha o usuário e a nova senha.'
		# Avisa quando os campos foram preenchidos, mas a conta não existe.
		elif usuario is None:
			erro = 'Usuário não encontrado.'
		else:
			# Protege a senha nova antes de armazená-la.
			usuario.password = make_password(nova_senha)
			# Atualiza somente a coluna da senha no banco.
			usuario.save(update_fields=['password'])
			# Prepara a confirmação que será mostrada na página.
			mensagem = 'Senha atualizada com sucesso. Você já pode entrar.'

	# Mostra a página com a mensagem de sucesso ou erro, se houver.
	return render(request, 'login/esqueci_senha.html', {'mensagem': mensagem, 'erro': erro})


def alterar_senha(request):
	# Localiza a conta ativa vinculada à sessão atual.
	usuario_id = request.session.get('usuario_id')
	usuario_nome = request.session.get('usuario_nome')
	usuario = login.objects.filter(
		pk=usuario_id,
		username=usuario_nome,
		is_active=True,
	).first()
	if usuario is None:
		usuario = CadastrarUsuario.objects.filter(
			pk=usuario_id,
			username=usuario_nome,
			is_active=True,
		).first()
	if usuario is None:
		return redirect('login')

	mensagem = None
	erro = None
	if request.method == 'POST':
		senha_atual = request.POST.get('current_password', '')
		nova_senha = request.POST.get('new_password', '')

		if not senha_atual or not nova_senha:
			erro = 'Preencha a senha atual e a nova senha.'
		elif not _senha_valida(usuario, senha_atual):
			erro = 'A senha atual está incorreta.'
		else:
			try:
				validate_password(nova_senha, usuario)
			except ValidationError as exc:
				erro = ' '.join(exc.messages)
			else:
				usuario.password = make_password(nova_senha)
				usuario.save(update_fields=['password'])
				mensagem = 'Senha atualizada com sucesso.'

	return render(request, 'login/alterar_senha.html', {'mensagem': mensagem, 'erro': erro})
