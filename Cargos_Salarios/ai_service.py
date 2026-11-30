# Converte a resposta JSON estruturada da IA em dados Python.
import json

# Lê chave e modelo configurados no projeto Django.
from django.conf import settings
# Cria o cliente usado para chamar a API da Groq.
from groq import Groq
# Declara e valida os campos esperados na resposta estruturada.
from pydantic import BaseModel, Field


# Descreve os valores salariais e o texto que a sugestão precisa conter.
class SugestaoSalarial(BaseModel):
    # Exige valor positivo e dentro da capacidade do campo do banco.
    salario_base: float = Field(gt=0, le=99999999.99)
    # Exige uma referência de mercado positiva e com limite conhecido.
    salario_mercado: float = Field(gt=0, le=99999999.99)
    # Exige uma descrição não vazia e limitada para uso interno.
    descricao: str = Field(min_length=1, max_length=5000)


# Solicita uma descrição e duas referências salariais para um cargo.
def sugerir_salarios(nome: str, nivel: str, descricao: str) -> dict:
    # Lê a chave sem falhar se a configuração estiver ausente.
    api_key = getattr(settings, 'GROQ_API_KEY', None)
    # Interrompe antes da chamada quando não há credencial.
    if not api_key:
        raise RuntimeError('GROQ_API_KEY não configurada.')

    # Cria um cliente autenticado para a solicitação externa.
    client = Groq(api_key=api_key)
    # Usa o modelo configurado ou recorre a uma escolha padrão.
    model = getattr(settings, 'GROQ_MODEL', None) or 'openai/gpt-oss-120b'
    # Explica o formato obrigatório e inclui o esquema validável.
    system_prompt = (
        'Você é um consultor de remuneração para empresas brasileiras. '
        'Responda apenas com um objeto JSON válido seguindo este esquema: '
        f'{json.dumps(SugestaoSalarial.model_json_schema(), ensure_ascii=False)}'
    )
    # Envia cargo, nível e descrição como contexto para estimar valores coerentes.
    user_prompt = f"""
Gere uma descrição profissional para o cargo e estime duas referências mensais de remuneração em reais (BRL) no Brasil.

Cargo: {nome}
Nível informado: {nivel or 'não informado'}
Descrição: {descricao or 'não informada'}

Regras:
- descricao: resumo claro das principais responsabilidades e atribuições do cargo, adequado para cadastro interno.
- salario_base: recomendação de salário-base competitivo para a empresa.
- salario_mercado: estimativa de referência de mercado para cargo e nível comparáveis.
- Não inclua salário, benefícios ou requisitos não sustentados pelo nome, nível e descrição fornecidos na descrição gerada.
- Use valores numéricos positivos, sem símbolo monetário ou separador de milhar.
- Considere o nível e a descrição quando informados.
- Não afirme que consultou pesquisas, vagas ou fontes em tempo real.
- Se não houver dados suficientes, forneça uma estimativa geral razoável para o Brasil.
"""
    # Solicita uma resposta no formato de conversa estruturada.
    completion = client.chat.completions.create(
        # Escolhe o modelo usado para produzir a sugestão.
        model=model,
        # Separa instruções gerais do pedido com os dados do cargo.
        messages=[
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_prompt},
        ],
        # Pede JSON para que o resultado possa ser validado pelo esquema.
        response_format={'type': 'json_object'},
        # Reduz variação para respostas numéricas mais consistentes.
        temperature=0.2,
    )
    # Lê o texto produzido pela primeira escolha da resposta.
    content = completion.choices[0].message.content
    # Interrompe se a API não devolveu conteúdo para validar.
    if not content:
        raise RuntimeError('A IA não retornou uma sugestão salarial.')

    # Valida campos, tipos e limites antes de devolver os dados ao chamador.
    return SugestaoSalarial.model_validate_json(content).model_dump()
