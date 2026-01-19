from database.FuncBD import acessar_dados
import pandas as pd
import os
import json
import logging
import logging.config
from service.CMMS_int import atualizar_extrato

with open("config/log_config.json", "r") as f:
    configLOG = json.load(f)

logging.config.dictConfig(configLOG)

logger_Alerta = logging.getLogger("app")
logger_Comum = logging.getLogger("app.lowlevel")
# Acessa os dados do banco de dados e converte para lista
df = acessar_dados()
df_list = df.values.tolist()
att = 0

dados = []
# Verifica se o arquivo pendentes.json está vazio ou não existe
if os.path.getsize('util/pendentes.json') == 0:
    dados = []
else:
    try:
        with open('util/pendentes.json', 'r', encoding='utf-8') as f: # Abre o arquivo pendentes.json
            dados = json.load(f)
            
        if not dados:
            dados = [] # Se o arquivo estiver vazio, inicializa como lista vazia
        
    except json.JSONDecodeError:
        dados = []

# Verifica se dados estão vazios antes de concatenar
if dados == []:
    dados = df_list # Se estiver vazio, atribui df_list diretamente
    att = 1
else:
    dados = list(set(tuple(map(tuple, dados)) + tuple(map(tuple, df_list)))) # Concatena e remove duplicatas
    dados = [list(item) for item in dados]


# Verifica quais itens foram concluídos (estão com IDPedCom preenchido)
situacao = 'Concluído'
pedidos_concluidos = []
for item in dados:
    for i in df_list:
        if item == i:
            situacao = 'Pendente'
            break
    if situacao == 'Concluído':
        logger_Comum.info(f"Pedido concluído: {item}")
        att = 1
        dados.remove(item)
        pedidos_concluidos.append(item)
    situacao = 'Concluído'

# Atualiza o arquivo pendentes.json se houver alterações
if att == 1:

    logger_Comum.info("Atualizando o arquivo pendentes.json")
    with open('pendentes.json', 'w', encoding='utf-8') as f:
        json.dump(dados, f, ensure_ascii=False, indent=4)
    
# Atualiza o extrato no sistema externo para os pedidos concluídos
print(pedidos_concluidos)
if pedidos_concluidos:
    logger_Comum.info("Atualizando o extrato no sistema externo para os pedidos concluídos")
    atualizar_extrato(pedidos_concluidos)
else:
    logger_Comum.info("Nenhum pedido concluído para atualizar o extrato no sistema externo")
    

