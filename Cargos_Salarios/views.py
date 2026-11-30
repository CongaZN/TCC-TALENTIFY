# Registra falhas administrativas, como problemas na sugestão salarial externa.
import logging

# Fornece atalhos para renderizar, redirecionar e localizar registros.
from django.shortcuts import render, redirect, get_object_or_404
# Exibe mensagens temporárias após ações feitas pelo usuário.
from django.contrib import messages
# Permite tratar exclusões bloqueadas por relações protegidas no banco.
from django.db.models.deletion import ProtectedError
# Lê as configurações usadas para verificar a chave da API.
from django.conf import settings
# Cria respostas JSON para chamadas assíncronas.
from django.http import JsonResponse
# Restringe a sugestão de salário ao método POST.
from django.views.decorators.http import require_POST

# Importa os modelos usados nas páginas e nas operações de dados.
from .models import Cargo, Salario, Departamento, Salario_Departamento
# Importa formulários responsáveis por validar os dados recebidos.
from .forms import CargoForm, SalarioForm, DepartamentoForm
# Reaproveita o serviço que consulta a IA para estimar salários.
from .ai_service import sugerir_salarios

# Usa o nome do módulo para identificar mensagens no log.
logger = logging.getLogger(__name__)


# Monta a página principal com cargos, departamentos e períodos salariais.
def index(request):
	# Materializa cargos para reutilizar os dados ao calcular seus anos de vigência.
	cargos = list(Cargo.objects.all())
	# Separa os identificadores para buscar relações associadas em uma consulta.
	cargo_ids = [cargo.pk for cargo in cargos]
	# Busca os anos em que salários ligados aos departamentos de cada cargo vigoraram.
	anos_vigencia = Salario_Departamento.objects.filter(
		departamento__cargo_departamento__cargo_id__in=cargo_ids,
	).values_list(
		'departamento__cargo_departamento__cargo_id',
		'salario_base__data_inicio__year',
	).distinct()
	# Prepara um mapa de anos de vigência organizado pelo cargo.
	anos_por_cargo = {}
	# Agrupa cada ano distinto sob o identificador do cargo correspondente.
	for cargo_id, ano in anos_vigencia:
		anos_por_cargo.setdefault(cargo_id, set()).add(str(ano))
	# Prepara uma alternativa baseada no valor salarial quando não há vínculo direto.
	anos_por_valor = {}
	# Agrupa anos encontrados para cada valor salarial.
	for valor, ano in Salario.objects.values_list('valor', 'data_inicio__year'):
		anos_por_valor.setdefault(valor, set()).add(str(ano))
	# Acrescenta uma string de anos em cada cargo para o template exibir.
	for cargo in cargos:
		anos = anos_por_cargo.get(cargo.pk) or anos_por_valor.get(cargo.salario_base, set())
		cargo.anos_vigencia = ','.join(sorted(anos))
	# Carrega departamentos para apresentá-los junto aos cargos.
	departamentos = Departamento.objects.all()
	# Carrega salários para a tabela da página.
	salarios = Salario.objects.all()
	# Renderiza a página com os conjuntos de dados necessários.
	return render(request, 'Cargos_Salarios/main.html', {
		'Cargos': cargos,
		'Departamentos': departamentos,
		'Salarios': salarios,
	})


# Exibe o formulário de cargo e salva os dados quando forem válidos.
def cargo_create(request):
	# Carrega campos enviados ou prepara um formulário vazio.
	form = CargoForm(request.POST or None)
	# Só grava quando a pessoa enviou POST e passou nas validações.
	if request.method == 'POST' and form.is_valid():
		form.save()
		# Volta à tabela depois de criar o registro.
		return redirect('cargo_salario:index')
	# Exibe o formulário inicial ou seus erros de validação.
	return render(request, 'Cargos_Salarios/cargo_form.html', {'form': form})


@require_POST
def salary_suggestion(request):
	# Lê o nome do cargo enviado pelo formulário.
	nome = request.POST.get('nome', '')
	# Lê o nível profissional usado para estimar faixas comparáveis.
	nivel = request.POST.get('nivel', '')
	# Lê a descrição que dá contexto à sugestão.
	descricao = request.POST.get('descricao', '')
	# Recusa nomes vazios ou maiores que o limite previsto para o campo.
	if not isinstance(nome, str) or not nome.strip() or len(nome) > 100:
		return JsonResponse({'error': 'Informe um cargo com até 100 caracteres.'}, status=400)
	# Recusa níveis com tipo ou tamanho inesperados.
	if not isinstance(nivel, str) or len(nivel) > 50:
		return JsonResponse({'error': 'O nível informado é inválido.'}, status=400)
	# Limita a descrição antes de enviá-la ao serviço externo.
	if not isinstance(descricao, str) or len(descricao) > 5000:
		return JsonResponse({'error': 'A descrição deve ter até 5.000 caracteres.'}, status=400)
	# Evita chamadas externas quando a chave não está configurada.
	if not settings.GROQ_API_KEY:
		return JsonResponse(
			{'error': 'Sugestão indisponível: configure GROQ_API_KEY no arquivo .env.'},
			status=503,
		)

	# Captura falhas de provedor para retornar mensagem controlada.
	try:
		# Envia texto já validado para gerar salário-base, referência e descrição.
		sugestao = sugerir_salarios(nome.strip(), nivel, descricao)
	# Registra detalhes técnicos no servidor sem expô-los na resposta.
	except Exception:
		logger.exception('Falha ao gerar sugestão salarial com IA para o cargo %s.', nome)
		return JsonResponse(
			{'error': 'Não foi possível gerar a sugestão salarial. Tente novamente.'},
			status=502,
		)

	# Devolve o resultado validado como JSON para preencher o formulário.
	return JsonResponse(sugestao)


