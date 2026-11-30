# Gera logs para registrar falhas em operações que podem depender de serviços externos.
import logging
# Calcula uma identificação estável do conteúdo de um currículo.
import hashlib
# Lê configurações como a chave da API de análise.
from django.conf import settings
# Fornece datas para criar registros de salários e admissões.
from datetime import date
# Exibe mensagens temporárias nas páginas após uma ação.
from django.contrib import messages
# Fornece data e hora com o fuso configurado pelo Django.
from django.utils import timezone
# Cria respostas JSON para chamadas feitas pelo navegador.
from django.http import JsonResponse
# Restringe endpoints que alteram dados a requisições POST.
from django.views.decorators.http import require_POST
# Importa as análises de currículo recebidas por arquivo ou registro salvo.
from .ai_service import analisar_arquivo_curriculo, analisar_curriculo
# Importa agregações para médias, totais e filtros de consultas.
from django.db.models import Avg, Count, Q
# Fornece atalhos para renderizar, redirecionar e localizar registros.
from django.shortcuts import render, redirect, get_object_or_404
# Importa registros de vagas, candidatos e relatórios usados nas páginas.
from .models import Candidato, RecrutamentoGeral, RecrutamentoPorDepartamento, RecrutamentoPorColaborador, RelatorioDoCurriculo
# Importa formulários que validam os dados recebidos pelo app.
from .forms import CandidatoForm, RecrutamentoGeralForm, RecrutamentoPorDepartamentoForm, RecrutamentoPorColaboradorForm, RelatorioDoCurriculoForm
# Importa cargos, vínculos e salários usados ao sugerir e converter dados.
from Cargos_Salarios.models import Cargo, Cargo_Departamento, Departamento, Salario
# Reaproveita a sugestão de salário por cargo já existente no outro app.
from Cargos_Salarios.ai_service import sugerir_salarios
# Importa o modelo necessário para criar colaborador a partir de candidato.
from Colaboradores.models import Colaborador
# Importa o registro de atividade mostrado no painel.
from Dashboard.models import Atividade

# Identifica mensagens de log com o nome deste módulo.
logger = logging.getLogger(__name__)
# Usa uma chave de sessão fixa para reutilizar análise de um PDF ainda não cadastrado.
PENDING_RESUME_ANALYSIS_SESSION_KEY = 'pending_resume_analysis'


# Gera uma impressão digital do conteúdo do arquivo para reconhecer o mesmo PDF.
def _resume_fingerprint(uploaded_file) -> str:
	# Começa um resumo criptográfico vazio que receberá os blocos do arquivo.
	digest = hashlib.sha256()
	# Lê o upload em blocos para evitar carregar arquivos grandes de uma só vez.
	for chunk in uploaded_file.chunks():
		# Inclui cada bloco no cálculo do resumo do arquivo.
		digest.update(chunk)
	# Volta ao começo para permitir que outra função leia o mesmo arquivo depois.
	uploaded_file.seek(0)
	# Devolve o identificador hexadecimal para comparações em sessão.
	return digest.hexdigest()


# Monta a página principal com vagas, candidatos e análises salvas.
def index(request):
	# Calcula média de compatibilidade e total de PDFs para cada vaga.
	gerais = RecrutamentoGeral.objects.annotate(
		media_match=Avg('candidato__match_ai'),
		curriculos_disponiveis=Count(
			'candidato',
			filter=Q(candidato__curriculo__isnull=False) & ~Q(candidato__curriculo=''),
		),
	)
	# Carrega métricas agregadas por departamento.
	por_depto = RecrutamentoPorDepartamento.objects.all()
	# Carrega métricas agregadas por colaborador.
	por_colaborador = RecrutamentoPorColaborador.objects.all()
	# Carrega relatórios de currículo já registrados.
	relatorios = RelatorioDoCurriculo.objects.all()
	# Materializa candidatos para reutilizá-los na página e na serialização.
	candidatos = list(Candidato.objects.all())
	# Indexa análises pelo identificador para o JavaScript localizar cada resultado.
	analises_candidatos = {
		str(candidato.pk): candidato.analise_ia or {}
		for candidato in candidatos
	}
	# Renderiza a página com os conjuntos de dados usados pelos painéis.
	return render(request, 'recrutamento/main.html', {
		'gerais': gerais,
		'por_depto': por_depto,
		'por_colaborador': por_colaborador,
		'relatorios': relatorios,
		'candidatos': candidatos,
		'analises_candidatos': analises_candidatos,
		'departamentos': Departamento.objects.order_by('nome'),
	})


