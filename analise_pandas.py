"""Versão alternativa: leitura, limpeza e agrupamento com pandas."""
from datetime import datetime
import math
import pandas as pd


def _data_valida(texto):
    """Valida o calendário e devolve o mês, sem aceitar datas abreviadas."""
    try:
        data = datetime.strptime(texto, "%Y-%m-%d")
        return data.strftime("%Y-%m") if data.strftime("%Y-%m-%d") == texto else None
    except ValueError:
        return None


def analisar_pandas(caminho="transacoes.csv"):
    df = pd.read_csv(caminho, dtype=str, keep_default_na=False, skip_blank_lines=True)
    for coluna in ("id", "data", "cliente_id", "tipo", "valor"):
        df[coluna] = df[coluna].str.strip()
    df["mes"] = df["data"].map(_data_valida)
    df["valor_num"] = pd.to_numeric(df["valor"], errors="coerce")
    mascara = (
        df["id"].str.fullmatch(r"[+-]?[0-9]+")
        & df["cliente_id"].ne("")
        & df["mes"].notna()
        & df["tipo"].isin(["credito", "debito"])
        & df["valor_num"].map(math.isfinite)
        & df["valor_num"].gt(0)
    )
    limpas = df.loc[mascara].copy()
    # Normaliza o ID antes de eliminar duplicatas (01 e 1 são o mesmo ID).
    limpas["id"] = limpas["id"].map(int)
    limpas = limpas.drop_duplicates(subset="id", keep="first")
    limpas["credito"] = limpas["valor_num"].where(limpas["tipo"].eq("credito"), 0)
    limpas["debito"] = limpas["valor_num"].where(limpas["tipo"].eq("debito"), 0)
    resumo = limpas.groupby("mes", sort=True).agg(
        quantidade=("valor_num", "size"),
        total_credito=("credito", "sum"),
        total_debito=("debito", "sum"),
        media=("valor_num", "mean"),
        maior_valor=("valor_num", "max"),
        menor_valor=("valor_num", "min"),
    )
    resumo["saldo"] = resumo["total_credito"] - resumo["total_debito"]
    resumo = resumo.round(2)
    return resumo, len(limpas), len(df) - len(limpas)


if __name__ == "__main__":
    tabela, validas, invalidas = analisar_pandas()
    print(tabela.to_string())
    print(f"Válidas: {validas} | Inválidas: {invalidas}")
