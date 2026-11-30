# Talentify — análise de currículos com IA

Esta versão adiciona análise de currículos PDF já armazenados no sistema de RH.

## O que foi adicionado

- Campo de currículo em PDF no cadastro de candidato.
- Botão **Analisar com IA** na tela de Recrutamento.
- Análise da vaga contra todos os currículos PDF vinculados à vaga.
- `match_ai` preenchido automaticamente.
- Resumo profissional gerado automaticamente.
- Resultado estruturado salvo em `Candidato.analise_ia`.
- Status e data da análise.
- Migração `0009_candidato_curriculo_analise`.
- Integração com Groq e extração local de texto de currículos PDF.

## Configuração

1. Instale a dependência:

```bash
pip install -r requirements-ai.txt
```

2. Defina `GROQ_API_KEY` no arquivo `.env` do projeto.

O arquivo `.env.example` lista as variáveis do Django, do banco MySQL e do serviço de IA. Copie os valores de referência para o `.env` local e configure `DJANGO_SECRET_KEY`, `DB_USER` e `DB_PASSWORD`. Não substitua chaves locais existentes por valores de exemplo. Gere a chave Django com:

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Em desenvolvimento, `DJANGO_DEBUG=True` pode ser usado. Em produção, defina `DJANGO_DEBUG=False`, uma `DJANGO_SECRET_KEY` forte e `DJANGO_ALLOWED_HOSTS` com os domínios autorizados.
O middleware exige uma sessão autenticada em todos os módulos de RH; o cadastro permite criar contas com o mesmo nível de acesso. A tela de alteração de senha exige a senha atual. Em produção, sirva arquivos enviados somente pelos diretórios de upload e proteja currículos; não configure o diretório raiz do projeto como diretório público de mídia.

Exemplo das variáveis de IA no `.env`:

```powershell
GROQ_API_KEY=sua-chave-da-groq
GROQ_MODEL=openai/gpt-oss-120b
```

3. Execute as migrações:

```bash
python manage.py migrate
```

4. Inicie o Django:

```bash
python manage.py runserver
```

## Como usar

1. Cadastre uma vaga e coloque os requisitos profissionais no campo de comentários/observações.
2. Cadastre um candidato vinculado à vaga.
3. Anexe o currículo em PDF.
4. Na tela de Recrutamento, clique em **Analisar com IA**.
5. Selecione a vaga e inicie a análise.
6. O sistema atualiza `match_ai`, `resumo`, `status_analise` e `analise_ia`.

## Observação importante

A chave da API deve ficar apenas no backend. Não coloque uma chave real no frontend, no ZIP ou no Git.

A análise foi desenhada como apoio ao recrutador: ela compara requisitos profissionais e não deve decidir automaticamente a contratação.
