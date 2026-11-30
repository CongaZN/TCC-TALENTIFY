# Permite responder a pedidos AJAX com dados estruturados em JSON.
from django.http import JsonResponse
# Fornece funções para renderizar páginas, redirecionar e buscar registros com erro 404.
from django.shortcuts import render, redirect, get_object_or_404
# Restringe uma view a pedidos POST para não aceitar alterações por navegação GET.
from django.views.decorators.http import require_POST
# Importa os modelos que guardam os dados do perfil e da foto.
from .models import Perfil, FotoPerfil
# Importa os formulários usados nas páginas tradicionais de edição e upload.
from .forms import PerfilForm, FotoPerfilForm
# Procura a conta em ambos os modelos de autenticação usados pelo projeto.
from login.models import login, CadastrarUsuario


# Mostra o perfil associado à pessoa identificada na sessão.
def index(request):
	# Recupera o nome salvo no login; vazio significa que não há nome na sessão.
	usuario_nome = request.session.get('usuario_nome', '')
	# Tenta localizar uma conta ativa no modelo de login antigo.
	usuario = login.objects.filter(username=usuario_nome, is_active=True).first()
	# Se o modelo antigo não encontrou a conta, procura no modelo de cadastro.
	if usuario is None:
		usuario = CadastrarUsuario.objects.filter(username=usuario_nome, is_active=True).first()

	# Busca o perfil pelo e-mail e carrega cargo e departamento junto para reduzir consultas.
	perfil = Perfil.objects.filter(email=usuario.email).select_related('cargo', 'departamento').first() if usuario else None
	# Renderiza a página com os dados encontrados, ou valores vazios se não houver perfil.
	return render(request, 'perfil/main.html', {
		# Permite ao template mostrar as informações da conta autenticada.
		'usuario': usuario,
		# Permite ao template exibir dados adicionais do perfil, se já existir.
		'perfil': perfil,
	})


# Atualiza os dados básicos do perfil e pode receber uma foto nova.
@require_POST
def perfil_edit(request):
	# Lê da sessão o nome que a view de login guardou.
	usuario_nome = request.session.get('usuario_nome', '')
	# Primeiro procura a conta ativa no modelo antigo.
	usuario = login.objects.filter(username=usuario_nome, is_active=True).first()
	# Usa o segundo modelo de conta se a busca anterior não encontrou resultado.
	if usuario is None:
		usuario = CadastrarUsuario.objects.filter(username=usuario_nome, is_active=True).first()
	# Interrompe a atualização quando a sessão não corresponde a uma conta válida.
	if usuario is None:
		# Retorna JSON e status 401 para que o cliente saiba que falta autenticação.
		return JsonResponse({'error': 'Usuário não autenticado.'}, status=401)

	# Usa o nome informado ou preserva o nome da conta se o campo vier vazio.
	nome = request.POST.get('nome', '').strip() or usuario.username
	# Lê a biografia e remove espaços que sobraram nas extremidades.
	bio = request.POST.get('bio', '').strip()
	# Lê o endereço de foto digitado e remove espaços externos.
	foto_url = request.POST.get('foto_url', '').strip()
	# Reutiliza o perfil existente ou cria um com o e-mail e nome da conta.
	perfil, _ = Perfil.objects.get_or_create(
		email=usuario.email,
		defaults={'nome': nome},
	)
	# Atualiza o nome que será mostrado no perfil.
	perfil.nome = nome
	# Atualiza a biografia enviada pelo formulário.
	perfil.bio = bio
	# Atualiza a URL externa da foto quando esse campo foi preenchido.
	perfil.foto_url = foto_url
	# Grava somente os três campos alterados nesta etapa.
	perfil.save(update_fields=['nome', 'bio', 'foto_url'])

	# Procura um arquivo enviado junto do formulário, se existir.
	foto = request.FILES.get('foto')
	# O arquivo enviado tem prioridade sobre uma URL digitada.
	if foto:
		# Cria ou substitui o registro de foto ligado a este perfil.
		foto_perfil, _ = FotoPerfil.objects.update_or_create(perfil=perfil, defaults={'imagem': foto})
		# Obtém a URL pública criada pelo armazenamento de arquivos do Django.
		foto_url = foto_perfil.imagem.url
		# Mantém a URL usada pela interface sincronizada com o arquivo salvo.
		perfil.foto_url = foto_url
		# Persiste a URL recém-gerada sem regravar os outros campos.
		perfil.save(update_fields=['foto_url'])
	# Quando não foi enviada foto nem digitada URL, tenta reutilizar o arquivo atual.
	elif not foto_url:
		# Busca a imagem já cadastrada para este perfil.
		foto_perfil = FotoPerfil.objects.filter(perfil=perfil).first()
		# Só lê a URL do arquivo se houver um registro de foto.
		if foto_perfil:
			foto_url = foto_perfil.imagem.url

	# Devolve ao cliente os valores necessários para atualizar a interface sem recarregar a página.
	return JsonResponse({
		# Retorna o nome que acabou de ser salvo.
		'nome': nome,
		# Retorna o texto de apresentação atualizado.
		'bio': bio,
		# Retorna a imagem enviada ou a URL já armazenada.
		'foto_url': foto_url,
		# Cria até duas iniciais para mostrar quando não há foto.
		'iniciais': ''.join(parte[0] for parte in nome.split()[:2]).upper(),
	})


# Processa a edição tradicional de um perfil identificado pela chave primária.
def perfil_update(request, pk):
	# Busca o registro ou devolve 404 se a chave não existir.
	obj = get_object_or_404(Perfil, pk=pk)
	# Preenche o formulário com dados enviados e arquivos, ou com o perfil existente.
	form = PerfilForm(request.POST or None, request.FILES or None, instance=obj)
	# Salva somente após POST e validação bem-sucedida de todos os campos.
	if request.method == 'POST' and form.is_valid():
		# Grava os valores validados no objeto de perfil.
		form.save()
		# Volta à página do perfil após concluir a alteração.
		return redirect('perfil:index')
	# Exibe o formulário preenchido ou os erros de validação.
	return render(request, 'perfil/perfil_form.html', {'form': form, 'perfil': obj})


# Recebe uma imagem de perfil pelo formulário tradicional.
def foto_upload(request):
	# Preenche o formulário com campos e arquivos enviados, se existirem.
	form = FotoPerfilForm(request.POST or None, request.FILES or None)
	# Salva a imagem somente em um POST com dados válidos.
	if request.method == 'POST' and form.is_valid():
		# Cria o vínculo entre perfil e arquivo no banco.
		form.save()
		# Retorna ao perfil depois de terminar o upload.
		return redirect('perfil:index')
	# Mostra o formulário vazio ou os erros encontrados na validação.
	return render(request, 'perfil/foto_form.html', {'form': form})
