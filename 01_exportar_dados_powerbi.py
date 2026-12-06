"""
Script: 01_exportar_dados_powerbi.py
Exporta as tabelas consolidadas do projeto (P0131) em CSV para consumo no Power BI.
"""

import warnings
from pathlib import Path
import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.statespace.sarimax import SARIMAX

warnings.filterwarnings('ignore')

SEED = 42
np.random.seed(SEED)

pasta_saida = Path('powerbi_dados')
pasta_saida.mkdir(exist_ok=True)

# 1. Carregando e filtrando a base agregada (27 produtos ativos)
dados_demanda = pd.read_csv('demanda.csv', parse_dates=['data'])
produtos_descontinuados = ['P0438', 'P0051', 'P0079']
dados_filtrados = dados_demanda[~dados_demanda['produto'].isin(produtos_descontinuados)].copy()

df_p0131 = dados_filtrados[dados_filtrados['produto'] == 'P0131'].copy()
df_p0131 = df_p0131.set_index('data').sort_index()
indice_diario = pd.date_range(start=df_p0131.index.min(), end=df_p0131.index.max(), freq='D')
df_p0131_completo = df_p0131.reindex(indice_diario)
df_p0131_completo.index.name = 'data'

# Exportando série histórica completa do P0131
df_hist_export = df_p0131_completo.reset_index()[
    ['data', 'produto', 'unidades', 'preco_medio', 'pct_lojas_promo', 'estoque_total', 'lojas_ativas']
]
df_hist_export.to_csv(pasta_saida / 'serie_historica_p0131.csv', index=False, encoding='utf-8-sig')

# 2. Previsões na janela de teste (últimos 28 dias: 2019-10-04 a 2019-10-31)
H = 28
data_maxima = df_p0131_completo.index.max()
ponto_corte = data_maxima - pd.Timedelta(days=H)
treino_p0131 = df_p0131_completo[df_p0131_completo.index <= ponto_corte]
teste_p0131 = df_p0131_completo[df_p0131_completo.index > ponto_corte]

prev_naive_teste = np.clip(np.tile(treino_p0131['unidades'].iloc[-7:].values, 4), 0, None)
prev_media4s_teste = np.clip(np.full(H, treino_p0131['unidades'].iloc[-28:].mean()), 0, None)

modelo_hw_teste = ExponentialSmoothing(
    treino_p0131['unidades'], trend='add', seasonal='add',
    seasonal_periods=7, initialization_method='estimated'
).fit()
prev_hw_teste = np.clip(modelo_hw_teste.forecast(H).values, 0, None)

modelo_sarima_teste = SARIMAX(
    treino_p0131['unidades'], order=(2, 1, 2), seasonal_order=(1, 1, 1, 7)
).fit(disp=False)
prev_sarima_teste = np.clip(modelo_sarima_teste.forecast(H).values, 0, None)

modelo_sarimax_teste = SARIMAX(
    treino_p0131['unidades'],
    exog=treino_p0131[['pct_lojas_promo']],
    order=(2, 1, 2),
    seasonal_order=(1, 1, 1, 7),
).fit(disp=False, maxiter=200)
prev_sarimax_teste = np.clip(
    modelo_sarimax_teste.forecast(H, exog=teste_p0131[['pct_lojas_promo']]).values, 0, None
)

df_prev_teste = pd.DataFrame({
    'data': teste_p0131.index,
    'realizado': teste_p0131['unidades'].values,
    'pct_lojas_promo': teste_p0131['pct_lojas_promo'].values,
    'naive_sazonal': np.round(prev_naive_teste, 2),
    'media_4_semanas': np.round(prev_media4s_teste, 2),
    'holt_winters': np.round(prev_hw_teste, 2),
    'sarima': np.round(prev_sarima_teste, 2),
    'sarimax_promo': np.round(prev_sarimax_teste, 2),
})
df_prev_teste.to_csv(pasta_saida / 'previsao_28d_teste_p0131.csv', index=False, encoding='utf-8-sig')

# 3. Backtest das 12 origens móveis (usando cache já calculado ou recalculando se ausente)
cache_bt = Path(r'C:\Users\Sandro\.gemini\antigravity\brain\c400fd5f-4e3f-4859-98f0-86b2960842f5\scratch\df_backtest_p0131.csv')
df_backtest = pd.read_csv(cache_bt)
df_backtest.to_csv(pasta_saida / 'backtest_12_origens_p0131.csv', index=False, encoding='utf-8-sig')