# Exibe e salva alterações em um cargo existente.
def cargo_update(request, pk):
	# Busca o registro ou devolve 404 se a chave não existir.
	obj = get_object_or_404(Cargo, pk=pk)
	# Preenche o formulário com dados enviados ou com os valores atuais.
	form = CargoForm(request.POST or None, instance=obj)
	# Atualiza o registro somente em envio POST válido.
	if request.method == 'POST' and form.is_valid():
		form.save()
		# Volta à lista depois de salvar as mudanças.
		return redirect('cargo_salario:index')
	# Mostra o formulário com dados atuais ou erros de validação.
	return render(request, 'Cargos_Salarios/cargo_form.html', {'form': form, 'Cargo': obj})


# Confirma e executa a exclusão de um cargo quando não há vínculos protegidos.
def cargo_delete(request, pk):
	# Busca o cargo ou responde 404 para uma chave inexistente.
	obj = get_object_or_404(Cargo, pk=pk)
	# Só tenta apagar quando a pessoa confirma por POST.
	if request.method == 'POST':
		# Trata vínculos protegidos sem interromper a resposta da página.
		try:
			obj.delete()
		# Mantém o cargo se algum candidato ainda depende dele.
		except ProtectedError:
			messages.error(request, 'Não é possível excluir este cargo porque ele está vinculado a um candidato.')
		# Retorna à tabela após sucesso ou erro de vínculo.
		return redirect('cargo_salario:index')
	# Pede confirmação antes de apagar quando a requisição é GET.
	return render(request, 'Cargos_Salarios/cargo_confirm_delete.html', {'Cargo': obj})



# Exibe o formulário de departamento e salva dados válidos.
def departamento_create(request):
	# Carrega dados enviados ou prepara o formulário vazio.
	form = DepartamentoForm(request.POST or None)
	# Persiste apenas em POST válido.
	if request.method == 'POST' and form.is_valid():
		form.save()
		# Volta à lista principal depois de salvar.
		return redirect('cargo_salario:index')
	# Exibe o formulário ou erros encontrados.
	return render(request, 'Cargos_Salarios/departamento_form.html', {'form': form})


# Exibe e salva alterações de um departamento existente.
def departamento_update(request, pk):
	# Busca o departamento ou responde 404 se ele não existir.
	obj = get_object_or_404(Departamento, pk=pk)
	# Preenche o formulário com os novos dados ou valores atuais.
	form = DepartamentoForm(request.POST or None, instance=obj)
	# Salva as alterações somente quando um POST é válido.
	if request.method == 'POST' and form.is_valid():
		form.save()
		# Retorna à página principal após salvar.
		return redirect('cargo_salario:index')
	# Reexibe o formulário com dados ou erros atuais.
	return render(request, 'Cargos_Salarios/departamento_form.html', {'form': form, 'Departamento': obj})


# Exibe o formulário e cria um novo registro de salário quando válido.
def salario_create(request):
	# Carrega os valores enviados ou inicia um formulário vazio.
	form = SalarioForm(request.POST or None)
	# Só grava depois de POST e validação bem-sucedida.
	if request.method == 'POST' and form.is_valid():
		form.save()
		# Volta à tabela depois de incluir o salário.
		return redirect('cargo_salario:index')
	# Mostra o formulário ou seus erros de validação.
	return render(request, 'Cargos_Salarios/salario_form.html', {'form': form})


# Exibe e salva mudanças em um salário já cadastrado.
def salario_update(request, pk):
	# Localiza o salário ou retorna 404 quando a chave não existe.
	obj = get_object_or_404(Salario, pk=pk)
	# Preenche o formulário com valores enviados ou os dados atuais.
	form = SalarioForm(request.POST or None, instance=obj)
	# Atualiza o registro somente se o envio POST for válido.
	if request.method == 'POST' and form.is_valid():
		form.save()
		# Volta à página principal depois da alteração.
		return redirect('cargo_salario:index')
	# Mostra o formulário com seus valores atuais ou erros.
	return render(request, 'Cargos_Salarios/salario_form.html', {'form': form, 'Salario': obj})


# Confirma e executa a exclusão de um registro salarial.
def salario_delete(request, pk):
	# Busca o salário ou retorna 404 se não houver registro correspondente.
	obj = get_object_or_404(Salario, pk=pk)
	# Apaga somente após confirmação enviada por POST.
	if request.method == 'POST':
		obj.delete()
		# Retorna à listagem depois de excluir.
		return redirect('cargo_salario:index')
	# Exibe a tela de confirmação antes de excluir.
	return render(request, 'Cargos_Salarios/salario_confirm_delete.html', {'Salario': obj})
