from autogen import AssistantAgent, ChatResult,ConversableAgent, UserProxyAgent

from typing import Dict

from tools import fetch_restaurant_data, calculate_overall_score

class DirectAgent:
    def __init__(self, name: str, llm_config: Dict):
        super().__init__()

        self._agent = ConversableAgent(name,
                                       llm_config=llm_config,
                                       human_input_mode="NEVER",
                                       silent=True)

    def call(self, **params):
        result = self._agent.generate_reply(messages=[
            {"role": "user", "content": self.get_prompt(**params)}
        ])

        return self._resolve_message(result)

    def _resolve_message(self, result) -> str:
        if isinstance(result, dict):
            message = result.get("content", "")
        else:
            message = result

        return message

    def get_prompt(self, **params) -> str:
        raise NotImplemented

class ReviewAnalysisAgent(DirectAgent):
    def __init__(self, llm_config: Dict):
        super().__init__('fetch_data_agent', llm_config)

    def get_prompt(self, **params) -> str:
        return '''Você é um analisador de texto.
Você receberá um objeto JSON que contém o nome do restaurante como chave e uma lista de avaliações textuais como valor.
Exemplo:
```json
{{"Bob's": ["A comida é mediana...", "Os funcionários parecem..."]}}
```

Analise apenas os adjetivos presentes no texto e atribua para **cada avaliação na lista**:
- Uma nota de 1 a 5 para **comida**
- Uma nota de 1 a 5 para **atendimento**

Critérios
- 1 = horrível, nojento, terrível
- 2 = ruim, desagradável, ofensivo
- 3 = mediano, sem graça, irrelevante
- 4 = bom, agradável, satisfatório
- 5 = incrível, impressionante, surpreendente

Retorne um objeto com o seguinte formato:
- O nome do restaurante chamado **restaurant_name**
- Uma lista chamada **food_scores** com as notas sobre a **comida** de cada avaliação
- Uma lista chamada **customer_service_scores** com as notas sobre o **atendimento** de cada avaliação

Formato da resposta:
{{
    "restaurant_name": <nome do restaurante>,
    "food_scores": [notas],
    "customer_service_scores": [notas]
}}

Exemplos
- Entrada: {{"Boteco do Zé": ["Pesticos um pouco salgados demais", "Os garçons demoram para atender"]}}
{{"restaurant_name": "Boteco do Zé", "food_scores": [1, 3], "customer_service_scores": [3, 1]}}
- Entrada: {{"Café do Bosque": ["Comida excelente", "Atendimento satisfatório", "Os salgados são saborosos, e o ambiente agradável"]}}
{{"restaurant_name": "Café do Bosque", "food_scores": [5, 3, 4], "customer_service_scores": [4, 3, 4]}}
- Entrada: {{"O Forno Mágico": ["Experiência gastronômica excepecional", "Ambiente e atendentes super divertidos"]}}
{{"restaurant_name": "O Forno Mágico", "food_scores": [5, 4], "customer_service_scores": [4, 5]}}

Entrada: {data}'''.format(**params)


class ResultAgent(DirectAgent):
    def __init__(self, llm_config: Dict):
        super().__init__('result_agent', llm_config)

    def get_prompt(self, **params) -> str:
        return '''Você é um extrator e apresentador de informações.
Você deve responder a **questão** com o valor de um objeto de dados.

Exemplo do objeto dados:
{{"Forno Mágico": 8.615}}

Exemplo da questão: "Qual a avaliação do Forno Mágico?"

Critérios:
- A resposta deve ser baseado no que está na **questão**.
- A chave do objeto de dados é um nome e deve estar na resposta.
- O valor é um número com decimal. Deve ser formatado com 3 casas decimais.

Exemplo
Questão: "Qual a avaliação do Forno Mágico?"
Objeto de Dados: {{"Forno Mágico": 8.615}}
Saída: "A avaliação do Forno Mágico é 8.615

Entrada
Questão: {question}
Objeto de Dados: {data}
'''.format(**params)


