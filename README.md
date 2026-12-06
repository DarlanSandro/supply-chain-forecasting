# Supply Chain Forecasting — Previsão de Demanda e Política Ótima de Estoque

> **Estudo de Caso Interativo e Simulador Web:** [darlansandro.com.br/projeto_supply_chain_forecasting-pt.html](https://darlansandro.com.br/projeto_supply_chain_forecasting-pt.html)

Projeto completo de Ciência de Dados aplicada a **Supply Chain Analytics** seguindo rigorosamente as **6 fases do CRISP-DM** — do entendimento financeiro do negócio até a política de sugestão de pedido de compra auditável para um Centro de Distribuição que abastece 144 lojas de varejo.

---

## Problema de Negócio

- **Decisão operacional:** definir a cada 14 dias quantas unidades pedir aos fornecedores para cada SKU no CD.
- **Horizonte contratual:** Lead Time ($L = 14$ dias) + Ciclo de Revisão ($R = 14$ dias) $\rightarrow$ **$H = 28$ dias**.
- **Assimetria econômica ($15:1$):**
  - Faltar 1 unidade (ruptura / margem perdida): $C_u = 30\%$ do preço.
  - Sobrar 1 unidade no período (capital + armazenagem): $C_o = 2\%$ do preço.
  - **Nível de Serviço Ótimo (Newsvendor):** $SL^* = \frac{C_u}{C_u + C_o} = \mathbf{93{,}75\%}$.

---

## Principais Resultados (`P0131` — Produto Piloto)

### 1. Janela de Teste Temporal (28 dias: `2019-10-04` a `2019-10-31`)

| Modelo | WMAPE (%) | Viés (%) |
| :--- | ---: | ---: |
| **SARIMAX (2,1,2)(1,1,1,7) + Promoção** | **8,45%** | **+1,15%** |
| Holt-Winters Aditivo | 9,30% | -3,82% |
| Naive Sazonal (Baseline 7d) | 10,17% | -1,84% |
| SARIMA (2,1,2)(1,1,1,7) | 10,29% | +2,26% |
| Média 4 Semanas (Processo Atual) | 17,18% | +3,79% |

### 2. Validação em 12 Origens Móveis e Simulação Financeira (Critério 3 Decisivo)

| Modelo | Estoque de Segurança ($SL=93{,}75\%$) | Custo Médio / Período | Economia Anual (13 per.) | Veredicto |
| :--- | ---: | ---: | ---: | :--- |
| **SARIMAX + Promoção** | **428,49 un.** | **R$ 118,85** | **+R$ 367,40 (-19,2%)** | **APROVADO** |
| Média 4 Semanas (Atual) | 2.111,94 un. | R$ 147,11 | Referência | Baseline |
| Holt-Winters Aditivo | 1.484,22 un. | R$ 160,13 | -R$ 169,36 (+8,9%) | **REPROVADO** |

> **Principal aprendizado:** o *Holt-Winters* teve bom WMAPE médio, mas deu prejuízo em reais frente ao processo atual por falhar nos picos promocionais (onde faltar custa 15x mais). Apenas o **SARIMAX + Promoção** cumpriu os 3 critérios simultaneamente e atendeu **100% das 8.158 vendas do teste sem nenhuma ruptura**.

---

## Estrutura do Repositório

- `projeto_previsao_demanda.ipynb` — Notebook completo das 6 fases do CRISP-DM, gráficos, backtest de 12 origens, simulação financeira e respostas às perguntas do estudo de caso.
- `00_diagnostico_ambiente.py` — Script de diagnóstico de ambiente e dependências.
- `01_exportar_dados_powerbi.py` — Script de exportação das tabelas consolidadas em CSV.
- `demanda.csv` e `demanda_por_loja.csv` — Bases históricas diárias do estudo de caso.

## Como Reproduzir

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install numpy pandas matplotlib scikit-learn scipy statsmodels joblib ipykernel
```

Abra `projeto_previsao_demanda.ipynb` no VS Code selecionando o kernel `.venv` e execute as células em ordem.

---

**Autor:** Darlan Sandro — [Portfólio Web](https://darlansandro.com.br/) | [LinkedIn](https://www.linkedin.com/in/darlansandro)
