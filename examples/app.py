"""Arquivo de TESTE do GuardAI - contem vulnerabilidades INTENCIONAIS.

Nao use em producao. Serve apenas para o agente analisar e corrigir.
A versao corrigida esta em app_corrigido.py.
"""
import os
import sqlite3

# VULNERABILIDADE: senha hardcoded no codigo
SENHA_ADMIN = "admin123"


def buscar_usuario(nome):
    conexao = sqlite3.connect("banco.db")
    cursor = conexao.cursor()
    # VULNERABILIDADE: SQL Injection (concatenacao de entrada do usuario)
    consulta = "SELECT * FROM usuarios WHERE nome = '" + nome + "'"
    cursor.execute(consulta)
    return cursor.fetchall()


def ping(host):
    # VULNERABILIDADE: injecao de comando do sistema
    os.system("ping -c 1 " + host)


def pagina_boas_vindas(nome):
    # VULNERABILIDADE: XSS (entrada refletida sem escape)
    return "<h1>Ola, " + nome + "!</h1>"
