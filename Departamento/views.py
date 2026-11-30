# Registra falhas e eventos para diagnóstico no log da aplicação.
import logging

# Dá acesso às configurações, como a chave da API externa.
from django.conf import settings
# Importa respostas HTTP, JSON, busca 404, redirecionamento e renderização de páginas.
from django.http import HttpResponse, JsonResponse
# Fornece atalhos do Django para buscar objetos e montar respostas de página.
from django.shortcuts import get_object_or_404, redirect, render
# Limita a view de sugestão ao método POST.
from django.views.decorators.http import require_POST

# Importa a função que consulta a IA para sugerir uma descrição.
from .ai_service import gerar_descricao_departamento
# Importa o modelo proxy que representa os departamentos existentes.
from .models import Departamento

# Cria um registrador com o nome deste módulo para guardar erros identificáveis.
logger = logging.getLogger(__name__)


# Renderiza a página com departamentos ordenados pelo nome.
def pagina_departamentos(request):
    # Ordena a consulta para a lista aparecer de forma previsível.
    departamentos = Departamento.objects.all().order_by('nome')
    # Entrega a lista ao template que compõe a página.
    return render(request, 'Departamento/main.html', {'departamentos': departamentos})


# Devolve os departamentos como JSON para clientes que pedem dados, não HTML.
def listar_departamentos(request):
    # Seleciona apenas os campos necessários e materializa o resultado em lista.
    departamentos = list(Departamento.objects.values('id', 'nome', 'descricao'))
    # Usa uma chave de coleção clara para o cliente interpretar a resposta.
    return JsonResponse({'departamentos': departamentos})


# Só permite chamadas POST para não gerar sugestões por uma simples visita.
@require_POST
def sugerir_descricao_departamento(request):
    # Lê o nome enviado e remove espaços externos antes de validar.
    nome = request.POST.get('nome', '').strip()
    # Recusa nomes vazios ou maiores do que o limite previsto para o campo.
    if not nome or len(nome) > 100:
        return JsonResponse({'error': 'Informe um departamento com até 100 caracteres.'}, status=400)
    # Evita consultar a API quando falta a credencial do serviço.
    if not settings.GROQ_API_KEY:
        # Retorna indisponibilidade de serviço sem expor detalhes internos.
        return JsonResponse(
            {'error': 'Sugestão indisponível: configure GROQ_API_KEY no arquivo .env.'},
            status=503,
        )

    # Chama o serviço externo dentro de uma proteção contra falhas de rede ou resposta.
    try:
        # Gera a descrição usando o nome já validado.
        descricao = gerar_descricao_departamento(nome)
    # Captura falhas para registrar detalhes no servidor e responder com mensagem simples.
    except Exception:
        # Mantém o erro completo no log para facilitar investigação técnica.
        logger.exception('Falha ao gerar descrição para o departamento %s.', nome)
        # Informa ao cliente que a dependência externa não completou a solicitação.
        return JsonResponse(
            {'error': 'Não foi possível gerar a descrição. Tente novamente.'},
            status=502,
        )

    # Devolve somente a descrição para o formulário preencher o campo apropriado.
    return JsonResponse({'descricao': descricao})


# Exibe o formulário HTML e cria um novo departamento quando ele é enviado.
def novo_departamento(request):
    # Mantém o nome vazio ao abrir um formulário novo.
    nome = ''
    # Mantém a descrição vazia até que a pessoa a informe.
    descricao = ''
    # Reserva um valor para mensagens de validação apresentadas ao template.
    erro = ''

    # Processa dados somente quando o navegador envia o formulário.
    if request.method == 'POST':
        # Lê o nome e remove espaços que não façam parte do conteúdo.
        nome = request.POST.get('nome', '').strip()
        # Lê a descrição e remove espaços externos.
        descricao = request.POST.get('descricao', '').strip()
        # O nome é obrigatório para identificar o departamento.
        if not nome:
            # Prepara uma mensagem para a pessoa corrigir o formulário.
            erro = 'O nome do departamento é obrigatório.'
            # Reexibe os dados informados e marca a resposta como inválida.
            return render(
                request,
                'Departamento/novo.html',
                {'nome': nome, 'descricao': descricao, 'erro': erro},
                status=400,
            )

        # Cria o registro somente depois de validar o campo obrigatório.
        Departamento.objects.create(nome=nome, descricao=descricao)
        # Retorna à listagem para mostrar o novo registro.
        return redirect('departamento:pagina')

    # Mostra o formulário inicial quando a requisição é GET.
    return render(
        request,
        'Departamento/novo.html',
        {'nome': nome, 'descricao': descricao, 'erro': erro},
    )


