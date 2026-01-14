import sqlalchemy as sa
import pandas as pd
from sqlalchemy.engine import URL
from sqlalchemy import text
import os
from dotenv import load_dotenv
import logging

# Configuração do logger
logger_Alerta = logging.getLogger("app")
logger_Comum = logging.getLogger("app.lowlevel")

load_dotenv()

server = os.getenv("DB_SERVER")
database = os.getenv("DB_NAME")
uid = os.getenv("DB_UID")
pwd = os.getenv("DB_PWD")

# Configuração da string de conexão
dados_conexao = (
        "Driver={ODBC Driver 18 for SQL Server};"
        f"Server={server};"
        f"Database={database};"
        f"UID={uid};"
        f"PWD={pwd};"
        "TrustServerCertificate=yes;"
)

# Função para criar a conexão com o banco de dados
def criar_conexao():
    url_conexao = URL.create(
        "mssql+pyodbc",
        query={"odbc_connect": dados_conexao}
    )
    engine = sa.create_engine(url_conexao)
    return engine

# Função para acessar os dados conforme a consulta SQL fornecida
def acessar_dados():

    try:
        engine = criar_conexao()
        query = text("""
            SELECT Auto, CodProCOPY, Qtd
            FROM dbo.CadNecComCOPY AS E
            WHERE E.IDPedCom IS NULL
            AND EXISTS (
                SELECT 1 
                FROM dbo.CadProCOPY AS P 
                WHERE P.REF = E.CodProCOPY 
                AND P.GrupoH = 3969
            ) """) # Seleciona os dados onde IDPedCom é nulo (pedido pendente) e o produto pertence ao grupo 3969
        
        df = pd.read_sql(query, engine)

    except Exception as e:
        logger_Alerta.error(f"Erro ao acessar os dados do banco de dados: {e}")
        return pd.DataFrame()  # Retorna um DataFrame vazio em caso de erro
    return df