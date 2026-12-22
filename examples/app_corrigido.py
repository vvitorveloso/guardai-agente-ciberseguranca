"""Versao CORRIGIDA de app.py, conforme as recomendacoes do GuardAI."""
import html
import os
import re
import sqlite3
import subprocess

# Correcao: segredo fora do codigo (variavel de ambiente / cofre de segredos)
SENHA_ADMIN = os.environ.get("SENHA_ADMIN")


def buscar_usuario(nome):
    conexao = sqlite3.connect("banco.db")
    cursor = conexao.cursor()
    # Correcao: consulta parametrizada (sem concatenacao)
    cursor.execute("SELECT * FROM usuarios WHERE nome = ?", (nome,))
    return cursor.fetchall()


def ping(host):
    # Correcao: validar o host e executar sem shell, com lista de argumentos
    if not re.fullmatch(r"[A-Za-z0-9.-]+", host):
        raise ValueError("host invalido")
    subprocess.run(["ping", "-c", "1", host], check=False)


def pagina_boas_vindas(nome):
    # Correcao: escape de saida contra XSS
    return "<h1>Ola, " + html.escape(nome) + "!</h1>"
