# Integra a leitura segura de currículos em PDF com a análise estruturada da Groq.
"""Integração da análise de currículos do Talentify com a Groq."""

# Converte a resposta JSON da IA para objetos Python.
import json
# Aguarda um intervalo curto entre tentativas de chamadas temporariamente indisponíveis.
import time

# Lê a chave e o modelo configurados no projeto Django.
from django.conf import settings
# Cria o cliente usado para chamar a API da Groq.
from groq import Groq
# Extrai texto de arquivos PDF para enviar à análise.
from pypdf import PdfReader
# Define e valida o formato esperado para os dados retornados pela IA.
from pydantic import BaseModel, Field


# Representa a conclusão e a evidência referente a um requisito da vaga.
class RequisitoAnalise(BaseModel):
    # Registra o texto do requisito que foi avaliado.
    requisito: str = Field(description="Requisito profissional da vaga avaliado.")
    # Restringe a resposta a estados que explicam o nível de correspondência.
    status: str = Field(description="Use atendido, parcialmente_atendido ou nao_identificado.")
    # Guarda a evidência do currículo ou informa que ela não foi encontrada.
    evidencia: str = Field(description="Trecho ou fato do currículo que sustenta a avaliação, ou informe que não foi encontrado.")


# Descreve os campos que uma análise de currículo precisa devolver.
class AnaliseCurriculo(BaseModel):
    # Limita a pontuação ao intervalo percentual permitido.
    match: float = Field(ge=0, le=100)
    # Guarda a síntese da aderência profissional à vaga.
    resumo: str = Field(description="Síntese detalhada em 4 a 6 frases da aderência profissional à vaga.")
    # Separa experiências relevantes para facilitar a leitura do recrutador.
    experiencias_relevantes: list[str] = Field(description="Experiências relevantes, citando cargo, período, atividades e resultados somente quando constarem no currículo.")
    # Lista competências sem inferir níveis que o documento não declara.
    competencias_tecnicas: list[str] = Field(description="Competências técnicas identificadas e o nível somente quando explicitamente informado.")
    # Reúne formação e certificados encontrados no documento.
    formacao_certificacoes: list[str] = Field(description="Formação e certificações encontradas, incluindo instituição e datas se disponíveis.")
    # Expõe correspondências diretas que devem poder ser verificadas.
    pontos_compativeis: list[str] = Field(description="Pontos do currículo que correspondem diretamente aos requisitos da vaga, com evidências específicas.")
    # Mantém uma avaliação separada para cada requisito da vaga.
    requisitos: list[RequisitoAnalise] = Field(description="Avaliação individual de cada requisito profissional da vaga com evidência do currículo.")
    # Aponta dúvidas para uma conversa humana, em vez de preencher lacunas automaticamente.
    pontos_para_verificar: list[str] = Field(description="Lacunas, ambiguidades ou informações que o recrutador deve confirmar na entrevista.")


# Cria um cliente Groq somente quando a configuração contém uma chave.
def _client() -> Groq:
    # Lê a chave sem provocar erro caso a configuração esteja ausente.
    api_key = getattr(settings, "GROQ_API_KEY", None)
    # Interrompe a chamada antes de tentar autenticar sem credenciais.
    if not api_key:
        raise RuntimeError("GROQ_API_KEY não configurada.")
    # Devolve o cliente autenticado para as funções de análise.
    return Groq(api_key=api_key)


# Abre o currículo salvo, extrai seu texto e solicita uma análise estruturada.
def analisar_curriculo(candidato, vaga) -> dict:
    """Extrai o texto do PDF armazenado e devolve análise estruturada da Groq."""
    # Impede a análise quando o candidato ainda não tem arquivo de currículo.
    if not candidato.curriculo:
        raise ValueError(f"O candidato {candidato.nome} não possui currículo em PDF.")

    # Abre o arquivo em modo binário, necessário para a leitura do PDF.
    with candidato.curriculo.open("rb") as arquivo:
        # Extrai o texto antes de fechar o arquivo.
        texto_curriculo = _extrair_texto_pdf(arquivo)
    # Reutiliza a mesma análise para PDFs salvos e texto já extraído.
    return analisar_texto_curriculo(texto_curriculo, vaga)


# Analisa um PDF recebido no formulário antes que ele seja salvo como currículo.
def analisar_arquivo_curriculo(arquivo, vaga) -> dict:
    """Analisa um PDF recebido no formulário antes de criar o candidato."""
    # Extrai as palavras do arquivo enviado para que possam ser avaliadas.
    texto_curriculo = _extrair_texto_pdf(arquivo)
    # Usa o mesmo fluxo de análise da versão que lê arquivo já armazenado.
    return analisar_texto_curriculo(texto_curriculo, vaga)


