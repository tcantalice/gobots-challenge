import sys
import os

from chain import ReviewChain

def get_llm_config(model: str):
    config = {
        "model": model,
        "temperature": 0,
    }

    if model.startswith('gpt') or model.startswith('dalle'):
        api_key = os.environ.get('OPENAI_API_KEY', None)
    elif model.startswith('gemini'):
        config['api_type'] = 'google'
        api_key = os.environ.get('GEMINI_API_KEY', None)
    else:
        raise ValueError(f'{model} não é reconhecido como um model entre os possíveis')

    if not api_key:
        raise ValueError(f'Não foi encontrada a API Key para utilizar o modelo')
    
    return config

# Não modifique a assinatura da função "main".
def main(user_query: str):
    
    llm_config = {"config_list": [
        {"model": "gpt-4o-mini", "api_key": os.environ.get('OPENAI_API_KEY'), "temperature": 0},
        {"model": "dalle", "api_key": os.environ.get('OPENAI_API_KEY'), "temperature": 0},
        {
            "model": "gemini-2.5-flash",
            "api_key": os.environ.get('GEMINI_API_KEY'),
            "api_type": "google",
            "temperature": 0
        }
    ]}

    chain = ReviewChain(llm_config)

    print(chain.run(user_query))

# NÃO modifique o código abaixo.
if __name__ == "__main__":
    assert len(sys.argv) > 1, "Certifique-se de incluir uma consulta para algum restaurante ao executar a função main."
    main(sys.argv[1])