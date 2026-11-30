// Espera o HTML estar pronto para encontrar campos e ligar eventos com segurança.
document.addEventListener('DOMContentLoaded', () => {
    // Localiza o formulário de criação para obter dados e endereço de envio.
    const createForm = document.querySelector('#create-department-form');
    // Localiza o campo usado como entrada para a sugestão de IA.
    const departmentName = document.querySelector('#department-name');
    // Localiza o campo que receberá a descrição sugerida.
    const departmentDescription = document.querySelector('#department-description');
    // Localiza o botão que inicia a solicitação de descrição.
    const suggestDescriptionButton = document.querySelector('#suggest-department-description');
    // Localiza a área acessível que informa progresso ou erros.
    const departmentAiStatus = document.querySelector('#department-ai-status');

    // Só configura o botão quando a página atual contém a sugestão de IA.
    if (suggestDescriptionButton) {
        // Envia o pedido ao servidor quando a pessoa aciona o botão.
        suggestDescriptionButton.addEventListener('click', async () => {
            // Remove espaços externos para validar o nome de forma consistente.
            const nome = departmentName.value.trim();
            // Não consulta a IA se o campo necessário estiver vazio.
            if (!nome) {
                // Explica o que está faltando na própria interface.
                departmentAiStatus.textContent = 'Informe o nome do departamento para continuar.';
                // Move o foco para o campo que precisa de atenção.
                departmentName.focus();
                // Encerra o evento antes de iniciar uma chamada inválida.
                return;
            }

            // Evita vários pedidos simultâneos enquanto o servidor responde.
            suggestDescriptionButton.disabled = true;
            // Informa que a geração está em andamento.
            departmentAiStatus.textContent = 'A IA está preparando uma descrição para este departamento...';

            // Protege a chamada assíncrona para mostrar falhas sem quebrar a página.
            try {
                // Lê o token CSRF do formulário para autorizar o POST no Django.
                const csrfToken = createForm.querySelector('[name="csrfmiddlewaretoken"]').value;
                // Envia nome e token para a URL configurada no próprio formulário.
                const response = await fetch(createForm.dataset.descriptionUrl, {
                    // Usa POST porque a view recebe dados para gerar uma sugestão.
                    method: 'POST',
                    // Indica que os dados enviados estão codificados como formulário web.
                    headers: {'Content-Type': 'application/x-www-form-urlencoded'},
                    // Codifica os campos no formato aceito pelo servidor.
                    body: new URLSearchParams({csrfmiddlewaretoken: csrfToken, nome}),
                });
                // Converte a resposta JSON para ler descrição ou mensagem de erro.
                const result = await response.json();
                // Transforma respostas HTTP de falha em uma exceção para o catch.
                if (!response.ok) throw new Error(result.error || 'Não foi possível gerar a descrição.');

                // Coloca o texto sugerido no campo para revisão antes de salvar.
                departmentDescription.value = result.descricao;
                // Avisa que o texto foi gerado e deve ser conferido.
                departmentAiStatus.textContent = 'Sugestão gerada. Revise e edite a descrição antes de salvar.';
            // Exibe erros de rede ou mensagens de falha devolvidas pela view.
            } catch (error) {
                departmentAiStatus.textContent = error.message;
            // Executa sempre para permitir outra tentativa depois da resposta.
            } finally {
                // Reativa o botão após sucesso ou falha.
                suggestDescriptionButton.disabled = false;
            }
        });
    }

    // Envia um formulário e converte respostas do servidor em erros legíveis.
    async function sendForm(form) {
        // Faz POST para o endereço definido no próprio formulário.
        const response = await fetch(form.action, {
            // O método sinaliza que a operação pode alterar dados.
            method: 'POST',
            // Serializa campos do formulário para o formato esperado pela view.
            body: new URLSearchParams(new FormData(form)),
            // Informa à view que o cliente espera resposta de uma chamada AJAX.
            headers: {'X-Requested-With': 'XMLHttpRequest'},
        });
        // Resposta 204 não tem corpo JSON; outras respostas contêm dados.
        const result = response.status === 204 ? {} : await response.json();

        // Converte falhas HTTP em exceção para o chamador poder exibi-las.
        if (!response.ok) {
            throw new Error(result.erro || 'Não foi possível salvar as alterações.');
        }
    }

    // Localiza cada formulário de exclusão existente na lista.
    document.querySelectorAll('.delete-department-form').forEach((form) => {
        // Intercepta o envio para pedir confirmação sem recarregar de imediato.
        form.addEventListener('submit', async (event) => {
            // Deixa o JavaScript decidir se a exclusão será enviada.
            event.preventDefault();
            // Cancela quando a pessoa escolhe não excluir.
            if (!window.confirm('Deseja excluir este departamento?')) return;

            // Tenta apagar o item e atualiza a lista após a resposta.
            try {
                await sendForm(form);
                window.location.reload();
            // Mostra a falha sem ocultar o motivo recebido do servidor.
            } catch (requestError) {
                window.alert(requestError.message);
            }
        });
    });

});