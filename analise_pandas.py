"""Versão opcional: pd.read_csv e groupby, com regras de validação comuns."""
import pandas as pd
from regras_financeiras import ler_csv, estrutura_valida, csv_normalizado, validar_transacao, reais, media_centavos

COLUNAS_RESUMO = ['quantidade', 'total_credito', 'total_debito', 'saldo', 'media', 'maior_valor', 'menor_valor']


def analisar_pandas(caminho='transacoes.csv'):
    linhas = ler_csv(caminho)
    # A normalização evita deslocamentos de colunas e preserva a contagem de erros.
    origem = caminho if all(estrutura_valida(linha) for linha in linhas) else csv_normalizado(linhas)
    df = pd.read_csv(origem, dtype=str, keep_default_na=False, encoding='utf-8-sig', engine='python')
    if len(df) != len(linhas) and origem is caminho:
        df = pd.read_csv(csv_normalizado(linhas), dtype=str, keep_default_na=False, engine='python')
    limpas = [t for linha in df.to_dict(orient='records') if (t := validar_transacao(linha)) is not None]
    if not limpas:
        return pd.DataFrame(columns=COLUNAS_RESUMO), 0, len(linhas)
    dados = pd.DataFrame(limpas, dtype=object).drop_duplicates(subset='id', keep='first')
    dados['mes'] = dados['data'].map(lambda d: d.strftime('%Y-%m'))
    dados['credito'] = dados['centavos'].where(dados['tipo'].eq('credito'), 0).astype(object)
    dados['debito'] = dados['centavos'].where(dados['tipo'].eq('debito'), 0).astype(object)
    resumo = dados.groupby('mes', sort=True).agg(
        quantidade=('centavos', 'size'), total_credito=('credito', lambda s: sum(map(int, s))),
        total_debito=('debito', lambda s: sum(map(int, s))), total=('centavos', lambda s: sum(map(int, s))),
        maior_valor=('centavos', 'max'), menor_valor=('centavos', 'min'))
    # Calcula em inteiros Python antes de converter os resultados para reais.
    registros = {}
    for mes, m in resumo.iterrows():
        credito, debito, n = int(m['total_credito']), int(m['total_debito']), int(m['quantidade'])
        registros[mes] = dict(quantidade=n, total_credito=reais(credito), total_debito=reais(debito),
            saldo=reais(credito-debito), media=reais(media_centavos(m['total'], n)),
            maior_valor=reais(m['maior_valor']), menor_valor=reais(m['menor_valor']))
    tabela = pd.DataFrame.from_dict(registros, orient='index', columns=COLUNAS_RESUMO)
    return tabela, len(dados), len(linhas) - len(dados)


if __name__ == '__main__':
    tabela, validas, invalidas = analisar_pandas()
    print(tabela.to_string())
    print(f'Válidas: {validas} | Inválidas: {invalidas}')