# Cria um departamento por uma interface que espera respostas JSON.
def criar_departamento(request):
    # Exige POST porque esta operação grava dados no banco.
    if request.method != 'POST':
        return JsonResponse({'erro': 'Use o método POST.'}, status=405)

    # Lê o nome enviado e remove espaços externos.
    nome = request.POST.get('nome', '').strip()
    # Lê a descrição enviada e remove espaços externos.
    descricao = request.POST.get('descricao', '').strip()
    # Não cria registros sem o nome que os identifica.
    if not nome:
        return JsonResponse({'erro': 'O nome é obrigatório.'}, status=400)

    # Grava o novo departamento depois das validações.
    departamento = Departamento.objects.create(nome=nome, descricao=descricao)
    # Retorna os dados criados e status 201 para sinalizar criação bem-sucedida.
    return JsonResponse(
        {'id': departamento.id, 'nome': departamento.nome, 'descricao': departamento.descricao},
        status=201,
    )


# Exibe ou salva alterações de um departamento identificado pelo endereço.
def editar_departamento(request, pk):
    # Busca o registro ou responde 404 quando a chave não existe.
    departamento = get_object_or_404(Departamento, pk=pk)
    # Um GET apenas exibe o formulário já preenchido.
    if request.method == 'GET':
        return render(
            request,
            'Departamento/editar.html',
            {
                'departamento': departamento,
                'nome': departamento.nome,
                'descricao': departamento.descricao,
            },
        )
    # Só aceita GET para ler ou POST para atualizar os dados.
    if request.method != 'POST':
        return JsonResponse({'erro': 'Use o método GET ou POST.'}, status=405)

    # Lê o novo nome e remove espaços externos.
    nome = request.POST.get('nome', '').strip()
    # Lê a nova descrição e remove espaços externos.
    descricao = request.POST.get('descricao', '').strip()
    # Detecta se a chamada veio de uma atualização assíncrona do navegador.
    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
    # O registro continua inválido se o nome estiver vazio.
    if not nome:
        # Guarda uma mensagem única para as duas formas de resposta.
        erro = 'O nome do departamento é obrigatório.'
        # Responde em JSON quando a página enviou uma chamada AJAX.
        if is_ajax:
            return JsonResponse({'erro': erro}, status=400)
        # Caso contrário, reexibe o formulário HTML com o erro e status 400.
        return render(
            request,
            'Departamento/editar.html',
            {
                'departamento': departamento,
                'nome': nome,
                'descricao': descricao,
                'erro': erro,
            },
            status=400,
        )

    # Atualiza o nome do objeto que já foi carregado do banco.
    departamento.nome = nome
    # Atualiza a descrição do mesmo registro.
    departamento.descricao = descricao
    # Persiste as alterações no banco.
    departamento.save()

    # Formulários comuns voltam à página de listagem após salvar.
    if not is_ajax:
        return redirect('departamento:pagina')
    # Chamadas AJAX recebem os dados atualizados para modificar a interface.
    return JsonResponse(
        {'id': departamento.id, 'nome': departamento.nome, 'descricao': departamento.descricao}
    )


# Apaga um departamento apenas após uma requisição de alteração POST.
def excluir_departamento(request, pk):
    # Evita exclusões disparadas por visitas ou links GET.
    if request.method != 'POST':
        return JsonResponse({'erro': 'Use o método POST.'}, status=405)

    # Procura o item ou devolve 404 se ele não existir.
    departamento = get_object_or_404(Departamento, pk=pk)
    # Remove o registro após confirmar que a requisição usa o método aceito.
    departamento.delete()
    # Responde sem corpo, indicando que a exclusão foi concluída.
    return HttpResponse(status=204)