# Material exclusivamente didático: não é recomendação de investimento.
"""Coleta e análise de dados da bolsa brasileira. Material de estudo:
nada aqui é recomendação de investimento."""
import io
import time
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import requests

CACHE = Path("cache_dados")


# [baixar]
def baixar(url, nome, atualizar=False, validade_dias=7):
    """Baixa e guarda em disco; baixa de novo se a cópia envelhecer."""
    CACHE.mkdir(exist_ok=True)
    destino = CACHE / nome
    velho = (destino.exists() and
             time.time() - destino.stat().st_mtime > validade_dias * 86400)
    if atualizar or velho or not destino.exists():
        r = requests.get(url, timeout=120)
        r.raise_for_status()
        destino.write_bytes(r.content)
    return destino
# [fim]


# [yahoo]
def precos_yahoo(tickers, periodo="5y"):
    """Fechamentos ajustados. Ações da B3 levam o sufixo .SA."""
    import yfinance as yf
    colunas = {}
    for t in tickers:
        codigo = t if t.startswith("^") else f"{t}.SA"
        h = yf.Ticker(codigo).history(period=periodo, auto_adjust=True)
        if h.empty:
            print("sem dados para", t)
            continue
        colunas[t] = h["Close"]
    return pd.DataFrame(colunas)
# [fim]


# [brapi]
def cotacao_brapi(ticker, token=None):
    """Cotação e indicadores pela brapi.dev (token gratuito no site)."""
    cab = {"Authorization": f"Bearer {token}"} if token else {}
    r = requests.get(f"https://brapi.dev/api/quote/{ticker}",
                     params={"modules": "defaultKeyStatistics"},
                     headers=cab, timeout=30)
    r.raise_for_status()
    return r.json()["results"][0]
# [fim]


# [cotahist]
URL_HIST = "https://bvmf.bmfbovespa.com.br/InstDados/SerHist/"


def ler_cotahist(arquivo_zip, tickers):
    """Lê o arquivo anual da B3 (texto de largura fixa, preços sem ajuste)."""
    linhas = []
    with zipfile.ZipFile(arquivo_zip) as z:
        with z.open(z.namelist()[0]) as f:
            for bruta in io.TextIOWrapper(f, encoding="latin1"):
                codigo = bruta[12:24].strip()
                mercado_vista = bruta[24:27] == "010"
                if bruta[:2] == "01" and mercado_vista and codigo in tickers:
                    linhas.append({
                        "data": pd.to_datetime(bruta[2:10], format="%Y%m%d"),
                        "ticker": codigo,
                        "fechamento": int(bruta[108:121]) / 100,
                        "volume": int(bruta[170:188]) / 100,
                    })
    return pd.DataFrame(linhas)


def cotahist(ano, tickers):
    nome = f"COTAHIST_A{ano}.ZIP"
    return ler_cotahist(baixar(URL_HIST + nome, nome), tickers)
# [fim]


# [cvm]
URL_CVM = "https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/"


def ler_cvm(ano, quadro, doc="DFP", consolidado=True):
    """Lê um quadro (BPA, BPP, DRE, DFC_MI) de todas as companhias."""
    d = doc.lower()
    nome = f"{d}_cia_aberta_{ano}.zip"
    arquivo = baixar(f"{URL_CVM}{doc}/DADOS/{nome}", nome)
    tipo = "con" if consolidado else "ind"
    with zipfile.ZipFile(arquivo) as z:
        with z.open(f"{d}_cia_aberta_{quadro}_{tipo}_{ano}.csv") as f:
            t = pd.read_csv(f, sep=";", encoding="latin1",
                            dtype={"CD_CONTA": str, "CNPJ_CIA": str})
    # fica só a versão mais recente de cada entrega (reapresentações)
    chave = ["CNPJ_CIA", "DT_REFER"]
    t = t[t["VERSAO"] == t.groupby(chave)["VERSAO"].transform("max")].copy()
    t["VALOR"] = t["VL_CONTA"] * np.where(t["ESCALA_MOEDA"] == "MIL", 1000, 1)
    return t
# [fim]


# [contas]
CONTAS = {
    "BPA": {"ativo": "1", "circulante_a": "1.01", "caixa": "1.01.01",
            "aplicacoes": "1.01.02", "recebiveis": "1.01.03",
            "imobilizado": "1.02.03"},
    "BPP": {"circulante_p": "2.01", "divida_cp": "2.01.04",
            "nao_circulante_p": "2.02", "divida_lp": "2.02.01",
            "patrimonio": "2.03", "reservas_lucros": "2.03.04",
            "lucros_acum": "2.03.05"},
    "DRE": {"receita": "3.01", "custo": "3.02", "lucro_bruto": "3.03",
            "ebit": "3.05", "lucro": "3.11"},
    "DFC_MI": {"caixa_operacional": "6.01"},
}


