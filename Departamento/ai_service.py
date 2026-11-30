# Faz a leitura do texto JSON devolvido pelo serviço externo.
import json

# Permite buscar chaves e configurações definidas no projeto Django.
from django.conf import settings
# Importa o cliente que conversa com a API de linguagem Groq.
from groq import Groq


# Pede à IA uma descrição curta e devolve apenas o texto validado.
def gerar_descricao_departamento(nome: str) -> str:
    # Lê a chave sem falhar caso a configuração ainda não exista.
    api_key = getattr(settings, 'GROQ_API_KEY', None)
    # Interrompe cedo para não tentar uma chamada sem credencial.
    if not api_key:
        raise RuntimeError('GROQ_API_KEY não configurada.')

    # Cria o cliente autenticado para enviar a solicitação à API.
    client = Groq(api_key=api_key)
    # Usa o modelo configurado ou um modelo padrão quando não há escolha explícita.
    model = getattr(settings, 'GROQ_MODEL', None) or 'openai/gpt-oss-120b'
    # Envia instruções e pedido em formato de conversa para o endpoint de chat.
    completion = client.chat.completions.create(
        # Informa qual modelo deve produzir a resposta.
        model=model,
        # Separa as regras gerais da tarefa específica pedida pelo usuário.
        messages=[
            {
                # Define regras que orientam a IA em todas as respostas desta chamada.
                'role': 'system',
                # Exige uma resposta JSON com o nome de campo esperado pelo código.
                'content': (
                    'Você auxilia no cadastro organizacional de empresas. '
                    'Retorne somente JSON válido com a chave descricao.'
                ),
            },
            {
                # Marca o conteúdo seguinte como pedido específico desta execução.
                'role': 'user',
                # Pede texto breve e limita invenções sobre a organização.
                'content': (
                    f'Escreva uma descrição profissional, clara e concisa para o departamento "{nome}". '
                    'Limite a 2 frases, descreva responsabilidades comuns e não invente dados específicos '
                    'sobre a empresa.'
                ),
            },
        ],
        # Solicita JSON para que o restante do código possa interpretá-lo com segurança.
        response_format={'type': 'json_object'},
        # Mantém respostas menos variadas e mais consistentes para uma descrição factual.
        temperature=0.2,
    )
    # Lê o conteúdo textual da primeira opção produzida pelo modelo.
    content = completion.choices[0].message.content
    # Trata respostas vazias antes de tentar convertê-las em JSON.
    if not content:
        raise RuntimeError('A IA não retornou uma descrição.')

    # Converte o JSON e extrai o campo solicitado.
    descricao = json.loads(content).get('descricao')
    # Rejeita campos ausentes, de outro tipo ou sem texto útil.
    if not isinstance(descricao, str) or not descricao.strip():
        raise RuntimeError('A IA retornou uma descrição inválida.')
    # Remove espaços externos para entregar uma descrição limpa.
    return descricao.strip()