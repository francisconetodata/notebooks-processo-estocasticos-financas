# Material exclusivamente didático: não é recomendação de investimento.
"""Atualiza cotações, balanços e juros e grava uma planilha.
Uso:  python atualizar.py PETR4 VALE3 WEGE3
Material de estudo: não é recomendação de investimento."""
import logging
import sys
from datetime import date

import pandas as pd

import dados_b3 as d

# [config]
TICKERS = ["PETR4", "VALE3", "WEGE3"]
CNPJ_MANUAL = {}  # ex.: {"XXXX3": "00.000.000/0001-00"}
logging.basicConfig(format="%(asctime)s %(levelname)s %(message)s",
                    level=logging.INFO)


def tentar(rotulo, funcao, *args):
    """Uma fonte fora do ar não derruba o resto da rotina."""
    try:
        return funcao(*args)
    except Exception as erro:
        logging.warning("%s falhou: %s: %s", rotulo,
                        type(erro).__name__, erro)
        return None
# [fim]


# [balanco]
def balanco_recente(cnpj, hoje):
    """Última DFP; se já houver ITR do ano, calcula os últimos 12 meses."""
    for ano in (hoje.year - 1, hoje.year - 2):
        anual = tentar(f"DFP {ano}", d.empresa, ano, cnpj)
        if anual and pd.notna(anual["receita"]):
            break
    else:
        raise ValueError("DFP não encontrada")
    atual = tentar("ITR atual", d.empresa, ano + 1, cnpj, "ITR")
    antes = tentar("ITR anterior", d.empresa, ano + 1, cnpj, "ITR",
                   "PENÚLTIMO")
    if atual and antes and pd.notna(atual["receita"]):
        return d.ultimos_12_meses(anual, atual, antes), f"12m até {ano + 1}"
    return anual, f"ano {ano}"


def valor_de_mercado(ticker):
    import yfinance as yf
    return yf.Ticker(f"{ticker}.SA").info.get("marketCap")
# [fim]


# [principal]
def main(tickers):
    hoje = date.today()
    linhas = []
    for t in tickers:
        cnpj = CNPJ_MANUAL.get(t) or tentar(
            f"CNPJ {t}", d.cnpj_por_ticker, t, hoje.year)
        if not cnpj:
            continue
        r = tentar(f"balanço {t}", balanco_recente, cnpj, hoje)
        if not r:
            continue
        contas, periodo = r
        vm = tentar(f"valor de mercado {t}", valor_de_mercado, t)
        linhas.append({"ticker": t, "cnpj": cnpj, "periodo": periodo,
                       **d.indicadores(contas, vm)})
    precos = tentar("cotações", d.precos_yahoo, tickers + ["^BVSP"])
    selic = tentar("Selic", d.sgs, 432, f"01/01/{hoje.year - 1}",
                   hoje.strftime("%d/%m/%Y"))
    saida = f"painel_{hoje:%Y-%m-%d}.xlsx"
    with pd.ExcelWriter(saida) as xls:
        pd.DataFrame(linhas).to_excel(xls, "indicadores", index=False)
        if precos is not None and not precos.empty:
            precos.index = precos.index.strftime("%Y-%m-%d")
            precos.to_excel(xls, "precos")
        if selic is not None:
            selic.rename("meta_selic").to_excel(xls, "selic")
    logging.info("gravado %s com %d empresa(s)", saida, len(linhas))
    return saida


if __name__ == "__main__":
    main([a.upper() for a in sys.argv[1:]] or TICKERS)
# [fim]