def extrair(quadros, cnpj, ordem="ÚLTIMO"):
    """Transforma os quadros em um dicionário de contas de uma empresa."""
    saida = {}
    for nome, mapa in CONTAS.items():
        t = quadros[nome]
        t = t[(t["CNPJ_CIA"] == cnpj) & (t["ORDEM_EXERC"] == ordem)]
        if "DT_INI_EXERC" in t:  # no ITR, fica o acumulado do ano
            t = t[t["DT_INI_EXERC"] == t["DT_INI_EXERC"].min()]
        t = t[t["DT_REFER"] == t["DT_REFER"].max()]
        valores = dict(zip(t["CD_CONTA"], t["VALOR"]))
        for apelido, codigo in mapa.items():
            saida[apelido] = valores.get(codigo, np.nan)
    return saida


def empresa(ano, cnpj, doc="DFP", ordem="ÚLTIMO"):
    quadros = {q: ler_cvm(ano, q, doc) for q in CONTAS}
    return extrair(quadros, cnpj, ordem)
# [fim]


# [ttm]
FLUXOS = ["receita", "custo", "lucro_bruto", "ebit", "lucro",
          "caixa_operacional"]


def ultimos_12_meses(anual, itr_atual, itr_anterior):
    """Ano fechado + acumulado deste ano - mesmo acumulado do ano passado.
    Contas de balanço vêm do trimestre mais recente."""
    saida = dict(itr_atual)
    for c in FLUXOS:
        saida[c] = anual[c] + itr_atual[c] - itr_anterior[c]
    return saida
# [fim]


# [indicadores]
def indicadores(c, valor_mercado=None, aliquota=0.34):
    """Indicadores de uma empresa não financeira a partir das contas."""
    divida = c["divida_cp"] + c["divida_lp"]
    liquida = divida - c["caixa"] - c["aplicacoes"]
    investido = c["patrimonio"] + liquida
    r = {
        "margem_bruta": c["lucro_bruto"] / c["receita"],
        "margem_ebit": c["ebit"] / c["receita"],
        "margem_liquida": c["lucro"] / c["receita"],
        "roe": c["lucro"] / c["patrimonio"],
        "roic": c["ebit"] * (1 - aliquota) / investido,
        "liquidez_corrente": c["circulante_a"] / c["circulante_p"],
        "divida_liquida": liquida,
        "conversao_caixa": c["caixa_operacional"] / c["lucro"],
    }
    if valor_mercado:
        ev = valor_mercado + liquida
        r["pl"] = valor_mercado / c["lucro"]
        r["pvp"] = valor_mercado / c["patrimonio"]
        r["ev_ebit"] = ev / c["ebit"]
    return r
# [fim]


# [piotroski]
def piotroski(a, b):
    """F-score (0 a 9): 'a' é o ano atual e 'b' o anterior."""
    def roa(x):
        return x["lucro"] / x["ativo"]

    def alav(x):
        return x["divida_lp"] / x["ativo"]

    def liq(x):
        return x["circulante_a"] / x["circulante_p"]

    testes = {
        "lucro positivo": a["lucro"] > 0,
        "caixa operacional positivo": a["caixa_operacional"] > 0,
        "ROA melhorou": roa(a) > roa(b),
        "caixa maior que o lucro": a["caixa_operacional"] > a["lucro"],
        "alavancagem caiu": alav(a) < alav(b),
        "liquidez melhorou": liq(a) > liq(b),
        "não emitiu ações": a.get("acoes", 0) <= b.get("acoes", 0),
        "margem bruta melhorou":
            a["lucro_bruto"] / a["receita"] > b["lucro_bruto"] / b["receita"],
        "giro do ativo melhorou":
            a["receita"] / a["ativo"] > b["receita"] / b["ativo"],
    }
    return sum(testes.values()), testes
# [fim]


# [altman]
def altman_z2(c):
    """Z'' de Altman (versão para não industriais e emergentes)."""
    passivo = c["circulante_p"] + c["nao_circulante_p"]
    x1 = (c["circulante_a"] - c["circulante_p"]) / c["ativo"]
    x2 = (c["reservas_lucros"] + c["lucros_acum"]) / c["ativo"]
    x3 = c["ebit"] / c["ativo"]
    x4 = c["patrimonio"] / passivo
    z = 6.56 * x1 + 3.26 * x2 + 6.72 * x3 + 1.05 * x4
    zona = "segura" if z > 2.6 else "atenção" if z >= 1.1 else "risco"
    return z, zona


def acumulos(c, ativo_anterior):
    """Parte do lucro que ainda não virou caixa, sobre o ativo médio."""
    media = (c["ativo"] + ativo_anterior) / 2
    return (c["lucro"] - c["caixa_operacional"]) / media
# [fim]


# [beta]
def beta(precos, ativo, mercado="^BVSP"):
    """Beta por retornos semanais; devolve beta, alfa anual e R²."""
    r = precos[[ativo, mercado]].resample("W-FRI").last().pct_change()
    r = r.dropna()
    b, a = np.polyfit(r[mercado], r[ativo], 1)
    r2 = np.corrcoef(r[mercado], r[ativo])[0, 1] ** 2
    return {"beta": b, "alfa_anual": a * 52, "r2": r2, "n": len(r)}


