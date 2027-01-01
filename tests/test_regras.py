import pandas as pd
import pytest

from avaliar import aplicar_regras, medir
from gerar_dados import gerar_transacoes, salvar


def rodar(tmp_path, compras):
    """Monta um banco só com as compras do teste e devolve o resultado das regras."""
    tabela = pd.DataFrame(compras, columns=["data_hora", "valor", "cidade"])
    tabela["data_hora"] = pd.to_datetime(tabela["data_hora"])
    tabela.insert(0, "cliente_id", 1)
    tabela.insert(0, "id", range(1, len(tabela) + 1))
    tabela["fraude"] = 0
    salvar(tabela, tmp_path / "teste.db")
    return aplicar_regras(tmp_path / "teste.db")


def test_valor_alto(tmp_path):
    compras = [(f"2026-01-0{dia} 12:00", 100, "Campinas") for dia in range(1, 7)]
    compras.append(("2026-01-07 12:00", 501, "Campinas"))
    assert rodar(tmp_path, compras)["valor_alto"].tolist() == [0, 0, 0, 0, 0, 0, 1]


def test_rajada_avisa_na_quarta_compra(tmp_path):
    compras = [(f"2026-01-01 12:0{minuto}", 10, "Campinas") for minuto in range(5)]
    assert rodar(tmp_path, compras)["rajada"].tolist() == [0, 0, 0, 1, 1]


@pytest.mark.parametrize("hora, esperado", [("12:30", 1), ("18:00", 0)])
def test_duas_cidades(tmp_path, hora, esperado):
    compras = [("2026-01-01 12:00", 50, "Campinas"), (f"2026-01-01 {hora}", 50, "Recife")]
    assert rodar(tmp_path, compras)["duas_cidades"].tolist() == [0, esperado]


def test_base_completa(tmp_path):
    transacoes = gerar_transacoes()
    salvar(transacoes, tmp_path / "base.db")
    alertas = aplicar_regras(tmp_path / "base.db")
    assert len(alertas) == len(transacoes)
    assert medir(alertas).loc["As três juntas", "cobertura"] < 1  # o golpe discreto escapa
