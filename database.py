from sqlalchemy import create_engine, text
from datetime import date
import pandas as pd

#criação do banco de dados
db = create_engine("sqlite:///saude.db")

#criando a tabela habitos caso ela n exista
def criar_tabela():   
    with db.begin() as conn:
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS habitos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data DATE,
                nome TEXT,
                valor REAL,
                unidade TEXT
            )
        """))

def inserir_habito(today, nome_habito, quantidade, unid):
    with db.begin() as conn:
        conn.execute(
            text("""
                INSERT INTO habitos (data, nome, valor, unidade)
                VALUES (:d, :n, :v, :u)
            """),
            {
                "d": today,
                "n": nome_habito,
                "v": quantidade,
                "u": unid
                }
            )
        
def listagem():
    return pd.read_sql("SELECT * FROM habitos", db)

def limpeza():
    with db.begin() as conn:
        conn.execute(text("DELETE FROM habitos WHERE nome == ' ' or  nome == ''"))

def deletar(id_alvo):
    with db.begin() as conn:
        conn.execute(text("DELETE FROM habitos WHERE id = :i"), {"i": id_alvo})