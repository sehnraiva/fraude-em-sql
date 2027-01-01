"""Cria banco.db, um banco SQLite com compras fictícias de cartão.

Uso: python gerar_dados.py
"""
import sqlite3
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

CIDADES = ["São Paulo", "Campinas", "Rio de Janeiro", "Belo Horizonte", "Curitiba", "Recife"]
INICIO = datetime(2026, 9, 1)
DIAS = 60


def gerar_transacoes(clientes=400, semente=7):
    sorteio = np.random.default_rng(semente)
    compras = []

    def comprar(cliente, quando, valor, cidade, fraude=0):
        compras.append((cliente, quando, round(float(valor), 2), cidade, fraude))

    for cliente in range(1, clientes + 1):
        casa = sorteio.choice(CIDADES)
        gasto_comum = sorteio.uniform(30, 180)
        viagem = sorteio.integers(0, DIAS) if sorteio.random() < 0.3 else None

        # Compras normais, com viagens e algumas compras grandes que também são legítimas
        for dia in range(DIAS):
            viajando = viagem is not None and viagem <= dia < viagem + 4
            cidade = CIDADES[(CIDADES.index(casa) + 1) % len(CIDADES)] if viajando else casa
            for _ in range(sorteio.poisson(0.8)):
                quando = INICIO + timedelta(days=dia, minutes=int(sorteio.integers(8 * 60, 23 * 60)))
                valor = gasto_comum * sorteio.lognormal(0, 0.5)
                if sorteio.random() < 0.012:
                    valor *= sorteio.uniform(4, 10)
                comprar(cliente, quando, valor, cidade)

        # Um em cada cinco clientes sofre um golpe
        if sorteio.random() < 0.2:
            quando = INICIO + timedelta(days=int(sorteio.integers(20, DIAS)),
                                        minutes=int(sorteio.integers(0, 24 * 60)))
            golpe = sorteio.choice(["valor", "rajada", "clonado", "discreto"])
            if golpe == "valor":
                comprar(cliente, quando, gasto_comum * sorteio.uniform(7, 15), casa, 1)
            elif golpe == "rajada":
                for n in range(int(sorteio.integers(5, 9))):
                    comprar(cliente, quando + timedelta(minutes=n), sorteio.uniform(5, 60), casa, 1)
            elif golpe == "clonado":
                outra = sorteio.choice([c for c in CIDADES if c != casa])
                comprar(cliente, quando, gasto_comum, casa)
                comprar(cliente, quando + timedelta(minutes=30), gasto_comum * 2, outra, 1)
            else:  # parece uma compra comum: nenhuma regra simples pega
                comprar(cliente, quando, gasto_comum, casa, 1)

    tabela = pd.DataFrame(compras, columns=["cliente_id", "data_hora", "valor", "cidade", "fraude"])
    tabela = tabela.sort_values(["data_hora", "cliente_id"], ignore_index=True)
    tabela.insert(0, "id", tabela.index + 1)
    return tabela


def salvar(tabela, caminho="banco.db"):
    with sqlite3.connect(caminho) as banco:
        tabela.assign(data_hora=tabela["data_hora"].dt.strftime("%Y-%m-%d %H:%M:%S")).to_sql(
            "transacoes", banco, index=False, if_exists="replace"
        )


if __name__ == "__main__":
    transacoes = gerar_transacoes()
    salvar(transacoes)
    print(f"{len(transacoes)} compras salvas, {transacoes['fraude'].sum()} são fraude")