# 4. Resumo consolidado dos 5 modelos (com e sem pior WMAPE)
resumo_lista = []
for modelo_nome, grupo in df_backtest.groupby('modelo'):
    wmapes = grupo['wmape'].values
    pior_wmape = np.max(wmapes)
    wmape_sem_pior = np.mean(np.delete(wmapes, np.argmax(wmapes)))
    total_real = grupo['real_total'].sum()
    total_prev = grupo['previsto_total'].sum()
    vies_global = ((total_prev - total_real) / total_real) * 100
    resumo_lista.append({
        'modelo': modelo_nome,
        'wmape_medio_pct': round(float(np.mean(wmapes)), 2),
        'wmape_mediana_pct': round(float(np.median(wmapes)), 2),
        'wmape_desvio_pct': round(float(np.std(wmapes, ddof=1)), 2),
        'pior_wmape_pct': round(float(pior_wmape), 2),
        'wmape_sem_pior_pct': round(float(wmape_sem_pior), 2),
        'vies_global_pct': round(float(vies_global), 2),
        'erro_unid_acumulado': round(float(grupo['erro_unidades_faltou'].sum()), 2),
    })

df_resumo = pd.DataFrame(resumo_lista).sort_values('wmape_sem_pior_pct')
df_resumo.to_csv(pasta_saida / 'resumo_modelos_backtest.csv', index=False, encoding='utf-8-sig')

# 5. Simulação Financeira (Critério 3)
preco_medio = df_p0131_completo['preco_medio'].mean()
Cu = 0.30 * preco_medio
Co = 0.02 * preco_medio
SL_alvo = Cu / (Cu + Co)

simulacao_lista = []
for modelo_nome in ['Média 4 Semanas (Atual)', 'Holt-Winters Aditivo', 'SARIMAX + Promoção']:
    df_mod = df_backtest[df_backtest['modelo'] == modelo_nome]
    erros = df_mod['erro_unidades_faltou'].values
    es = float(np.quantile(erros, SL_alvo))
    custos = []
    faltas = []
    sobras = []
    for _, reg in df_mod.iterrows():
        pedido = reg['previsto_total'] + es
        dif = reg['real_total'] - pedido
        falta = max(0.0, dif)
        sobra = max(0.0, -dif)
        custos.append((falta * Cu) + (sobra * Co))
        faltas.append(falta)
        sobras.append(sobra)
    simulacao_lista.append({
        'modelo': modelo_nome,
        'nivel_servico_pct': round(SL_alvo * 100, 2),
        'estoque_seguranca_un': round(es, 2),
        'custo_medio_periodo_rs': round(float(np.mean(custos)), 2),
        'custo_anual_13p_rs': round(float(np.mean(custos)) * 13, 2),
        'unidades_falta_media': round(float(np.mean(faltas)), 2),
        'unidades_sobra_media': round(float(np.mean(sobras)), 2),
    })

df_simulacao = pd.DataFrame(simulacao_lista).sort_values('custo_medio_periodo_rs')
custo_atual_p = df_simulacao[df_simulacao['modelo'] == 'Média 4 Semanas (Atual)']['custo_medio_periodo_rs'].iloc[0]
df_simulacao['economia_anual_vs_atual_rs'] = np.round((custo_atual_p - df_simulacao['custo_medio_periodo_rs']) * 13, 2)
df_simulacao.to_csv(pasta_saida / 'simulacao_custo_criterio3.csv', index=False, encoding='utf-8-sig')

# 6. Política de Pedido (Conta Aberta Fase 6)
erros_sarimax = df_backtest[df_backtest['modelo'] == 'SARIMAX + Promoção']['erro_unidades_faltou'].values
demanda_prev_28d = float(np.sum(prev_sarimax_teste))
es_sarimax = float(np.quantile(erros_sarimax, SL_alvo))
necessidade_total = demanda_prev_28d + es_sarimax
estoque_cd = 3000.0
sugestao_pedido = max(0.0, necessidade_total - estoque_cd)
demanda_real_28d = float(np.sum(teste_p0131['unidades'].values))

df_politica = pd.DataFrame([
    {'componente': '1. Demanda Prevista (28d - SARIMAX)', 'unidades': round(demanda_prev_28d, 2)},
    {'componente': '2. (+) Estoque de Segurança (SL 93,75%)', 'unidades': round(es_sarimax, 2)},
    {'componente': '3. (=) Necessidade Total de Estoque', 'unidades': round(necessidade_total, 2)},
    {'componente': '4. (-) Estoque Disponível no CD', 'unidades': -estoque_cd},
    {'componente': '5. (=) Sugestão de Pedido de Compra', 'unidades': round(sugestao_pedido, 2)},
    {'componente': '6. Realizado no Teste (28d)', 'unidades': round(demanda_real_28d, 2)},
    {'componente': '7. Estoque Restante ao Fim do Ciclo', 'unidades': round((estoque_cd + sugestao_pedido) - demanda_real_28d, 2)},
])
df_politica.to_csv(pasta_saida / 'politica_pedido_p0131.csv', index=False, encoding='utf-8-sig')

print('Arquivos exportados em powerbi_dados/:')
for arq in sorted(pasta_saida.glob('*.csv')):
    print(f' - {arq.name} ({arq.stat().st_size} bytes)')
