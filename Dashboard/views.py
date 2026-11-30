# Fornece datas e períodos usados nos gráficos e indicadores.
from datetime import date
# Calcula janelas temporais e intervalos.
from datetime import timedelta
# Descobre a quantidade de dias de cada mês.
from calendar import monthrange
# Agrega médias e combina filtros nas consultas.
from django.db.models import Avg, Q
# Lê sessões do Django para acompanhar presença conectada.
from django.contrib.sessions.models import Session
# Usa o relógio e o fuso configurados no projeto.
from django.utils import timezone
# Produz respostas JSON e streams contínuos de eventos.
from django.http import JsonResponse, StreamingHttpResponse
# Restringe endpoints aos métodos HTTP esperados.
from django.views.decorators.http import require_GET, require_POST
# Serializa dados e espera entre eventos do stream.
import json
import time
# Fornece atalhos para páginas, redirecionamentos e buscas com 404.
from django.shortcuts import render, redirect, get_object_or_404
# Importa colaboradores para contagens e indicadores de equipe.
from Colaboradores.models import Colaborador
# Importa vínculos de cargo e departamento para agrupar pessoas.
from Cargos_Salarios.models import Cargo_Departamento
# Importa vagas para contar processos abertos e em análise.
from Recrutamento.models import RecrutamentoGeral
# Importa perfis para descobrir o departamento de cada pessoa.
from Perfil.models import Perfil
# Importa contas dos dois modelos de autenticação usados pelo sistema.
from login.models import CadastrarUsuario, login
# Importa presença, atividade e registros exibidos no painel.
from .models import AdministradorPresenca, Atividade, Dashboard, ExportarRelatorio, TaxaSalarialPorDepartamento
# Importa formulários de edição e exportação usados nas páginas auxiliares.
from .forms import DashboardForm, ExportarRelatorioForm, TaxaSalarialPorDepartamentoForm
# Monta indicadores, gráficos e administradores visíveis no dashboard.
def index(request):
	dashboards = Dashboard.objects.all()
	relatorios = ExportarRelatorio.objects.all()
	# Mapeia os departamentos dos perfis por e-mail normalizado para evitar diferenças de maiúsculas.
	departamentos_por_email = {
		perfil.email.strip().casefold(): perfil.departamento.nome
		for perfil in Perfil.objects.filter(departamento__isnull=False).select_related('departamento')
	}
	# Guarda os departamentos ligados a cada cargo para usá-los como segundo nível de fallback.
	departamentos_por_cargo = {}
	for cargo_id, nome_departamento in Cargo_Departamento.objects.values_list('cargo_id', 'departamento__nome'):
		departamentos_por_cargo.setdefault(cargo_id, set()).add(nome_departamento)
	colaboradores_departamento = list(Colaborador.objects.values('email', 'cargo_id', 'cargo__nome'))
	contagem_por_departamento = {}
	# Agrupa cada colaborador por Perfil, departamento do cargo, nome do cargo ou Outros.
	for colaborador in colaboradores_departamento:
		nome_perfil = departamentos_por_email.get(colaborador['email'].strip().casefold(), '').strip()
		nomes_cargo = sorted(departamentos_por_cargo.get(colaborador['cargo_id'], set()))
		nome_departamento = (
			nome_perfil
			or (nomes_cargo[0] if nomes_cargo else '')
			or (colaborador['cargo__nome'] or '').strip()
			or 'Outros'
		)
		contagem_por_departamento[nome_departamento] = contagem_por_departamento.get(nome_departamento, 0) + 1
	# O estado vazio aparece apenas quando não há colaboradores para agrupar.
	departamentos_distribuicao = [
		{'departamento_nome': nome, 'total': total}
		for nome, total in contagem_por_departamento.items()
	]
	departamentos_distribuicao.sort(key=lambda item: (-item['total'], item['departamento_nome']))
	maior_total_departamento = max(
		(departamento['total'] for departamento in departamentos_distribuicao),
		default=0,
	)
	for departamento in departamentos_distribuicao:
		departamento['percentual'] = round(
			departamento['total'] / maior_total_departamento * 100
		) if maior_total_departamento else 0
	atividades = Atividade.objects.all()[:12]
	total_colaboradores = Colaborador.objects.count()
	vagas_abertas = RecrutamentoGeral.objects.filter(status='Aberta').count()
	vagas_em_analise = RecrutamentoGeral.objects.filter(status='Em Análise').count()
	today = date.today()
	# Inicia um bloco protegido para tratar possíveis erros.
	try:
		selected_year = int(request.GET.get('ano', today.year))
	except (TypeError, ValueError):
		selected_year = today.year
	# Verifica uma condição antes de executar o bloco abaixo.
	if selected_year < 1900 or selected_year > 2100:
		selected_year = today.year
	last_year = today - timedelta(days=365)
	demissoes_ultimo_ano = Colaborador.objects.filter(
		data_demissao__gte=last_year,
		data_demissao__lte=today,
	).count()
	rotatividade = (
		demissoes_ultimo_ano / total_colaboradores * 100
		if total_colaboradores
		else None
	)
	custo_medio = Colaborador.objects.filter(status=True).aggregate(
		media=Avg('salario__valor'),
	)['media']
	labels = []
	dados = []
	# Percorre os itens necessários para processar os dados.
	for month in range(1, 13):
		period_start = date(selected_year, month, 1)
		period_end = date(selected_year, month, monthrange(selected_year, month)[1])
		labels.append(period_end.strftime('%b').capitalize())
		dados.append(Colaborador.objects.filter(
			data_admissao__gte=period_start,
			data_admissao__lte=period_end,
		).count())
	usuarios = list(login.objects.filter(is_active=True).order_by('username'))
	usuarios_cadastrados = CadastrarUsuario.objects.filter(is_active=True).order_by('username')
	nomes_existentes = {usuario.username for usuario in usuarios}
	usuarios.extend(usuario for usuario in usuarios_cadastrados if usuario.username not in nomes_existentes)
	perfis = {
		perfil.email: perfil
		for perfil in Perfil.objects.filter(email__in=[usuario.email for usuario in usuarios]).select_related('cargo', 'departamento', 'foto')
	}
	usuarios_online = presenca_online()
	administradores_ativos = []
	# Percorre os itens necessários para processar os dados.
	for usuario in usuarios:
		perfil = perfis.get(usuario.email)
		nome = perfil.nome if perfil and perfil.nome else usuario.username
		administradores_ativos.append({
			'usuario': usuario,
			'perfil': perfil,
			'online': usuario.username in usuarios_online,
			'nome': nome,
			'iniciais': ''.join(parte[0] for parte in nome.split()[:2]).upper() or 'US',
			'foto_url': (
				perfil.foto.imagem.url
				if perfil and hasattr(perfil, 'foto')
				else perfil.foto_url if perfil else ''
			),
		})
		
	return render(request, 'dashboard/main.html', {
		'dashboards': dashboards,
		'relatorios': relatorios,
		'departamentos_distribuicao': departamentos_distribuicao,
		'atividades': atividades,
		'labels': labels,
		'dados': dados,
		'selected_year': selected_year,
		'total_colaboradores': total_colaboradores,
		'vagas_abertas': vagas_abertas,
		'vagas_em_analise': vagas_em_analise,
		'rotatividade': f'{rotatividade:.1f}%' if rotatividade is not None else 'Sem dados',
		'custo_medio': f'R$ {custo_medio:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.') if custo_medio is not None else 'Sem dados',
		'administradores_ativos': administradores_ativos,
		'administradores_online': sum(1 for administrador in administradores_ativos if administrador['online']),
	})


