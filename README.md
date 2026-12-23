<div align="center">

# 🧮 Finanças & Estatística com Python

### Aprender fazendo: cada conceito vira código que você roda e modifica

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-F37626?logo=jupyter&logoColor=white)
![Notebooks](https://img.shields.io/badge/notebooks-5-6D28D9)
![Idioma](https://img.shields.io/badge/idioma-português-009C3B)

</div>

---

> ### ⚠️ Aviso importante
> Este repositório tem **apenas conteúdo de estudo**, com finalidade educacional. **Nada aqui é recomendação de investimento**, oferta ou sugestão de compra ou venda de qualquer ativo, nem consultoria financeira.
> Empresas, carteiras e números são, em geral, fictícios ou simulados, e o material pode conter erros. Resultados passados ou simulados não garantem resultados futuros. Para decidir sobre o seu dinheiro, procure um profissional habilitado.

---

## 👋 Sobre

Cinco notebooks de estudo que respondem a perguntas como *"essa ação está cara?"*, *"quanto posso perder amanhã?"* e *"qual a chance de o estoque acabar?"*, sempre com código.

## 🗺️ Por onde começar

```mermaid
flowchart LR
    A[🎲 Processos<br>Estocásticos] --> B[📐 Modelos<br>Lineares]
    B --> C[💻 Métodos<br>Computacionais]
    D[📊 Análise<br>Fundamentalista] --> C
    C --> E[📈 Finanças<br>Quantitativas]
```

É só uma sugestão: cada notebook pode ser aberto sozinho.

---

## 📚 Os notebooks

### 📊 Análise Fundamentalista de Investimentos

**Quanto vale uma empresa?** Das demonstrações contábeis ao preço justo.

`Múltiplos` `Fluxo de caixa descontado` `Custo de capital` `Black-Scholes` `Opções reais`

📄 [Ver notebook](Notebook%20Analise%20Fundamentalista.ipynb) · 282 células

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/francisconetodata/notebooks-processo-estocasticos-financas/blob/main/Notebook%20Analise%20Fundamentalista.ipynb)

---

### 💻 Métodos Computacionais em Finanças

**Deixe o computador fazer as contas.** Simulação, otimização de carteiras e derivativos.

`Monte Carlo` `Bootstrap` `Markowitz` `CAPM` `Derivativos` `Black-Litterman`

📄 [Ver notebook](Notebook%20Metodos%20Computacionais%20em%20Financas.ipynb) · 891 células

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/francisconetodata/notebooks-processo-estocasticos-financas/blob/main/Notebook%20Metodos%20Computacionais%20em%20Financas.ipynb)

---

### 📈 Finanças Quantitativas

**Medir o risco antes que ele apareça.** Casos práticos com cara de ciência de dados.

`VaR e CVaR` `Programação linear` `Séries temporais` `Kelly` `Machine learning`

📄 [Ver notebook](Notebook%20Financas%20Quantitativas.ipynb) · 152 células

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/francisconetodata/notebooks-processo-estocasticos-financas/blob/main/Notebook%20Financas%20Quantitativas.ipynb)

---

### 📐 Teoria dos Modelos Lineares

**Da reta de regressão à floresta aleatória.**

`Regressão` `Resíduos` `ANOVA` `Ridge` `LASSO` `Random Forest`

📄 [Ver notebook](Notebook%20Modelos%20Lineares.ipynb) · 221 células

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/francisconetodata/notebooks-processo-estocasticos-financas/blob/main/Notebook%20Modelos%20Lineares.ipynb)

---

### 🎲 Introdução aos Processos Estocásticos

**O acaso ao longo do tempo.** Do lançamento de moedas às cadeias de Markov.

`Probabilidade` `Variáveis aleatórias` `Teoremas-limite` `Espectro` `Poisson` `Markov`

📄 [Ver notebook](Notebook%20Processos%20Estocasticos.ipynb) · 477 células

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/francisconetodata/notebooks-processo-estocasticos-financas/blob/main/Notebook%20Processos%20Estocasticos.ipynb)

---

## ⚡ Um gostinho

Se você aposta sempre R$ 1 numa moeda honesta, começando com R$ 10, qual a chance de quebrar em até 100 jogadas?

```python
import numpy as np

rng = np.random.default_rng(42)
passos = rng.choice([-1, 1], size=(100_000, 100))
saldo = 10 + passos.cumsum(axis=1)
print(f"Chance de quebrar: {(saldo.min(axis=1) <= 0).mean():.1%}")
```

## 🚀 Como executar

**No navegador:** clique no botão **Abrir no Colab** do notebook escolhido e depois em *Ambiente de execução → Executar tudo*.

**No seu computador:**

```bash
git clone https://github.com/francisconetodata/notebooks-processo-estocasticos-financas.git
cd notebooks-processo-estocasticos-financas
python3.11 -m venv .venv
source .venv/bin/activate        # no Windows: .venv\Scripts\activate
pip install -r requirements.txt
jupyter notebook
```

> 💡 Execute as células **de cima para baixo**: a primeira célula de código prepara as funções usadas nas demais.

## 📁 Dados

O notebook de **Modelos Lineares** usa o arquivo `boston_corrected.txt`, que deve ficar na mesma pasta. No Colab, envie o arquivo pelo painel 📂 antes de executar.

> ⚠️ A base *Boston Housing* é um clássico didático, mas inclui uma variável construída a partir de critério racial e é criticada por isso. Use apenas para estudo.

## 📖 Referência

KAY, S. *Intuitive Probability and Random Processes Using MATLAB*. Springer, 2005 (base da sequência de Processos Estocásticos, aqui em Python).

## 📝 Aviso

Conteúdo exclusivamente para estudos. **Não é recomendação de investimento.**

---

<div align="center">

**Achou um erro ou tem uma ideia?** Abra uma *issue*.

⭐ Se foi útil, deixe uma estrela!

</div>
