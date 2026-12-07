"""Regras comuns à solução nativa e à comparação opcional com pandas."""
import csv
import io
import math
import re
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP, localcontext

COLUNAS = ('id', 'data', 'cliente_id', 'tipo', 'valor', 'descricao', 'categoria')
LIMITE_SUSPEITO = 10000.00
# Limites operacionais explícitos para evitar entradas patológicas.
MAX_VALOR = Decimal('1000000000000')
MAX_DIGITOS_ID = 128


def ler_csv(caminho):
    """Lê registros; erros de estrutura do arquivo são informados ao chamador."""
    with open(caminho, encoding='utf-8-sig', newline='') as arquivo:
        leitor = csv.DictReader(arquivo, strict=True)
        nomes = leitor.fieldnames or []
        if len(nomes) != len(COLUNAS) or set(nomes) != set(COLUNAS):
            raise ValueError('Cabeçalho CSV inválido: são necessárias as sete colunas.')
        return list(leitor)


def estrutura_valida(linha):
    return None not in linha and all(linha.get(c) is not None for c in COLUNAS)


def csv_normalizado(linhas):
    """Evita que o parser pandas desloque colunas em registros malformados."""
    buffer = io.StringIO()
    escritor = csv.DictWriter(buffer, fieldnames=COLUNAS)
    escritor.writeheader()
    escritor.writerows(linha for linha in linhas if estrutura_valida(linha))
    buffer.seek(0)
    return buffer


def texto(linha, campo):
    return str(linha.get(campo) or '').strip()


def validar_data(valor):
    try:
        data = datetime.strptime(valor, '%Y-%m-%d')
        return data if data.date().isoformat() == valor else None
    except ValueError:
        return None


def validar_valor(valor):
    """Converte para float conforme o desafio e usa Decimal para centavos."""
    if len(valor) > 128 or not re.fullmatch(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?', valor):
        return None
    try:
        numero = float(valor)
        if not math.isfinite(numero) or numero <= 0:
            return None
        exato = Decimal(valor)
        if exato > MAX_VALOR:
            return None
        with localcontext() as ctx:
            ctx.prec = 150
            centavos = int((exato * 100).to_integral_value(rounding=ROUND_HALF_UP))
        return numero, centavos, exato > Decimal(str(LIMITE_SUSPEITO))
    except (ValueError, OverflowError, ArithmeticError):
        return None


def validar_transacao(linha):
    if not estrutura_valida(linha):
        return None
    id_texto = texto(linha, 'id')
    if not re.fullmatch(r'[+-]?[0-9]+', id_texto) or len(id_texto.lstrip('+-')) > MAX_DIGITOS_ID:
        return None
    cliente, tipo = texto(linha, 'cliente_id'), texto(linha, 'tipo')
    data = validar_data(texto(linha, 'data'))
    valor = validar_valor(texto(linha, 'valor'))
    if not cliente or tipo not in ('credito', 'debito') or data is None or valor is None:
        return None
    try:
        identificador = int(id_texto)
    except ValueError:
        return None
    numero, centavos, suspeita = valor
    return {'id': identificador, 'data': data, 'cliente_id': cliente, 'tipo': tipo,
            'valor': numero, 'centavos': centavos, 'suspeita': suspeita,
            'descricao': texto(linha, 'descricao'), 'categoria': texto(linha, 'categoria')}


def reais(centavos):
    return int(centavos) / 100


def media_centavos(total, quantidade):
    # Arredondamento HALF_UP da média, sem passar por float.
    return (2 * int(total) + int(quantidade)) // (2 * int(quantidade))
