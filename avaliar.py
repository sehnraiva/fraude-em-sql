"""Roda as regras de regras.sql e mede quantas fraudes elas encontram.

Uso: python gerar_dados.py && python avaliar.py
"""
import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

AZUL, LARANJA, TEXTO = "#257de0", "#f47230", "#191919"
REGRAS = {
    "valor_alto": "Valor 5x acima da média",
    "rajada": "4 compras em 10 minutos",
    "duas_cidades": "Duas cidades em 1 hora",
    "qualquer_regra": "As três juntas",
}
plt.rcParams.update({
    "svg.fonttype": "none",
    "svg.hashsalt": "fixo",
    "font.family": "sans-serif",
    "font.sans-serif": ["Segoe UI", "Helvetica", "Arial", "DejaVu Sans"],
    "font.size": 11,
    "text.color": TEXTO,
    "xtick.major.size": 0,
    "ytick.major.size": 0,
})


def aplicar_regras(caminho="banco.db"):
    with sqlite3.connect(caminho) as banco:
        alertas = pd.read_sql(Path("regras.sql").read_text(encoding="utf-8"), banco)
    alertas["qualquer_regra"] = alertas[["valor_alto", "rajada", "duas_cidades"]].max(axis=1)
    return alertas


def medir(alertas):
    """Precisão: dos alertas, quantos eram fraude. Cobertura: das fraudes, quantas viraram alerta."""
    linhas = {}
    for regra, nome in REGRAS.items():
        avisou = alertas[regra] == 1
        acertos = (avisou & (alertas["fraude"] == 1)).sum()
        linhas[nome] = {
            "alertas": int(avisou.sum()),
            "acertos": int(acertos),
            "precisao": acertos / avisou.sum(),
            "cobertura": acertos / alertas["fraude"].sum(),
        }
    return pd.DataFrame(linhas).T.astype({"alertas": int, "acertos": int})


def grafico(resultado):
    figura, eixo = plt.subplots(figsize=(8, 4.2))
    posicoes = np.arange(len(resultado))
    for deslocamento, coluna, cor, legenda in [
        (-0.2, "precisao", AZUL, "Precisão: dos alertas, quantos eram fraude"),
        (0.2, "cobertura", LARANJA, "Cobertura: das fraudes, quantas viraram alerta"),
    ]:
        eixo.barh(posicoes + deslocamento, resultado[coluna], height=0.36, color=cor, label=legenda)
        for posicao, valor in zip(posicoes, resultado[coluna]):
            eixo.annotate(f"{valor:.0%}", (valor, posicao + deslocamento), xytext=(5, 0),
                          textcoords="offset points", va="center", weight="bold", fontsize=10)
    eixo.set_yticks(posicoes, resultado.index)
    eixo.invert_yaxis()
    eixo.set_xticks([])
    eixo.set_xlim(0, 1.08)
    eixo.spines[:].set_visible(False)
    eixo.legend(loc="lower left", bbox_to_anchor=(0, 1), frameon=False, borderaxespad=0.3,
                title="Resultado de cada regra (dados fictícios)", title_fontproperties={"weight": "bold", "size": 12},
                alignment="left")
    figura.tight_layout()
    figura.savefig("imagens/regras.svg", metadata={"Date": None})
    plt.close(figura)


def main():
    alertas = aplicar_regras()
    resultado = medir(alertas)
    grafico(resultado)
    fraudes = alertas[alertas["fraude"] == 1]
    pego = fraudes.loc[fraudes["qualquer_regra"] == 1, "valor"].sum() / fraudes["valor"].sum()
    print(f"{len(alertas)} compras, {len(fraudes)} fraudes ({len(fraudes) / len(alertas):.2%})")
    print(resultado.round(3).to_string())
    print(f"Parte do dinheiro das fraudes que virou alerta: {pego:.0%}")


if __name__ == "__main__":
    main()