# Extrai texto de todas as páginas e recusa PDFs sem conteúdo textual.
def _extrair_texto_pdf(arquivo) -> str:
    # Junta as páginas em uma só sequência para enviar à análise.
    texto_curriculo = "\n".join(
        # Substitui páginas sem texto por string vazia para não interromper a extração.
        pagina.extract_text() or ""
        # Percorre as páginas fornecidas pelo leitor de PDF.
        for pagina in PdfReader(arquivo).pages
    # Remove espaços e quebras extras nas extremidades do documento inteiro.
    ).strip()
    # Informa quando não há texto, situação comum em PDFs que são apenas imagens.
    if not texto_curriculo:
        raise ValueError("Não foi possível extrair texto do PDF. Currículos digitalizados precisam de OCR.")
    # Entrega o conteúdo limpo para a etapa de avaliação.
    return texto_curriculo


# Constrói o contexto da vaga e valida a resposta estruturada do serviço.
def analisar_texto_curriculo(texto_curriculo: str, vaga) -> dict:
    # Usa observações da vaga ou um texto claro quando nenhum requisito extra foi informado.
    requisitos = vaga.comentarios.strip() if vaga.comentarios else "Nenhum requisito adicional informado."

    # Reúne instruções que restringem a análise a evidências profissionais.
    prompt = f"""
Você é um assistente de RH que faz triagem profissional de currículos.
Analise EXCLUSIVAMENTE a compatibilidade profissional do currículo com a vaga.

VAGA: {vaga.titulo}
DEPARTAMENTO: {vaga.departamento}
FAIXA/SALÁRIO INFORMADO: R$ {vaga.salario}
REQUISITOS E OBSERVAÇÕES DA VAGA:
{requisitos}

REGRAS:
- Não invente experiências, formação, competências ou certificações.
- Quando uma informação não estiver no currículo, marque como nao_identificado.
- Diferencie atendido de parcialmente_atendido.
- Analise cada requisito da vaga separadamente e cite evidências concretas do currículo.
- Detalhe experiências, competências técnicas, formação e certificações em listas separadas.
- Indique cargo, empresa, período e resultados somente quando estiverem explicitamente no currículo.
- Seja específico e informativo; evite respostas genéricas ou de uma única frase.
- Não use idade, gênero, raça, religião, aparência, estado civil ou outras características pessoais
  irrelevantes para os requisitos profissionais como critério de compatibilidade.
- O resultado é apoio à análise humana, não decisão automática de contratação.
- O campo match deve refletir somente a aderência aos requisitos profissionais descritos na vaga.
- Produza um resumo profissional detalhado de 4 a 6 frases.
"""

    # Prepara a conexão autenticada com o provedor.
    client = _client()
    # Usa o modelo configurado ou um padrão quando não há escolha explícita.
    model = getattr(settings, "GROQ_MODEL", None) or "openai/gpt-oss-120b"
    # Define regras de resposta e anexa o esquema tipado que será validado depois.
    system_prompt = (
        "Você analisa currículos de forma objetiva e estruturada para processos seletivos. "
        "Responda somente com um objeto JSON válido compatível com este esquema: "
        f"{json.dumps(AnaliseCurriculo.model_json_schema(), ensure_ascii=False)}"
    )
    # Junta o pedido com o texto extraído do currículo para esta chamada.
    user_prompt = f"{prompt}\n\nTEXTO EXTRAÍDO DO CURRÍCULO:\n{texto_curriculo}"

    # Limita novas tentativas para lidar com indisponibilidade temporária sem loop infinito.
    for attempt in range(3):
        # Trata falhas do provedor para decidir se vale repetir a solicitação.
        try:
            # Solicita uma resposta estruturada ao modelo escolhido.
            completion = client.chat.completions.create(
                # Informa o modelo que deve processar os prompts.
                model=model,
                # Separa as regras permanentes do conteúdo específico desta análise.
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                # Pede JSON para que o resultado possa ser validado pelo esquema.
                response_format={"type": "json_object"},
                # Mantém baixa a variação nas avaliações estruturadas.
                temperature=0.2,
            )
            # Sai do ciclo assim que uma resposta válida de API foi obtida.
            break
        # Captura falhas de provedor sem ocultar erros não recuperáveis.
        except Exception as error:
            # Lê códigos de status em diferentes formatos usados pelo cliente.
            status_code = getattr(error, "status_code", None) or getattr(error, "code", None)
            # Repassa erros não temporários e falhas que já esgotaram as tentativas.
            if status_code not in {429, 500, 502, 503, 504} or attempt == 2:
                raise
            # Espera progressivamente antes de tentar de novo após uma falha temporária.
            time.sleep(2 ** attempt)

    # Lê o texto JSON produzido pela primeira escolha da resposta.
    conteudo = completion.choices[0].message.content
    # Interrompe a análise se o provedor não retornou conteúdo.
    if not conteudo:
        raise RuntimeError("A Groq não retornou uma análise estruturada.")

    # Valida formato, tipos, limites e converte o resultado tipado em dicionário.
    return AnaliseCurriculo.model_validate_json(conteudo).model_dump()