# Valida o cadastro de candidato, analisa seu PDF e grava o resultado.
def candidato_create(request):
	# Preenche o formulário com POST e arquivos e pré-seleciona a vaga da URL.
	form = CandidatoForm(request.POST or None, request.FILES or None, initial={'vaga': request.GET.get('vaga_id')})
	# Só processa dados enviados quando todos os campos passaram na validação.
	if request.method == 'POST' and form.is_valid():
		# Não envia currículo ao provedor quando falta a chave de API.
		if not settings.GROQ_API_KEY:
			form.add_error(None, 'Não foi possível analisar o currículo: configure GROQ_API_KEY no arquivo .env.')
		else:
			# Cria o objeto sem gravar até que a análise seja concluída.
			candidato = form.save(commit=False)
			# Captura erros de arquivo, sessão ou provedor para mostrar ao usuário.
			try:
				# Identifica o conteúdo enviado para comparar com uma análise prévia.
				curriculo_fingerprint = _resume_fingerprint(candidato.curriculo)
				# Recupera a análise temporária guardada na sessão, se houver.
				analise_pendente = request.session.get(PENDING_RESUME_ANALYSIS_SESSION_KEY, {})
				# Reutiliza a análise apenas quando arquivo e vaga ainda são os mesmos.
				if (
					analise_pendente.get('fingerprint') == curriculo_fingerprint
					and analise_pendente.get('vaga_id') == candidato.vaga_id
				):
					resultado = analise_pendente['resultado']
				# Caso não exista análise correspondente, consulta o arquivo enviado.
				else:
					resultado = analisar_arquivo_curriculo(
						request.FILES['curriculo'],
						candidato.vaga,
					)
				# Copia a pontuação retornada para o campo resumido do candidato.
				candidato.match_ai = resultado['match']
				# Copia a síntese para a coluna usada nas listagens.
				candidato.resumo = resultado['resumo']
				# Mantém todos os detalhes estruturados da análise.
				candidato.analise_ia = resultado
				# Marca que a análise terminou corretamente.
				candidato.status_analise = 'Analisado'
				# Registra o instante em que o processamento terminou.
				candidato.data_analise = timezone.now()
				# Persiste candidato, arquivo e dados da análise.
				candidato.save()
				# Descarta o resultado temporário depois de concluir o cadastro.
				request.session.pop(PENDING_RESUME_ANALYSIS_SESSION_KEY, None)
				# Confirma a ação e informa a pontuação registrada.
				messages.success(
					request,
					f'Candidato cadastrado e currículo analisado pela IA. Match: {candidato.match_ai}%.',
				)
				# Volta à lista para mostrar o candidato recém-criado.
				return redirect('vagas:index')
			# Registra detalhes técnicos no servidor e mantém a pessoa na tela do formulário.
			except Exception:
				logger.exception(
					'Falha ao analisar currículo do candidato %s para a vaga %s.',
					candidato.nome,
					candidato.vaga_id,
				)
				form.add_error(
					'curriculo',
					'A IA não conseguiu analisar este currículo. Confira o PDF e tente novamente.',
				)
	# Reexibe o formulário inicial ou os erros de validação e análise.
	return render(request, 'recrutamento/novo_candidato.html', {'form': form})