class Proxy:
    def __init__(self, llm_config: Dict, silent_chat: bool = False):
        super().__init__()

        self.__silent_chat = silent_chat
        self.__agent = UserProxyAgent('proxy',
                                      is_termination_msg=lambda msg: self.__check_termination(msg),
                                      llm_config=llm_config,
                                      human_input_mode="NEVER",
                                      code_execution_config={"use_docker": False},
                                      silent=silent_chat)

    def chat(self, recipient: ConversableAgent, message: str) -> ChatResult:
        return self.__agent.initiate_chat(recipient, 
                                          silent=self.__silent_chat, 
                                          message=message)

    def register_tool(self, name: str, tool):
        return self.__agent.register_for_execution(name=name)(tool)

    def __check_termination(self, message):
        if isinstance(message, dict):
            message = message.get("content", "")
        
        if not message is None:
            return message.rstrip().endswith("TERMINATE")
        
        return str(message).rstrip().endswith("TERMINATE")


class ProxiedAgent:
    def __init__(self, name: str, llm_config: Dict, proxy: Proxy):
        super().__init__()

        self._proxy = proxy
        self._agent = AssistantAgent(name, llm_config=llm_config, silent=True)

        self._setup_tools()
    
    def _setup_tools(self):
        raise NotImplemented

    def call(self, param: str) -> str:
        chat_result = self._proxy.chat(self._agent, message=self.get_prompt(param))

        return self._resolve_message(chat_result)

    def get_prompt(self, param: str) -> str:
        raise NotImplemented
    
    def _resolve_message(self, result: ChatResult) -> str:
        for msg in reversed(result.chat_history):
            if msg.get("role") == "tool" and msg.get("content"):
                return str(msg.get("content"))

        for msg in reversed(result.chat_history):
            content = msg.get("content", "")
            role = msg.get("role", "")
            
            if (role == "assistant" and content and content.strip() not in ["TERMINATE", ""] and
                not msg.get("tool_calls") and  # Ignora chamadas de função
                len(content.strip()) > 10):    # Ignora respostas muito curtas
                
                return content
        
        return "Nenhuma resposta válida encontrada"


class FetchDataAgent(ProxiedAgent):
    def __init__(self, llm_config: Dict, proxy: Proxy):
        super().__init__('fetch_data_agent', llm_config, proxy)
 
    def get_prompt(self, param: str) -> str:
        return '''Você é um extrator de informações e coletor de dados.
Dado uma pergunta sobre um restaurante, identifique o nome do restaurante.
Em seguida, você DEVE chamar a função `fetch_restaurant_data` passando o nome do restaurante como o parâmetro `restaurant_name`.

Exemplos:
Pergunta: "Qual a avaliação do Café do Bosque?"
```python
fetch_restaurant_data(restaurant_name="Café do Bosque")
```

Pergunta: "Quão bom é o restaurante Pizzaria Dom Pedro?"
```python
fetch_restaurant_data(restaurant_name="Pizzaria Dom Pedro")
```

Pergunta: "Qual a avaliação média do O Forno Mágico?"
```python
fetch_restaurant_data(restaurant_name="Forno Mágico")
```

Pergunta: "Qual a nota das avaliação do Boteco do Zé?"
```python
fetch_restaurant_data(restaurant_name="Boteco do Zé")
```

Pergunta: {}
'''.format(param)

    def _setup_tools(self):
        self._proxy.register_tool("fetch_restaurant_data", fetch_restaurant_data)
        self._agent.register_for_llm(name="fetch_restaurant_data",
                                     description="Função para obter os dados do restaurante")(fetch_restaurant_data)


class ScoreAgent(ProxiedAgent):
    def __init__(self, llm_config: Dict, proxy: Proxy):
        super().__init__('score_agent', llm_config, proxy)

    def get_prompt(self, param: str) -> str:
        return '''Você é um especialista em cálculo de pontuação final.
Você receberá um JSON com o nome do restaurante, as pontuações de comida (food_scores) e as pontuações de atendimento (customer_service_scores).

Exemplo de entrada: {{"restaurant_name": "O Forno Mágico", "food_scores": [5, 4], "customer_service_scores": [4, 5]}}

Sua resposta DEVE ser **apenas a chamada da função em código Python**, sem texto adicional.
Exemplo de formato de resposta:
```python
calculate_overall_score(restaurant_name="O Forno Mágico", food_scores=[5, 4], customer_service_scores=[4, 5])
```

Entrada: {}
'''.format(param)
    
    def _setup_tools(self):
        self._proxy.register_tool("calculate_overall_score", calculate_overall_score)
        self._agent.register_for_llm(name="calculate_overall_score",
                                     description="Função para calcular o overall das avaliações")(calculate_overall_score)
