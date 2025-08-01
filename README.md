# GoBots Challenge - Avaliador de Restaurantes

Desafio de um avaliador de restaurantes com IA.

## Requisítos

Python >= 3.10

**Instação das dependências**
```bash
pip install -r requirements.txt
```

## Variáveis de Ambiente
|Variável|Descrição|Valores Possívveis|Padrão|
|----|----|----|----|
|MODEL|Define o modelo a ser utilizado. Escolha apenas um.|`gemini-*`, `gpt-*`, `dalle`|`gpt-4o-mini`|
|GEMINI_API_KEY|Chave de API para utilizar os modelos do Gemini [Indisponível no momento]||||
|OPENAI_API_KEY|Chave de API para utilizar os modelos da OpenAI||||

## Executando

```bash
python -m solucao "<pergunta>"
```

## Know Issues

### Modelos Gemini
Ainda não é possível utilizar 100% dos modelos Gemini por questões de configuração. Recomenda-se utilizar os modelos da OpenAI.