@require_POST
def analisar_curriculo_upload(request):
	# Lê o identificador da vaga enviado junto do arquivo.
	vaga_id = request.POST.get('vaga')
	# Recupera o PDF anexado ao formulário.
	curriculo = request.FILES.get('curriculo')
	# Confere que o identificador é um número antes de consultar o banco.
	if not vaga_id or not vaga_id.isdecimal():
		return JsonResponse({'error': 'Selecione uma vaga antes de analisar o currículo.'}, status=400)
	# Procura a vaga sem levantar exceção se o identificador não existir.
	vaga = RecrutamentoGeral.objects.filter(pk=vaga_id).first()
	# Informa que a vaga não foi localizada e encerra o processamento.
	if vaga is None:
		return JsonResponse({'error': 'A vaga selecionada não foi encontrada.'}, status=404)
	# Exige que um arquivo tenha sido enviado para análise.
	if curriculo is None:
		return JsonResponse({'error': 'Selecione um currículo em PDF antes de analisar.'}, status=400)
	# Filtra formatos inesperados antes de chamar o leitor de PDF.
	if not curriculo.name.lower().endswith('.pdf'):
		return JsonResponse({'error': 'O currículo precisa estar em formato PDF.'}, status=400)
	# Evita chamadas externas sem credenciais configuradas.
	if not settings.GROQ_API_KEY:
		return JsonResponse(
			{'error': 'Análise indisponível: configure GROQ_API_KEY no arquivo .env.'},
			status=503,
		)

	# Protege a análise e o cálculo da impressão digital contra falhas.
	try:
		# Calcula uma identificação para reconhecer este mesmo arquivo depois.
		fingerprint = _resume_fingerprint(curriculo)
		# Gera uma análise temporária sem criar o candidato ainda.
		resultado = analisar_arquivo_curriculo(curriculo, vaga)
	# Registra detalhes no servidor e devolve uma mensagem segura para o navegador.
	except Exception:
		logger.exception('Falha ao analisar currículo enviado para a vaga %s.', vaga.pk)
		return JsonResponse(
			{'error': 'A IA não conseguiu analisar este PDF. Confira o arquivo e tente novamente.'},
			status=422,
		)

	# Guarda o resultado para reaproveitá-lo se o cadastro enviar o mesmo PDF e vaga.
	request.session[PENDING_RESUME_ANALYSIS_SESSION_KEY] = {
		'fingerprint': fingerprint,
		'vaga_id': vaga.pk,
		'resultado': resultado,
	}
	# Devolve apenas os campos usados para mostrar a prévia no navegador.
	return JsonResponse({
		'match': resultado['match'],
		'resumo': resultado['resumo'],
	})


# Mostra informações detalhadas de um candidato ou da primeira pessoa de uma vaga.
def ver_mais(request):
	# Lê identificadores opcionais enviados pela interface.
	candidato_id = request.GET.get('candidato_id')
	# Lê o identificador da vaga usado como alternativa à busca individual.
	vaga_id = request.GET.get('vaga_id')
	# Carrega cargo e vaga junto do candidato para reduzir consultas posteriores.
	qs = Candidato.objects.select_related('cargo', 'vaga')
	# Prioriza candidato explícito; sem ele, busca um candidato da vaga indicada.
	candidato = qs.filter(pk=candidato_id).first() if candidato_id else qs.filter(vaga_id=vaga_id).first()
	# Renderiza os detalhes, inclusive quando nenhuma correspondência foi encontrada.
	return render(request, 'recrutamento/ver_mais.html', {'candidato': candidato})