def modelo_fatores(retorno_excesso, fatores):
    """Regressão do retorno em excesso contra colunas de fatores."""
    d = pd.concat([retorno_excesso.rename("y"), fatores], axis=1).dropna()
    X = np.column_stack([np.ones(len(d)), d[fatores.columns]])
    coef = np.linalg.lstsq(X, d["y"], rcond=None)[0]
    return pd.Series(coef, index=["alfa", *fatores.columns])
# [fim]


# [bcb]
def sgs(serie, inicio, fim):
    """Série do Banco Central. Datas em dd/mm/aaaa; janelas de 10 anos."""
    ini = pd.to_datetime(inicio, dayfirst=True)
    fim = pd.to_datetime(fim, dayfirst=True)
    partes = []
    while ini <= fim:
        ate = min(ini + pd.DateOffset(years=10) - pd.DateOffset(days=1), fim)
        r = requests.get(
            f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{serie}/dados",
            params={"formato": "json",
                    "dataInicial": ini.strftime("%d/%m/%Y"),
                    "dataFinal": ate.strftime("%d/%m/%Y")}, timeout=60)
        r.raise_for_status()
        partes.append(pd.DataFrame(r.json()))
        ini = ate + pd.DateOffset(days=1)
    t = pd.concat(partes)
    indice = pd.to_datetime(t["data"], format="%d/%m/%Y")
    return pd.Series(t["valor"].astype(float).values, index=indice)


def focus(indicador="IPCA", n=200):
    """Medianas anuais da pesquisa Focus (serviço Olinda)."""
    base = ("https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/"
            "v1/odata/ExpectativasMercadoAnuais")
    url = (f"{base}?$filter=Indicador%20eq%20'{indicador}'"
           f"&$orderby=Data%20desc&$top={n}&$format=json")
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    t = pd.DataFrame(r.json()["value"])
    return (t[t["Data"] == t["Data"].max()]
            .groupby("DataReferencia")["Mediana"].first())
# [fim]


# [reverso]
def valor_fcd(fcf, g, taxa, g_final=0.04, anos=10):
    """Valor da firma com crescimento g por 'anos' e depois perpetuidade."""
    fluxos = fcf * (1 + g) ** np.arange(1, anos + 1)
    desconto = (1 + taxa) ** np.arange(1, anos + 1)
    final = fluxos[-1] * (1 + g_final) / (taxa - g_final)
    return (fluxos / desconto).sum() + final / desconto[-1]


def crescimento_implicito(ev_mercado, fcf, taxa, **kw):
    """Qual crescimento o preço atual exige? Busca por bisseção."""
    baixo, alto = -0.30, 0.60
    for _ in range(100):
        meio = (baixo + alto) / 2
        if valor_fcd(fcf, meio, taxa, **kw) > ev_mercado:
            alto = meio
        else:
            baixo = meio
    return meio
# [fim]


# [montecarlo]
def simular_fcd(fcf, n=20000, semente=1):
    """Sorteia crescimento e taxa; devolve a distribuição do valor."""
    rng = np.random.default_rng(semente)
    g = rng.triangular(0.02, 0.06, 0.11, n)
    taxa = rng.triangular(0.11, 0.13, 0.16, n)
    return np.array([valor_fcd(fcf, gi, ti) for gi, ti in zip(g, taxa)])
# [fim]


# [residual]
def lucro_residual(patrimonio, roe, ke, retencao, anos=10, persistencia=0.6):
    """Valor = patrimônio + valor presente do que excede o custo do capital."""
    valor, b = patrimonio, patrimonio
    for t in range(1, anos + 1):
        residual = (roe - ke) * b
        valor += residual / (1 + ke) ** t
        b *= 1 + roe * retencao
    final = residual * persistencia / (1 + ke - persistencia)
    return valor + final / (1 + ke) ** anos
# [fim]


# [formula]
def formula_magica(tabela):
    """Ordena por ebit/EV (preço) e por ROIC (qualidade) e soma as posições."""
    t = tabela[(tabela["ev"] > 0) & (tabela["ebit"] > 0)].copy()
    t["earnings_yield"] = t["ebit"] / t["ev"]
    t["posicao"] = (t["earnings_yield"].rank(ascending=False)
                    + t["roic"].rank(ascending=False))
    return t.sort_values("posicao")
# [fim]


# [cadastro]
def cnpj_por_ticker(ticker, ano):
    """Procura o CNPJ no Formulário Cadastral (FCA) da CVM."""
    nome = f"fca_cia_aberta_{ano}.zip"
    arquivo = baixar(f"{URL_CVM}FCA/DADOS/{nome}", nome)
    with zipfile.ZipFile(arquivo) as z:
        with z.open(f"fca_cia_aberta_valor_mobiliario_{ano}.csv") as f:
            t = pd.read_csv(f, sep=";", encoding="latin1", dtype=str)
    col_cnpj = next(c for c in t.columns if "cnpj" in c.lower())
    col_cod = next(c for c in t.columns if "codigo_negociacao" in c.lower())
    achado = t[t[col_cod].str.strip().str.upper() == ticker.upper()]
    if achado.empty:
        raise KeyError(f"{ticker} não encontrado no FCA {ano}")
    return achado[col_cnpj].iloc[-1]
# [fim]