# Apaga sinais com mais de quinze segundos e devolve usuários ainda ativos.
def presenca_online():
	# Define a janela de tempo considerada como presença ativa.
	prazo = timezone.now() - timedelta(seconds=15)
	# Limpa sinais vencidos para não manter contas desconectadas como online.
	AdministradorPresenca.objects.filter(ultimo_sinal__lt=prazo).delete()
	# Retorna um conjunto sem nomes duplicados ainda dentro do prazo.
	return set(AdministradorPresenca.objects.filter(ultimo_sinal__gte=prazo).values_list('usuario_nome', flat=True))


# Prepara nomes e quantidade de usuários para o stream de presença.
def presenca_payload():
	# Consulta o estado atualizado uma única vez para montar a resposta.
	online = presenca_online()
	# Ordena nomes para retorno estável e informa a contagem.
	return {'online': sorted(online), 'total': len(online)}


# Registra que uma aba autenticada continua ativa.
@require_POST
def presence_heartbeat(request):
	# Usa o nome guardado na sessão para identificar a conta que envia o sinal.
	usuario_nome = request.session.get('usuario_nome')
	# Verifica uma condição antes de executar o bloco abaixo.
	# Recusa o sinal se a sessão não identificar uma conta.
	if not usuario_nome:
		return JsonResponse({'error': 'Não autenticado.'}, status=401)
	# Lê o identificador específico da aba que continua aberta.
	tab_id = request.POST.get('tab_id', '')
	# Verifica uma condição antes de executar o bloco abaixo.
	# Exige identificador de aba para separar janelas da mesma conta.
	if not tab_id:
		return JsonResponse({'error': 'Identificador da aba ausente.'}, status=400)
	# Atualiza o horário do sinal ou cria um registro para esta aba.
	AdministradorPresenca.objects.update_or_create(
		usuario_nome=usuario_nome,
		sessao_key=f'{request.session.session_key}:{tab_id}',
		defaults={},
	)
	# Devolve o estado online atualizado para os clientes conectados.
	return JsonResponse(presenca_payload())