# Analisa com IA os currículos associados a uma vaga selecionada.
def analisar_com_ia(request, pk):
	# Busca a vaga ou encerra com 404 se ela não existir.
	vaga = get_object_or_404(RecrutamentoGeral, pk=pk)
	# Exige POST porque a operação atualiza os estados dos registros.
	if request.method != 'POST':
		return redirect('vagas:index')

	# Seleciona apenas candidatos com currículo e carrega seus cargos junto.
	candidatos = Candidato.objects.filter(vaga=vaga).exclude(curriculo='').exclude(curriculo__isnull=True).select_related('cargo')
	# Evita começar o processamento quando não há PDFs para avaliar.
	if not candidatos.exists():
		# Informa por que nenhuma análise foi iniciada.
		messages.warning(request, 'Nenhum candidato desta vaga possui currículo em PDF.')
		return redirect('vagas:index')
	# Interrompe antes de chamar o provedor se falta a chave de acesso.
	if not settings.GROQ_API_KEY:
		messages.error(request, 'Análise indisponível: configure GROQ_API_KEY no arquivo .env e reinicie o Django.')
		return redirect('vagas:index')

	# Conta análises concluídas para construir a mensagem de retorno.
	sucesso = 0
	# Guarda mensagens de falha para mostrar uma amostra ao recrutador.
	erros = []
	# Marca a vaga como em análise durante o processamento em lote.
	vaga.status = 'Em Análise'
	# Persiste o estado temporário da vaga.
	vaga.save(update_fields=['status'])

	# Analisa cada currículo da vaga separadamente.
	for candidato in candidatos:
		# Sinaliza que este currículo está sendo processado.
		candidato.status_analise = 'Em análise'
		# Persiste o estado antes de iniciar uma chamada que pode demorar.
		candidato.save(update_fields=['status_analise'])
		# Captura erros por candidato para permitir que os demais continuem.
		try:
			# Solicita a análise estruturada para o candidato e a vaga atuais.
			resultado = analisar_curriculo(candidato, vaga)
			# Salva o percentual de aderência calculado pela análise.
			candidato.match_ai = resultado['match']
			# Salva o resumo usado na listagem de candidatos.
			candidato.resumo = resultado['resumo']
			# Guarda os detalhes completos para consulta posterior.
			candidato.analise_ia = resultado
			# Marca que o currículo terminou de ser processado.
			candidato.status_analise = 'Analisado'
			# Registra o horário do término com o fuso do Django.
			candidato.data_analise = timezone.now()
			# Atualiza todos os campos que receberam novos resultados.
			candidato.save(update_fields=['match_ai', 'resumo', 'analise_ia', 'status_analise', 'data_analise'])
			# Conta esta análise como concluída.
			sucesso += 1
		except Exception as exc:
			# Mantém detalhes técnicos no log para investigar a falha.
			logger.exception('Falha ao analisar currículo do candidato %s na vaga %s.', candidato.pk, vaga.pk)
			# Marca somente este currículo com falha e segue o ciclo.
			candidato.status_analise = 'Erro'
			candidato.save(update_fields=['status_analise'])
			# Oculta a chave da API antes de expor detalhes ao usuário.
			detalhe = str(exc).replace(settings.GROQ_API_KEY, '[chave oculta]') if settings.GROQ_API_KEY else str(exc)
			# Limita a mensagem para não criar avisos excessivamente longos.
			erros.append(f'{type(exc).__name__}: {detalhe[:500]}')

	# Retorna a vaga ao estado aberto após terminar todas as tentativas.
	vaga.status = 'Aberta'
	vaga.save(update_fields=['status'])
	# Mostra confirmação quando pelo menos um currículo foi processado.
	if sucesso:
		messages.success(request, f'{sucesso} currículo(s) analisado(s) com IA.')
	# Mostra uma amostra do erro quando um ou mais candidatos falharam.
	if erros:
		messages.error(request, f'{len(erros)} candidato(s) não puderam ser analisados. Detalhe: {erros[0]}')
	# Volta à lista para o recrutador revisar os resultados.
	return redirect('vagas:index')


