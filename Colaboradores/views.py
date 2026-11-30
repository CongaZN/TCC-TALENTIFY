# Importa consultas avançadas para combinar filtros de nome e cargo.
from django.db import models
# Fornece atalhos para mostrar páginas, redirecionar e localizar registros.
from django.shortcuts import render, redirect, get_object_or_404
# Reaproveita o modelo de cargo para exibir valores salariais nos formulários.
from Cargos_Salarios.models import Cargo
# Importa os registros principais administrados por este app.
from .models import Colaborador, Bonificacao, Curriculo
# Importa os formulários que validam os dados recebidos.
from .forms import ColaboradorForm, BonificacaoForm, CurriculoForm


# Monta a listagem de colaboradores e os resumos de dados da página.
def index(request):
	# Lê o termo digitado e remove espaços externos antes da busca.
	termo = request.GET.get('q', '').strip()
	# Carrega cargo e salário junto com cada pessoa para reduzir consultas posteriores.
	colaboradores = Colaborador.objects.select_related('cargo', 'salario').all()
	# Filtra apenas quando existe um termo de busca informado.
	if termo:
		# Procura texto parcial sem diferenciar maiúsculas em nome ou cargo.
		colaboradores = colaboradores.filter(
			models.Q(nome__icontains=termo) |
			models.Q(cargo__nome__icontains=termo)
		)
	# Carrega bonificações para a área de histórico da página.
	bonificacoes = Bonificacao.objects.all()
	# Carrega currículos para permitir navegação e ações no painel.
	curriculos = Curriculo.objects.all()
	# Obtém anos de admissão distintos em ordem decrescente para filtros.
	anos_admissao = (
		Colaborador.objects.dates('data_admissao', 'year', order='DESC')
	)
	# Renderiza a página com resultados, filtros e contagens resumidas.
	return render(request, 'colaboradores/main.html', {
		# Entrega a consulta de pessoas, já filtrada se houve termo.
		'colaboradores': colaboradores,
		# Preserva o texto de busca no campo da interface.
		'termo': termo,
		# Conta todos os registros para mostrar o total geral.
		'total_colaboradores': Colaborador.objects.count(),
		# Conta colaboradores ativos para os indicadores da página.
		'colaboradores_ativos': Colaborador.objects.filter(status=True).count(),
		# Conta colaboradores inativos separadamente dos ativos.
		'colaboradores_inativos': Colaborador.objects.filter(status=False).count(),
		# Entrega bonificações para o histórico apresentado.
		'bonificacoes': bonificacoes,
		# Entrega currículos disponíveis para a interface.
		'curriculos': curriculos,
		# Entrega anos distintos para opções de filtro.
		'anos_admissao': anos_admissao,
	})


# Exibe e salva o formulário para incluir um novo colaborador.
def colaborador_create(request):
	# Carrega dados enviados e arquivos ou prepara um formulário vazio.
	form = ColaboradorForm(request.POST or None, request.FILES or None)
	# Prepara os salários de cargos para que o formulário atualize o campo de referência.
	cargos_salarios = [
		{'id': cargo.pk, 'salario': str(cargo.salario_base)}
		for cargo in Cargo.objects.all()
	]
	# Só salva quando a requisição é POST e os campos são válidos.
	if request.method == 'POST' and form.is_valid():
		form.save()
		# Volta à listagem para mostrar a nova pessoa cadastrada.
		return redirect('colaboradores:index')
	# Exibe o formulário e os dados auxiliares de salário por cargo.
	return render(request, 'colaboradores/novo.html', {
		'form': form,
		'cargos_salarios': cargos_salarios,
	})


# Exibe e salva alterações em um colaborador existente.
def colaborador_update(request, pk):
	# Busca o registro ou responde 404 se não existir.
	obj = get_object_or_404(Colaborador, pk=pk)
	# Preenche o formulário com valores enviados e dados existentes.
	form = ColaboradorForm(request.POST or None, request.FILES or None, instance=obj)
	# Prepara os valores salariais para os cargos disponíveis.
	cargos_salarios = [
		{'id': cargo.pk, 'salario': str(cargo.salario_base)}
		for cargo in Cargo.objects.all()
	]
	# Persiste as alterações apenas em um envio POST válido.
	if request.method == 'POST' and form.is_valid():
		form.save()
		# Volta à listagem após atualizar os dados da pessoa.
		return redirect('colaboradores:index')
	# Exibe os valores atuais e auxiliares enquanto a edição não foi concluída.
	return render(request, 'colaboradores/novo.html', {
		'form': form,
		'colaborador': obj,
		'cargos_salarios': cargos_salarios,
	})


# Confirma e executa a exclusão de um colaborador.
def colaborador_delete(request, pk):
	# Localiza a pessoa ou retorna 404 quando a chave não existe.
	obj = get_object_or_404(Colaborador, pk=pk)
	# Só apaga depois de receber confirmação pelo método POST.
	if request.method == 'POST':
		obj.delete()
		# Volta à lista depois da exclusão.
		return redirect('colaboradores:index')
	# Exibe confirmação antes de remover o registro.
	return render(request, 'colaboradores/excluir.html', {'colaborador': obj})



# Exibe e salva o formulário de uma bonificação.
def bonificacao_create(request):
	# Carrega os valores enviados ou inicia o formulário vazio.
	form = BonificacaoForm(request.POST or None)
	# Grava apenas quando o envio POST passou pelas validações.
	if request.method == 'POST' and form.is_valid():
		form.save()
		# Volta à listagem após registrar a bonificação.
		return redirect('colaboradores:index')
	# Mostra o formulário ou os erros de validação.
	return render(request, 'colaboradores/bonificacao_form.html', {'form': form})


# Confirma e remove uma bonificação existente.
def bonificacao_delete(request, pk):
	# Busca a bonificação ou retorna 404 quando o registro não existe.
	obj = get_object_or_404(Bonificacao, pk=pk)
	# Só remove o registro depois de confirmação por POST.
	if request.method == 'POST':
		obj.delete()
		# Retorna à lista depois da exclusão.
		return redirect('colaboradores:index')
	# Pede confirmação antes de apagar a bonificação.
	return render(request, 'colaboradores/bonificacao_confirm_delete.html', {'bonificacao': obj})



# Exibe e salva um arquivo de currículo associado a um colaborador.
def curriculo_create(request):
	# Lê dados e arquivo enviados ou inicia o formulário vazio.
	form = CurriculoForm(request.POST or None, request.FILES or None)
	# Salva arquivo e vínculo somente em POST validado.
	if request.method == 'POST' and form.is_valid():
		form.save()
		# Volta à listagem após registrar o currículo.
		return redirect('colaboradores:index')
	# Mostra o formulário ou seus erros de validação.
	return render(request, 'colaboradores/curriculo_form.html', {'form': form})


# Confirma e remove um registro de currículo.
def curriculo_delete(request, pk):
	# Localiza o arquivo ou retorna 404 se o identificador não existir.
	obj = get_object_or_404(Curriculo, pk=pk)
	# Exclui o registro somente depois de uma confirmação POST.
	if request.method == 'POST':
		obj.delete()
		# Volta à listagem depois de apagar o registro.
		return redirect('colaboradores:index')
	# Exibe uma confirmação antes de remover o currículo.
	return render(request, 'colaboradores/curriculo_confirm_delete.html', {'curriculo': obj})
