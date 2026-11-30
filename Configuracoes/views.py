# Obtém a classe de usuário definida pelo projeto, sem fixar um modelo específico.
from django.contrib.auth import get_user_model
# Fornece funções para renderizar, redirecionar e localizar registros.
from django.shortcuts import render, redirect, get_object_or_404
# Importa modelos de configurações globais e pessoais.
from .models import Configuracao, ConfiguracaoUsuario
# Importa formulários que validam os dados enviados.
from .forms import ConfiguracaoForm, ConfiguracaoUsuarioForm

# Define valores usados quando uma preferência global ainda não foi salva.
PREFERENCE_DEFAULTS = {
    'modo_escuro': 'false',
    'alto_contraste': 'false',
    'tamanho_fonte': 'medio',
    'receber_notificacoes': 'true',
    'alertas_atividade': 'true',
    'exibir_dados_resumidos': 'true',
}


# Mostra preferências globais com valores padrão quando ainda não existem.
def index(request):
    # Carrega todos os pares de configuração armazenados.
    configs = Configuracao.objects.all()
    # Prepara valores convertidos para o template usar diretamente.
    preferences = {}
    
    # Percorre preferências conhecidas para incluir valores salvos ou padrão.
    for key, default in PREFERENCE_DEFAULTS.items():
        # Procura o valor global desta chave, se já existir.
        config = Configuracao.objects.filter(chave=key).first()
        # Converte booleanos para bool, mas preserva valores de texto como tamanho de fonte.
        if config:
            val = config.valor.lower()
            # Deixa o template comparar booleanos sem alterar opções textuais.
            preferences[key] = (val == 'true') if val in ['true', 'false'] else config.valor
        else:
            # Aplica o padrão com a mesma conversão usada nos valores salvos.
            preferences[key] = (default == 'true') if default in ['true', 'false'] else default

    # Renderiza a página com os registros e valores prontos para exibição.
    return render(request, 'configuracoes/configuracoes.html', {'configs': configs, 'preferences': preferences})


# Atualiza uma preferência global enviada pela interface.
def preference_toggle(request):
    # Só aceita alterações enviadas por formulário POST.
    if request.method == 'POST':
        # Lê qual preferência a interface quer atualizar.
        key = request.POST.get('chave')
        # Lê valor explícito para seletores, quando houver.
        new_value = request.POST.get('valor')
        
        # Ignora chaves que não estão na lista conhecida pelo aplicativo.
        if key in PREFERENCE_DEFAULTS:
            # Recupera o valor atual para inverter uma opção do tipo toggle.
            config = Configuracao.objects.filter(chave=key).first()
            
            # Usa o valor enviado diretamente em controles como seletor de fonte.
            if new_value:
                final_val = new_value
            else:
                # Quando o controle não envia valor, inverte o estado booleano salvo ou padrão.
                current_value = config.valor.lower() == 'true' if config else PREFERENCE_DEFAULTS[key] == 'true'
                final_val = str(not current_value).lower()

            # Cria a configuração ou atualiza seu valor existente.
            Configuracao.objects.update_or_create(
                chave=key,
                defaults={'valor': final_val},
            )
            
            # Volta à página depois de processar ou ignorar a chave enviada.
    return redirect('configuracoes:index')


# Exibe e salva preferências pessoais de uma conta ou sessão visitante.
def configuracoes_view(request):
    # Usa a conta autenticada quando existe; caso contrário, prepara identidade de sessão.
    usuario = request.user if request.user.is_authenticated else None
    # Cria ou localiza uma conta vinculada à sessão se não houver usuário autenticado.
    if usuario is None:
        # Tenta reutilizar identificadores temporários já guardados na sessão.
        session_id = request.session.get('usuario_id')
        session_nome = request.session.get('usuario_nome')
        # Se não existe identificação, cria uma sessão e um nome temporário.
        if session_id is None or not session_nome:
            # Garante que a sessão tenha chave antes de derivar o usuário visitante.
            if request.session.session_key is None:
                request.session.create()
            session_id = request.session.session_key
            session_nome = f'visitante_{session_id[:12]}'
        # Usa o modelo de autenticação configurado pelo projeto.
        User = get_user_model()
        # Reutiliza ou cria uma conta local para vincular suas preferências.
        usuario, _ = User.objects.get_or_create(
            username=session_nome,
            defaults={'email': f'config-{session_id}@local.invalid'},
        )
    # Garante que a conta tenha um registro de preferências associado.
    configuracao, _ = ConfiguracaoUsuario.objects.get_or_create(usuario=usuario)
    # Processa alterações somente quando um formulário foi enviado.
    if request.method == 'POST':
        # Valida os campos e associa o formulário às preferências atuais.
        form = ConfiguracaoUsuarioForm(request.POST, instance=configuracao)
        # Persiste as opções após validação bem-sucedida.
        if form.is_valid():
            form.save()
            # Redireciona após salvar para evitar reenvio do mesmo POST.
            return redirect('configuracoes:index')
    else:
        # Mostra os valores existentes quando a página é aberta por GET.
        form = ConfiguracaoUsuarioForm(instance=configuracao)
    # Renderiza as opções ou os erros de validação.
    return render(request, 'configuracoes/configuracoes.html', {'form': form})


# Exibe e salva uma configuração global.
def configuracao_create(request):
    # Carrega dados enviados ou cria um formulário vazio.
    form = ConfiguracaoForm(request.POST or None)
    # Persiste a configuração somente em POST validado.
    if request.method == 'POST' and form.is_valid():
        form.save()
        # Volta à lista de configurações após salvar.
        return redirect('configuracoes:index')
    # Mostra o formulário inicial ou seus erros.
    return render(request, 'configuracoes/configuracao_form.html', {'form': form})


# Exibe e salva alterações em uma configuração global existente.
def configuracao_update(request, pk):
    # Busca a configuração ou retorna 404 quando a chave não existe.
    obj = get_object_or_404(Configuracao, pk=pk)
    # Preenche o formulário com valores enviados ou atuais.
    form = ConfiguracaoForm(request.POST or None, instance=obj)
    # Atualiza o registro somente depois de validar um POST.
    if request.method == 'POST' and form.is_valid():
        form.save()
        # Volta à listagem depois da atualização.
        return redirect('configuracoes:index')
    # Exibe os valores atuais ou erros de validação.
    return render(request, 'configuracoes/configuracao_form.html', {'form': form, 'configuracao': obj})


# Confirma e executa a exclusão de uma configuração global.
def configuracao_delete(request, pk):
    # Localiza a configuração ou retorna 404 se não existir.
    obj = get_object_or_404(Configuracao, pk=pk)
    # Exclui apenas após confirmação enviada por POST.
    if request.method == 'POST':
        obj.delete()
        # Volta à listagem após remover o registro.
        return redirect('configuracoes:index')
    # Mostra a confirmação antes de apagar.
    return render(request, 'configuracoes/configuracao_confirm_delete.html', {'configuracao': obj})