@require_POST
def sugerir_dados_vaga(request):
	# Lê o cargo escolhido no formulário de vaga.
	cargo_id = request.POST.get('cargo')
	# Exige um identificador numérico antes de consultar o banco.
	if not cargo_id or not cargo_id.isdecimal():
		return JsonResponse({'error': 'Selecione um cargo válido.'}, status=400)

	# Procura o cargo sem levantar exceção se ele não existir.
	cargo = Cargo.objects.filter(pk=cargo_id).first()
	# Devolve 404 quando o identificador não corresponde a um cargo cadastrado.
	if cargo is None:
		return JsonResponse({'error': 'O cargo selecionado não foi encontrado.'}, status=404)
	# Evita chamar o serviço de IA sem credenciais configuradas.
	if not settings.GROQ_API_KEY:
		return JsonResponse(
			{'error': 'Sugestão indisponível: configure GROQ_API_KEY no arquivo .env.'},
			status=503,
		)

	# Protege a chamada ao serviço de salários contra erros do provedor.
	try:
		# Solicita dados usando nome, nível e informações já registradas no cargo.
		sugestao = sugerir_salarios(
			cargo.nome,
			cargo.nivel,
			(
				f'{cargo.descricao}\n'
				f'Salário-base atual: R$ {cargo.salario_base}. '
				f'Salário de mercado cadastrado: {cargo.salario_mercado or "não informado"}.'
			),
		)
	# Registra a falha e responde sem expor dados internos ao navegador.
	except Exception:
		logger.exception('Falha ao gerar sugestão de vaga com IA para o cargo %s.', cargo.pk)
		return JsonResponse(
			{'error': 'Não foi possível gerar os dados da vaga. Tente novamente.'},
			status=502,
		)

	# Obtém departamentos oficiais ligados ao cargo e organiza os nomes alfabeticamente.
	departamentos = list(
		Cargo_Departamento.objects.filter(cargo=cargo)
		.order_by('departamento__nome')
		.values_list('departamento__nome', flat=True)
	)
	# Devolve os valores sugeridos para o formulário preencher campos relacionados.
	return JsonResponse({
		'titulo': cargo.nome,
		'salario': sugestao['salario_base'],
		'comentarios': sugestao['descricao'],
		'departamentos': departamentos,
	})


# Remove um candidato quando a requisição de rejeição é enviada por POST.
def candidato_rejeitar(request, pk):
	# Busca o candidato ou retorna 404 quando o identificador não existe.
	candidato = get_object_or_404(Candidato, pk=pk)
	# Evita excluir registros durante uma requisição GET simples.
	if request.method == 'POST':
		candidato.delete()
	# Volta à listagem depois da ação, inclusive se o método não era POST.
	return redirect('vagas:index')


# Converte um candidato em registro de colaborador e encerra sua candidatura.
def candidato_converter(request, pk):
	# Busca a pessoa que será convertida ou retorna 404.
	candidato = get_object_or_404(Candidato, pk=pk)
	# Reutiliza um salário correspondente ou cria um registro para hoje.
	salario, _ = Salario.objects.get_or_create(
		valor=candidato.pretensao_salarial,
		data_inicio=date.today(),
		defaults={'data_fim': None},
	)
	# Cria o novo colaborador copiando dados disponíveis do candidato.
	Colaborador.objects.create(
		nome=candidato.nome,
		cpf=f'{candidato.pk:011d}',
		email=candidato.email,
		data_admissao=date.today(),
		data_nascimento=date(1900, 1, 1),
		telefone=candidato.telefone[:15],
		cargo=candidato.cargo,
		salario=salario,
	)
	# Remove a candidatura depois de criar o registro de colaborador.
	candidato.delete()
	# Abre a listagem de colaboradores para confirmar a conversão.
	return redirect('colaboradores:index')


# Exibe e salva o formulário para criar uma vaga geral.
def recrutamento_geral_create(request):
	# Preenche o formulário com POST ou mostra um formulário vazio.
	form = RecrutamentoGeralForm(request.POST or None)
	# Salva somente quando o formulário foi enviado e validado.
	if request.method == 'POST' and form.is_valid():
		# Persiste a vaga usando as regras do formulário.
		vaga = form.save()
		# Registra uma atividade para manter o painel atualizado.
		Atividade.objects.create(mensagem=f"Nova vaga adicionada: {vaga.titulo} · {vaga.departamento} · R$ {vaga.salario:.2f}", categoria='Vagas')
		# Volta à lista para mostrar a vaga recém-criada.
		return redirect('vagas:index')
	# Renderiza o formulário e informa se há cargos para selecionar.
	return render(request, 'recrutamento/nova_vaga.html', {
		'form': form,
		'has_cargos': form.fields['cargo'].queryset.exists(),
		'has_departamentos': Departamento.objects.exists(),
	})


