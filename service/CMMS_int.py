import requests
import pandas as pd
from requests import Session, Request, session
import os
from dotenv import load_dotenv
import logging
import time

logger_Alerta = logging.getLogger("app")
logger_Comum = logging.getLogger("app.lowlevel")

def atualizar_extrato(pedidos_concluidos):
    load_dotenv()

    # Configurações da API
    api_url = os.getenv("API_URL")
    api_token = os.getenv("API_TOKEN")
    for item in pedidos_concluidos:

        named_tuple = time.localtime()
        # Formato como YYYY-MM-DD, HH:MM
        time_string = time.strftime("%Y-%m-%d %H:%M", named_tuple)
        print(f"Formatted time: {time_string}")

        payload = {
            "token": api_token,
            "estoque": "Estoque Principal",
            "fornecedor": "",
            "nf": "",
            "data_pedido": time_string,
            "data_prevista":"",
            "id_ext":"",
            "materiais": [
                {
                    "codigo": item[1], 
                    "qut": item[2],
                    "custo": "43"
                }
            ]
        }
        headers = {}
        session = Session()

        try:
            # Faz a requisição POST para a API
            prepped_request = Request('POST', api_url, json=payload, headers=headers).prepare()
            response = session.send(prepped_request) # Resposta da API
            print(response.status_code)
            if response.status_code == 200:
                logger_Comum.info(f"Extrato atualizado com sucesso para o item: {item}")
            else:
                logger_Alerta.error(f"Falha ao atualizar o extrato para o item: {item}. Status code: {response.status_code}, Response: {response.text}")
        except requests.exceptions.RequestException as e:
            logger_Alerta.error(f"Erro ao conectar com a API para o item: {item}. Erro: {e}")
    return


if __name__ == "__main__":
    atualizar_extrato([[2,4,5]])