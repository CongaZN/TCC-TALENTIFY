// Aplica preferências visuais guardadas localmente antes de interações da página.
(() => {
    // Usa a raiz do documento para compartilhar preferências com todo o CSS.
    const root = document.documentElement;
    // Lê uma cópia local de preferências sem impedir o carregamento se o acesso falhar.
    const saved = (() => {
        try {
            // Converte o JSON salvo no navegador em um objeto de preferências.
            return JSON.parse(localStorage.getItem('talentify-preferencias') || '{}');
        } catch (error) {
            // Usa preferências vazias quando o armazenamento não está disponível ou contém JSON inválido.
            return {};
        }
    })();

    // Converte as preferências salvas em atributos entendidos pelas folhas de estilo.
    const applyTheme = (preferences) => {
        // Seleciona o tema claro ou escuro conforme a escolha salva.
        root.dataset.appTheme = preferences.modo_escuro ? 'dark' : 'light';
        // Seleciona o esquema de contraste conforme a escolha salva.
        root.dataset.appContrast = preferences.modo_contraste ? 'high' : 'normal';
        // Usa tamanho médio quando não há escolha salva.
        root.dataset.appFontsize = preferences.tamanho_fonte || 'M';
    };

    // Aplica o estado recuperado ao documento atual.
    applyTheme(saved);
})();
