# GoBots Challenge - Avaliador de Restaurantes

Desafio de um avaliador de restaurantes com IA.

## Requisítos

Python >= 3.10

**Instalação das Dependências**
```bash
pip install -r requirements.txt
```

## Variáveis de Ambiente
|Variável|Descrição|Padrão|
|----|----|----|
|MODEL|Define o modelo a ser utilizado. Escolha apenas um.|`gpt-4o-mini`|
|OPENAI_API_KEY|Chave de API para utilizar os modelos da OpenAI||

## Executando

### Localmente
Necessário atentar-se à versão mínima do Python para garantir a execução. 

Dentro do ambiente virtual, execute o passo de instalação das dependência.

**Executar consulta**
```bash
(venv) python -m solucao "<pergunta>"
```

**Executar testes**
```bash
(venv) python -m teste
```

### Docker

**Executar consulta**
```bash
docker compose run \
-it --rm --build \
-e OPENAI_API_KEY=<api key> \
-e MODEL=<model:gpt-4o-mini> \
exec solucao "<pergunta>"
```

**Executar teste**
```bash
docker compose run \
-it --rm --build \
-e OPENAI_API_KEY<=api key> \
-e MODEL=<model:gpt-4o-mini> \
exec teste
```

## Know Issues

### Modelos Gemini
Ainda não é possível utilizar 100% dos modelos Gemini por questões de configuração. Recomenda-se utilizar os modelos da OpenAI.