# Exibe e salva alterações em uma vaga existente.
def recrutamento_geral_update(request, pk):
	# Localiza a vaga que será editada ou retorna 404.
	vaga = get_object_or_404(RecrutamentoGeral, pk=pk)
	# Preenche o formulário com os dados enviados ou com os valores atuais.
	form = RecrutamentoGeralForm(request.POST or None, instance=vaga)
	# Persiste as alterações apenas em um POST válido.
	if request.method == 'POST' and form.is_valid():
		# Salva e atualiza o objeto após passar pelas regras do formulário.
		vaga = form.save()
		# Registra a alteração no painel de atividade.
		Atividade.objects.create(mensagem=f"Vaga alterada: {vaga.titulo} · Status: {vaga.status}", categoria='Vagas')
		# Retorna à lista depois de concluir a edição.
		return redirect('vagas:index')
	# Renderiza a mesma página do formulário com os dados de edição.
	return render(request, 'recrutamento/nova_vaga.html', {
		'form': form,
		'vaga': vaga,
		'edicao': True,
		'has_cargos': form.fields['cargo'].queryset.exists(),
		'has_departamentos': Departamento.objects.exists(),
	})


# Registra e executa a exclusão de uma vaga enviada por POST.
def recrutamento_geral_delete(request, pk):
	# Busca a vaga para registrar seus dados antes de removê-la.
	vaga = get_object_or_404(RecrutamentoGeral, pk=pk)
	# Evita excluir uma vaga em uma visita GET.
	if request.method == 'POST':
		# Registra a remoção no histórico de atividades antes de apagar o registro.
		Atividade.objects.create(mensagem=f"Vaga excluída: {vaga.titulo} · {vaga.departamento}", categoria='Vagas')
		# Remove a vaga depois do registro da atividade.
		vaga.delete()
	# Volta à listagem após a tentativa de exclusão.
	return redirect('vagas:index')

# Exibe ou salva métricas de recrutamento vinculadas a um departamento.
def recrutamento_por_departamento_create(request):
	# Carrega dados enviados ou prepara um formulário vazio.
	form = RecrutamentoPorDepartamentoForm(request.POST or None)
	# Salva quando há envio POST e os campos são válidos.
	if request.method == 'POST' and form.is_valid():
		form.save()
		# Retorna à lista para mostrar o registro concluído.
		return redirect('vagas:index')
	# Mostra o formulário inicial ou seus erros de validação.
	return render(request, 'recrutamento/recrutamento_form.html', {'form': form})

# Exibe ou salva métricas de recrutamento vinculadas a um colaborador.
def recrutamento_por_colaborador_create(request):
	# Carrega dados enviados ou prepara um formulário vazio.
	form = RecrutamentoPorColaboradorForm(request.POST or None)
	# Salva quando há envio POST e os campos são válidos.
	if request.method == 'POST' and form.is_valid():
		form.save()
		# Retorna à lista depois de salvar o registro.
		return redirect('vagas:index')
	# Mostra o formulário inicial ou seus erros de validação.
	return render(request, 'recrutamento/recrutamento_form.html', {'form': form})

# Exibe ou salva um relatório associado a um currículo.
def relatorio_do_curriculo_create(request):
	# Carrega dados enviados ou prepara um formulário vazio.
	form = RelatorioDoCurriculoForm(request.POST or None)
	# Salva quando há envio POST e os campos são válidos.
	if request.method == 'POST' and form.is_valid():
		form.save()
		# Retorna à lista após concluir o relatório.
		return redirect('vagas:index')
	# Mostra o formulário vazio ou os erros de validação.
	return render(request, 'recrutamento/recrutamento_form.html', {'form': form})