# Remove o sinal da aba que está sendo encerrada.
@require_POST
def presence_disconnect(request):
	# Usa a conta da sessão para localizar o sinal que será removido.
	usuario_nome = request.session.get('usuario_nome')
	# Lê a aba específica que está sendo encerrada.
	tab_id = request.POST.get('tab_id', '')
	# Verifica uma condição antes de executar o bloco abaixo.
	# Só remove um sinal quando conta e aba estão identificadas.
	if usuario_nome and tab_id:
		AdministradorPresenca.objects.filter(
			usuario_nome=usuario_nome,
			sessao_key=f'{request.session.session_key}:{tab_id}',
		).delete()
	# Retorna o estado atualizado para as demais abas conectadas.
	return JsonResponse(presenca_payload())


# Mantém uma conexão SSE aberta para enviar mudanças de presença.
@require_GET
def presence_stream(request):
	# Função events — concentra esta parte da lógica do sistema.
	def events():
		last_payload = None
		# Inicia um bloco protegido para tratar possíveis erros.
		try:
			# Repete o bloco enquanto a condição permanecer verdadeira.
			while True:
				payload = json.dumps(presenca_payload())
				# Verifica uma condição antes de executar o bloco abaixo.
				if payload != last_payload:
					yield f'data: {payload}\n\n'
					last_payload = payload
				else:
					yield ': heartbeat\n\n'
				time.sleep(2)
		except (GeneratorExit, BrokenPipeError):
			return

	response = StreamingHttpResponse(events(), content_type='text/event-stream')
	response['Cache-Control'] = 'no-cache'
	response['X-Accel-Buffering'] = 'no'
	return response
	
# Limpa o histórico de atividades após uma requisição POST.
def limpar_atividades(request):
	# Verifica uma condição antes de executar o bloco abaixo.
	if request.method == 'POST':
		Atividade.objects.all().delete()
	return redirect('main')
# Exibe e salva o formulário para criar um painel personalizado.
def dashboard_create(request):
	form = DashboardForm(request.POST or None)
	# Verifica uma condição antes de executar o bloco abaixo.
	if request.method == 'POST' and form.is_valid():
		form.save()
		return redirect('main')
	return render(request, 'dashboard/dashboard_form.html', {'form': form})
# Exibe e salva alterações em um painel existente.
def dashboard_update(request, pk):
	obj = get_object_or_404(Dashboard, pk=pk)
	form = DashboardForm(request.POST or None, instance=obj)
	# Verifica uma condição antes de executar o bloco abaixo.
	if request.method == 'POST' and form.is_valid():
		form.save()
		return redirect('main')
	return render(request, 'dashboard/dashboard_form.html', {'form': form, 'dashboard': obj})
# Confirma e executa a exclusão de um painel.
def dashboard_delete(request, pk):
	obj = get_object_or_404(Dashboard, pk=pk)
	# Verifica uma condição antes de executar o bloco abaixo.
	if request.method == 'POST':
		obj.delete()
		return redirect('main')
	return render(request, 'dashboard/dashboard_confirm_delete.html', {'dashboard': obj})
# Exibe e salva um registro de exportação de relatório.
def relatorio_create(request):
	form = ExportarRelatorioForm(request.POST or None)
	# Verifica uma condição antes de executar o bloco abaixo.
	if request.method == 'POST' and form.is_valid():
		form.save()
		return redirect('main')
	return render(request, 'dashboard/relatorio_form.html', {'form': form})
# Exibe e salva a taxa salarial de um departamento.
def taxa_create(request):
	form = TaxaSalarialPorDepartamentoForm(request.POST or None)
	# Verifica uma condição antes de executar o bloco abaixo.
	if request.method == 'POST' and form.is_valid():
		form.save()
		return redirect('main')
	return render(request, 'dashboard/taxa_form.html', {'form': form})
# Processa e exibe o formulário de registro de uma exportação.
def exporta_relatorio(request):
	# Verifica uma condição antes de executar o bloco abaixo.
	if request.method == 'POST':
		form = ExportarRelatorioForm(request.POST)
		# Verifica uma condição antes de executar o bloco abaixo.
		if form.is_valid():
			form.save()
			return redirect('main')
	else:
		form = ExportarRelatorioForm()
	return render(request, 'dashboard/exporta_relatorios.html', {'form': form})
# Abre a página dedicada aos gráficos do dashboard.
def graficos(request):
	
	return render(request, 'dashboard/grafico.html')