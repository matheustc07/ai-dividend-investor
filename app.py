import streamlit as st
import pandas as pd
from pathlib import Path
from src.portfolio import init_db, get_state, add_monthly_contribution, run_simulated_cycle, get_orders, get_dividends
from src.strategy import WATCHLIST, evaluate_candidates

st.set_page_config(page_title="AI Dividend Investor", page_icon="📈", layout="wide")
init_db()

st.title("📈 AI Dividend Investor")
st.caption("Versão 0.1 • Simulação local • Sem dinheiro real e sem ordens reais")

state = get_state()
with st.sidebar:
    st.header("Configurações")
    st.info("Modo ativo: SIMULAÇÃO LOCAL")
    monthly_brl = st.number_input("Aporte mensal planejado (BRL)", min_value=0.0, value=100.0, step=10.0)
    fx = st.number_input("Câmbio BRL/USD usado na simulação", min_value=0.01, value=5.50, step=0.05,
                         help="Valor ilustrativo. Atualize manualmente com o custo efetivo da sua remessa.")
    conversion_cost = st.number_input("Custo estimado de câmbio/remessa (%)", min_value=0.0, max_value=30.0, value=2.0, step=0.5)
    max_order = st.number_input("Limite máximo por ordem (USD)", min_value=1.0, value=10.0, step=1.0)
    st.caption("O câmbio e os preços desta versão são parâmetros de simulação, não cotações ao vivo.")

st.subheader("Visão geral")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Caixa simulado", f"US$ {state['cash_usd']:.2f}")
c2.metric("Aportes acumulados", f"R$ {state['contributions_brl']:.2f}")
c3.metric("Dividendos guardados", f"US$ {state['dividends_usd']:.2f}")
c4.metric("Posições", str(len(state["positions"])))

st.divider()
st.subheader("Aporte mensal")
usd_net = (monthly_brl / fx) * (1 - conversion_cost / 100) if fx else 0
st.write(f"Com os parâmetros acima, R$ {monthly_brl:.2f} equivaleriam a **US$ {usd_net:.2f}** líquidos na simulação.")
if st.button("Registrar aporte simulado", type="primary"):
    add_monthly_contribution(monthly_brl, usd_net)
    st.success("Aporte registrado no caixa simulado.")
    st.rerun()

st.subheader("Universo inicial para estudo")
st.warning("A lista é apenas uma lista de observação. Não é recomendação de compra. As cotações abaixo são fictícias e servem somente para testar o fluxo.")
candidates = evaluate_candidates()
st.dataframe(pd.DataFrame(candidates), use_container_width=True, hide_index=True)

st.subheader("Motor de decisão")
st.write("A primeira versão usa regras fixas e transparentes. A IA generativa não envia ordens.")
if st.button("Executar ciclo automático de simulação"):
    result = run_simulated_cycle(max_order)
    if result:
        st.success(result)
    else:
        st.info("Nenhuma compra simulada foi feita: caixa insuficiente, limite atingido ou nenhum ativo elegível.")
    st.rerun()

st.subheader("Carteira simulada")
positions = state["positions"]
if positions:
    df = pd.DataFrame([{"Ativo": k, "Quantidade": round(v["qty"], 6), "Preço médio (USD)": round(v["avg_price"], 2),
                        "Valor investido (USD)": round(v["cost"], 2)} for k, v in positions.items()])
    st.dataframe(df, use_container_width=True, hide_index=True)
else:
    st.info("Ainda não há posições. Registre um aporte e execute um ciclo de simulação.")

left, right = st.columns(2)
with left:
    st.subheader("Ordens simuladas")
    orders = get_orders()
    st.dataframe(pd.DataFrame(orders), use_container_width=True, hide_index=True) if orders else st.caption("Nenhuma ordem.")
with right:
    st.subheader("Dividendos")
    dividends = get_dividends()
    st.dataframe(pd.DataFrame(dividends), use_container_width=True, hide_index=True) if dividends else st.caption("Nenhum dividendo registrado.")

st.divider()
st.caption("Aviso: simulação educacional. Não representa desempenho futuro. Paper trading da corretora também pode não simular dividendos; nesta versão os dividendos só aparecem quando forem lançados manualmente.")
