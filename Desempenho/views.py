# Calcula médias de avaliações para montar os indicadores do painel.
from django.db.models import Avg
# Fornece atalhos para exibir páginas, redirecionar e localizar registros.
from django.shortcuts import render, redirect, get_object_or_404
# Importa colaboradores para contar pessoas avaliadas.
from Colaboradores.models import Colaborador
# Importa cargos para agrupar médias de avaliações.
from Cargos_Salarios.models import Cargo
# Importa modelos de avaliação em níveis diferentes.
from .models import DesempenhoGeral, DesempenhoPorDepartamento, DesempenhoPorColaborador
# Importa formulários que validam os dados enviados.
from .forms import DesempenhoGeralForm, DesempenhoPorDepartamentoForm, DesempenhoPorColaboradorForm


# Monta os registros e indicadores apresentados na página de desempenho.
def index(request):
	# Carrega avaliações médias de toda a organização.
	gerais = DesempenhoGeral.objects.all()
	# Carrega avaliações médias agrupadas por departamento.
	por_depto = DesempenhoPorDepartamento.objects.all()
	# Carrega avaliações individuais junto dos dados usados na página.
	por_colaborador = DesempenhoPorColaborador.objects.select_related('colaborador', 'colaborador__cargo').all()
	# Conta colaboradores ativos para calcular a taxa de conclusão.
	total_colaboradores = Colaborador.objects.filter(status=True).count()
	# Conta quantas pessoas distintas já receberam avaliação.
	colaboradores_avaliados = por_colaborador.values('colaborador_id').distinct().count()
	# Calcula a proporção de pessoas avaliadas e usa zero quando não há equipe ativa.
	taxa_conclusao = (colaboradores_avaliados / total_colaboradores * 100) if total_colaboradores else 0
	# Calcula a média das notas individuais para o indicador geral.
	media_desempenho = por_colaborador.aggregate(media=Avg('pontuacao'))['media']
	# Agrupa as notas por cargo e converte as médias para números do gráfico.
	medias_por_cargo = {
		avaliacao['colaborador__cargo_id']: float(avaliacao['media'])
		for avaliacao in DesempenhoPorColaborador.objects.values(
			'colaborador__cargo_id',
		).annotate(
			media=Avg('pontuacao'),
		)
		if avaliacao['media'] is not None
	}
	# Prepara uma linha para cada cargo, inclusive os que ainda não têm avaliações.
	medias_cargos = [
		{
			'id': cargo['id'],
			'cargo': cargo['nome'],
			'media': medias_por_cargo.get(cargo['id']),
		}
		for cargo in Cargo.objects.order_by('nome').values('id', 'nome')
	]
	# Renderiza dados de tabela, indicadores e gráfico no template.
	return render(request, 'desempenho/main.html', {
		'gerais': gerais,
		'por_depto': por_depto,
		'por_colaborador': por_colaborador,
		'media_desempenho': media_desempenho,
		'taxa_conclusao': taxa_conclusao,
		'medias_cargos': medias_cargos,
		'tem_medias_cargos': bool(medias_por_cargo),
	})


# Exibe e salva uma avaliação de desempenho geral.
def desempenho_geral_create(request):
	# Carrega dados enviados ou cria um formulário vazio.
	form = DesempenhoGeralForm(request.POST or None)
	# Salva apenas depois de um POST validado.
	if request.method == 'POST' and form.is_valid():
		form.save()
		# Volta à página do painel após registrar a avaliação.
		return redirect('desempenho:index')
	# Mostra o formulário inicial ou seus erros de validação.
	return render(request, 'desempenho/desempenho_form.html', {'form': form})


# Exibe e salva uma avaliação média de departamento.
def desempenho_depto_create(request):
	# Carrega dados enviados ou prepara um formulário vazio.
	form = DesempenhoPorDepartamentoForm(request.POST or None)
	# Grava a avaliação apenas quando o envio POST é válido.
	if request.method == 'POST' and form.is_valid():
		form.save()
		# Retorna ao painel após salvar.
		return redirect('desempenho:index')
	# Exibe o formulário ou mensagens de validação.
	return render(request, 'desempenho/desempenho_depto_form.html', {'form': form})


# Exibe e salva uma avaliação individual de colaborador.
def desempenho_colaborador_create(request):
	# Carrega os valores enviados ou inicia o formulário vazio.
	form = DesempenhoPorColaboradorForm(request.POST or None)
	# Persiste os campos após validação bem-sucedida.
	if request.method == 'POST' and form.is_valid():
		form.save()
		# Volta à página principal de desempenho.
		return redirect('desempenho:index')
	# Mostra o formulário inicial ou seus erros.
	return render(request, 'desempenho/desempenho_colaborador_form.html', {'form': form})


# Exibe e salva alterações em uma avaliação individual.
def desempenho_colaborador_update(request, pk):
	# Busca a avaliação ou retorna 404 para uma chave inexistente.
	desempenho = get_object_or_404(DesempenhoPorColaborador, pk=pk)
	# Preenche o formulário com valores enviados ou com a avaliação atual.
	form = DesempenhoPorColaboradorForm(request.POST or None, instance=desempenho)
	# Atualiza o registro somente após um POST válido.
	if request.method == 'POST' and form.is_valid():
		form.save()
		# Retorna à página principal após salvar a edição.
		return redirect('desempenho:index')
	# Mostra o formulário com os dados do registro e informa que é edição.
	return render(request, 'desempenho/desempenho_colaborador_form.html', {
		'form': form,
		'editar': True,
	})


# Confirma e executa a exclusão de uma avaliação individual.
def desempenho_colaborador_delete(request, pk):
	# Localiza a avaliação ou retorna 404 quando ela não existe.
	desempenho = get_object_or_404(DesempenhoPorColaborador, pk=pk)
	# Exclui apenas após receber a ação por POST.
	if request.method == 'POST':
		desempenho.delete()
	# Volta ao painel depois da tentativa de exclusão.
	return redirect('desempenho:index')
