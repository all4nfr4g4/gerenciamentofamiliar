#!/usr/bin/env python3
"""Family Finance Manager - A sophisticated personal finance dashboard.

Features:
- Category-based expense tracking (housing, food, transport, education, car, subscriptions)
- Monthly budget planning and variance analysis
- School/education expense management (tuition, modules, fees)
- Car ownership costs (fuel, insurance, maintenance)
- Home/condo expenses (condo fee, utilities, IPTU)
- Subscription and plans monitoring
- Interactive charts and reports
- Data persistence via JSON
"""

import json
import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date, timedelta
from typing import Dict, List, Any, Optional
import base64
import requests

# ─── Path Configuration for Streamlit Cloud ──────────────────────────────────
# Streamlit Cloud defines the working directory as the repo root.
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "family_finance.json")
# Fallback for Streamlit Cloud
if not os.path.exists(DATA_FILE):
    DATA_FILE = os.path.join("data", "family_finance.json")
# ─────────────────────────────────────────────────────────────────────────────

# ─── Page Configuration ────────────────────────────────────────────────────
st.set_page_config(
    page_title="Gerenciamento Familiar Financeiro",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Constants & Default Structures ────────────────────────────────────────
CATEGORY_COLORS = {
    "Moradia": "#FF6B6B",
    "Alimentação": "#FF8C42",
    "Transporte": "#4ECDC4",
    "Educação": "#44A08D",
    "Saúde": "#FFE65B",
    "Lazer": "#9B59B6",
    "Subscrições": "#37A0FF",
    "Salário": "#2ECC71",
}

DEFAULT_CATEGORIES = {
    "renda": ["Salário"],
    "despesas": [
        "Moradia (Condomínio)",
        "Moradia (IPTG/IMO)",
        "Alimentação",
        "Transporte (Combustível)",
        "Transporte (Público)",
        "Carro (Seguro)",
        "Carro (Manutenção)",
        "Educação (Mensalidade)",
        "Educação (Material)",
        "Saúde",
        "Lazer",
        "Subscrições (Streaming)",
        "Subscrições (Apps)",
        "Outras",
        "Academia",
        "Internet",
        "Celular",
    ],
}

DEFAULT_DATA = {
    "meses": [],
    "lancamentos": [],  # list of dicts: {data, categoria, descricao, valor, tipo}
    "budgets": {},       # dict: {categoria: valor_orcado}
    "escola_modulos": [],  # [{nome, mensalidade, inicio, fim, pago, meses_restante}]
    "carro": {
        "seguro_mensal": 0.0,
        "combustivel_mensal": 0.0,
        "manutencao_mensal": 0.0,
        "ultima_manutencao": None,
        "prox_manutencao": None,
    },
    "subs": {
        "streaming": [],
        "apps": [],
    },
}


# ─── Helpers ────────────────────────────────────────────────────────────────
def load_data() -> Dict:
    """Load data from JSON file, or return defaults."""
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            # Ensure all expected keys exist
            for key in DEFAULT_DATA:
                if key not in data:
                    data[key] = DEFAULT_DATA[key]
            return data
        except Exception:
            pass
    return DEFAULT_DATA.copy()


def save_data(data: Dict) -> None:
    """Save data to JSON file and GitHub for persistence."""
    # Save locally first
    st.cache_data.clear()
    data_dir = os.path.dirname(DATA_FILE)
    os.makedirs(data_dir, exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    # Also try to save to GitHub for persistence (Streamlit Cloud)
    try:
        import base64
        import requests
        github_token = os.environ.get("GITHUB_TOKEN", "")
        if github_token:
            save_to_github(data, github_token)
    except Exception:
        pass  # Fail silently, local save still works


def save_to_github(data: Dict, token: str) -> None:
    """Commit data to GitHub repository for persistence."""
    repo = "all4nfr4g4/gerenciamentofamiliar"
    path = "data/family_finance.json"
    api_url = f"https://api.github.com/repos/{repo}/contents/{path}"
    
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
    }
    
    # Get current file SHA
    try:
        resp = requests.get(api_url, headers=headers, timeout=10)
        sha = resp.json().get("sha", "") if resp.status_code == 200 else ""
    except:
        sha = ""
    
    content = base64.b64encode(json.dumps(data, indent=2, ensure_ascii=False).encode()).decode()
    
    payload = {
        "message": "Update family finance data",
        "content": content,
        "branch": "main",
    }
    if sha:
        payload["sha"] = sha
    
    requests.put(api_url, headers=headers, json=payload, timeout=10)


def fmtBR(val: float) -> str:
    """Format number as Brazilian real."""
    return f"R$ {val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def add_lancamento(data: Dict, categoria: str, descricao: str, valor: float, tipo: str) -> Dict:
    """Add a launch/transaction to data."""
    now = datetime.now()
    lancamento = {
        "data": now.strftime("%Y-%m-%d"),
        "categoria": categoria,
        "descricao": descricao,
        "valor": float(valor),
        "tipo": tipo,  # "receita" or "despesa"
    }
    data["lancamentos"].append(lancamento)
    return data


def filter_by_type(df: pd.DataFrame, tipo: str) -> pd.DataFrame:
    """Safely filter DataFrame by tipo column, handling empty DataFrames."""
    if df.empty:
        return df
    return df[df["tipo"] == tipo]


def safe_date_range_min_max(df: pd.DataFrame, date_col: str = "data") -> tuple:
    """Safely get min/max dates for date_range, handling edge cases."""
    if df.empty:
        return date.today(), date.today()
    try:
        min_date = pd.to_datetime(df[date_col].min())
        max_date = pd.to_datetime(df[date_col].max())
        return min_date.date(), max_date.date()
    except Exception:
        return date.today(), date.today()


# ─── Session State Init ────────────────────────────────────────────────────
if "data" not in st.session_state:
    st.session_state.data = load_data()

if "edit_mode" not in st.session_state:
    st.session_state.edit_mode = None  # None or {"index", "field"}

# ─── Load data ────────────────────────────────────────────────────────────
data = st.session_state.data

# ─── Sidebar Navigation ────────────────────────────────────────────────────
st.sidebar.title("🏠 Gerenciamento Familiar")
page = st.sidebar.radio(
    "Menu",
    [
        "Visão Geral",
        "Lançamentos",
        "Orçamento Mensal",
        "Despesas do Carro",
        "Despesas da Casa (Condomínio)",
        "Escola/Crínica",
        "Subscrições e Planos",
        "Relatórios e Gráficos",
        "Configurações",
    ],
)

# ─── Common utilities ─────────────────────────────────────────────────────
def receitas_total(data: Dict) -> float:
    return sum(l["valor"] for l in data["lancamentos"] if l["tipo"] == "receita")


def despesas_total(data: Dict) -> float:
    return sum(l["valor"] for l in data["lancamentos"] if l["tipo"] == "despesa")


def saldo_total(data: Dict) -> float:
    return receitas_total(data) - despesas_total(data)


# ─── PAGE: Visão Geral ────────────────────────────────────────────────────
if page == "Visão Geral":
    st.title("📊 Visão Geral")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Saldo Total", fmtBR(saldo_total(data)))
    with col2:
        st.metric("Receitas Totais", fmtBR(receitas_total(data)))
    with col3:
        st.metric("Despesas Totais", fmtBR(despesas_total(data)))

    st.subheader("Lançamentos Recentes")
    lanc_df = pd.DataFrame(data["lancamentos"])
    if not lanc_df.empty:
        lanc_df["data"] = pd.to_datetime(lanc_df["data"])
        lanc_df = lanc_df.sort_values("data", ascending=False).head(10)
        st.dataframe(
            lanc_df[["data", "categoria", "descricao", "valor", "tipo"]]
            .style.format({"valor": fmtBR})
            .hide(axis="index"),
            use_container_width=True,
        )
    else:
        st.info("Nenhum lançamento ainda. Use a aba 'Lançamentos' para adicionar.")

    # Simple pie by category
    st.subheader("Distribuição de Despesas por Categoria")
    despesas_df = filter_by_type(pd.DataFrame(data["lancamentos"]), "despesa")
    if not despesas_df.empty:
        cat_sum = despesas_df.groupby("categoria")["valor"].sum().reset_index()
        fig = px.pie(
            cat_sum,
            values="valor",
            names="categoria",
            title="Despesas por Categoria",
            color="categoria",
            color_discrete_map=CATEGORY_COLORS,
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Não há despesas para graficar.")


# ─── PAGE: Lançamentos ────────────────────────────────────────────────────
elif page == "Lançamentos":
    st.title("💰 Lançamentos")
    st.caption("Adicione receitas e despesas do dia a dia")

    with st.form(key="lancamento_form", clear_on_submit=True):
        col_a, col_b = st.columns(2)
        with col_a:
            tipo = st.radio("Tipo", ["Receita", "Despesa"], horizontal=True)
            categoria = st.selectbox("Categoria", DEFAULT_CATEGORIES["despesas"] if tipo == "Despesa" else ["Salário"])
            descricao = st.text_input("Descrição")
        with col_b:
            valor = st.number_input("Valor (R$)", min_value=0.0, step=10.0, format="%.2f")
            data_lanc = st.date_input("Data", value=date.today())

        submitted = st.form_submit_button("Salvar Lançamento")

        if submitted and descricao.strip():
            data = add_lancamento(
                data, categoria, descricao, valor, "receita" if tipo == "Receita" else "despesa"
            )
            st.session_state.data = data
            save_data(data)
            st.success("Lançamento salvo com sucesso!")
            st.rerun()
        elif submitted:
            st.error("Por favor, digite uma descrição.")

    st.markdown("---")
    st.subheader("Lançamentos Existentes")
    lanc_df = pd.DataFrame(data["lancamentos"])
    if not lanc_df.empty:
        lanc_df["data"] = pd.to_datetime(lanc_df["data"])
        lanc_df = lanc_df.sort_values("data")
        edited = st.data_editor(
            lanc_df[
                [
                    "data",
                    "categoria",
                    "descricao",
                    "valor",
                    "tipo",
                ]
            ],
            use_container_width=True,
        )
    else:
        st.info("Nenhum lançamento ainda.")


# ─── PAGE: Orçamento Mensal ────────────────────────────────────────────────
elif page == "Orçamento Mensal":
    st.title("📋 Orçamento Mensal")
    st.caption("Defina metas de gastos por categoria")

    with st.form(key="budget_form"):
        st.subheader("Definir Orçamentos por Categoria")
        new_budgets = {}
        for cat in DEFAULT_CATEGORIES["despesas"]:
            current = st.number_input(
                f"Orçamento - {cat}",
                min_value=0.0,
                value=data.get("budgets", {}).get(cat, 0.0),
                step=50.0,
                format="%.2f",
                key=f"budget_{cat}",
            )
            new_budgets[cat] = current
        submit_budget = st.form_submit_button("Salvar Orçamentos")

    if submit_budget:
        data["budgets"] = new_budgets
        st.session_state.data = data
        save_data(data)
        st.success("Orçamentos salvos!")
        st.rerun()

    st.markdown("---")
    st.subheader("Performance vs Orçamento")
    if data.get("budgets"):
        # Build comparison
        lancamentos_df = pd.DataFrame(data["lancamentos"])
        if not lancamentos_df.empty:
            despesa_por_cat = (
                filter_by_type(lancamentos_df, "despesa")
                .groupby("categoria")["valor"]
                .sum()
                .reset_index()
            )
            comparison = despesa_por_cat.merge(
                pd.DataFrame(list(data["budgets"].items()), columns=["categoria", "orcado"]),
                on="categoria",
                how="outer",
            ).fillna(0)
            comparison["variancia"] = comparison["valor"] - comparison["orcado"]

            fig = px.bar(
                comparison,
                x="categoria",
                y=["valor", "orcado"],
                title="Despesa Real vs Orçamento",
                barmode="group",
                color_discrete_map={"valor": "#FF6B6B", "orcado": "#4ECDC4"},
            )
            st.plotly_chart(fig, use_container_width=True)

            # Safe formatting without highlight_negative (may not be available)
            st.dataframe(
                comparison.style.format({"valor": fmtBR, "orcado": fmtBR, "variancia": fmtBR}),
                use_container_width=True,
            )
        else:
            st.info("Nenhum lançamento para comparar com orçamento.")
    else:
        st.info("Nenhum orçamento definido ainda. Defina na seção acima.")


# ─── PAGE: Despesas do Carro ───────────────────────────────────────────────
elif page == "Despesas do Carro":
    st.title("🚗 Despesas do Carro")
    st.caption("Controle custos de propriedade do veículo")

    c = data.setdefault("carro", DEFAULT_DATA["carro"])

    # Handle date conversion safely
    def get_date_value(date_str):
        if date_str:
            try:
                return pd.to_datetime(date_str).date()
            except:
                return None
        return None

    ultima_default = get_date_value(c["ultima_manutencao"]) or date.today()
    prox_default = get_date_value(c["prox_manutencao"]) or (date.today() + timedelta(days=30))

    with st.form(key="carro_form"):
        col1, col2 = st.columns(2)
        with col1:
            seguro = st.number_input("Seguro Mensal (R$)", min_value=0.0, value=c["seguro_mensal"], step=50.0)
            combustivel = st.number_input("Combustível Mensal (R$)", min_value=0.0, value=c["combustivel_mensal"], step=20.0)
        with col2:
            manutencao = st.number_input("Manutenção Mensal (R$)", min_value=0.0, value=c["manutencao_mensal"], step=50.0)
            ultima = st.date_input("Última Manutenção", value=ultima_default)
            prox = st.date_input("Próxima Manutenção Prevista", value=prox_default)

        submit_carro = st.form_submit_button("Salvar Dados do Carro")

    if submit_carro:
        data["carro"] = {
            "seguro_mensal": float(seguro),
            "combustivel_mensal": float(combustivel),
            "manutencao_mensal": float(manutencao),
            "ultima_manutencao": ultima.strftime("%Y-%m-%d") if ultima else None,
            "prox_manutencao": prox.strftime("%Y-%m-%d") if prox else None,
        }
        st.session_state.data = data
        save_data(data)
        st.success("Dados do carro salvos!")
        st.rerun()

    st.markdown("---")
    st.subheader("Resumo Mensal Carro")
    car = data["carro"]
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.metric("Seguro/Mês", fmtBR(car["seguro_mensal"]))
    with col_b:
        st.metric("Combustível/Mês", fmtBR(car["combustivel_mensal"]))
    with col_c:
        st.metric("Manutenção/Mês", fmtBR(car["manutencao_mensal"]))

    total_mensal_car = car["seguro_mensal"] + car["combustivel_mensal"] + car["manutencao_mensal"]
    st.metric("Total Mensal", fmtBR(total_mensal_car))

    # Upcoming maintenance alert
    if car["prox_manutencao"]:
        prox_date = pd.to_datetime(car["prox_manutencao"])
        today = pd.Timestamp.today()
        if prox_date < today:
            st.warning(f"⚠️ Próxima manutenção estava prevista para {car['prox_manutencao']} — está atrasada!")
        else:
            dias = (prox_date - today).days
            st.info(f"📅 Próxima manutenção em {dias} dias ({car['prox_manutencao']})")


# ─── PAGE: Despesas da Casa (Condomínio) ───────────────────────────────────
elif page == "Despesas da Casa (Condomínio)":
    st.title("🏠 Despesas da Casa (Condomínio)")
    st.caption("Condomínio, IPTU, utilities and more")

    with st.form(key="casa_form"):
        col1, col2 = st.columns(2)
        with col1:
            condomínio = st.number_input("Condomínio Mensal (R$)", min_value=0.0, value=0.0, step=100.0)
            iptu = st.number_input("IPTG/IMO Anual (R$)", min_value=0.0, value=0.0, step=200.0)
        with col2:
            agua = st.number_input("Água/Mês (R$)", min_value=0.0, value=0.0, step=50.0)
            luz = st.number_input("Luz/Mês (R$)", min_value=0.0, value=0.0, step=100.0)

        submit_casa = st.form_submit_button("Salvar Dados da Casa")

    if submit_casa:
        # Store as monthly equivalents where applicable
        data.setdefault("casa", {})
        data["casa"]["condomínio_mensal"] = float(condomínio)
        data["casa"]["iptu_mensal"] = float(iptu) / 12.0  # convert annual to monthly
        data["casa"]["agua_mensal"] = float(agua)
        data["casa"]["luz_mensal"] = float(luz)
        st.session_state.data = data
        save_data(data)
        st.success("Dados da casa salvos!")
        st.rerun()

    st.markdown("---")
    st.subheader("Resumo Mensal Casa")
    casa = data.get("casa", {})
    col_a, col_b, col_c, col_d = st.columns(4)
    with col_a:
        st.metric("Condomínio/Mês", fmtBR(casa.get("condomínio_mensal", 0)))
    with col_b:
        st.metric("IPTG/Mês", fmtBR(round(casa.get("iptu_mensal", 0), 2)))
    with col_c:
        st.metric("Água/Mês", fmtBR(casa.get("agua_mensal", 0)))
    with col_d:
        st.metric("Luz/Mês", fmtBR(casa.get("luz_mensal", 0)))

    total_casa = sum([casa.get(k, 0) for k in ["condomínio_mensal", "iptu_mensal", "agua_mensal", "luz_mensal"]])
    st.metric("Total Mensal Casa", fmtBR(total_casa))


# ─── PAGE: Escola/Crínica ──────────────────────────────────────────────────
elif page == "Escola/Crínica":
    st.title("🎓 Escola/Crínica")
    st.caption("Matrícula, mensalidade, módulos e custos educacionais")

    # Initialize school modules
    if "escola_modulos" not in data:
        data["escola_modulos"] = DEFAULT_DATA["escola_modulos"]

    ms = st.session_state.data["escola_modulos"]

    st.subheader("Módulos e Mensalidades")
    with st.form(key="escola_form"):
        col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
        with col1:
            nome = st.text_input("Nome do Curso/Módulo")
        with col2:
            mensalidade = st.number_input("Mensalidade (R$)", min_value=0.0, step=50.0)
        with col3:
            inicio = st.date_input("Início", value=date.today())
        with col4:
            fim = st.date_input("Fim", value=date.today() + timedelta(days=180))
        with col2:  # reuse col2 for checkbox after number input
            pago = st.checkbox("Pago este mês?", value=False)

        submit_escola = st.form_submit_button("Adicionar/Modificar Módulo")

    if submit_escola and nome.strip():
        # Check if already exists
        existing = [m for m in ms if m["nome"].lower() == nome.lower()]
        if existing:
            # Update
            for m in ms:
                if m["nome"].lower() == nome.lower():
                    m["mensalidade"] = float(mensalidade)
                    m["inicio"] = inicio.strftime("%Y-%m-%d")
                    m["fim"] = fim.strftime("%Y-%m-%d")
                    m["pago"] = pago
        else:
            # Add new - include meses_restante calculation
            # User mentioned child starts in January with 1 and 9 months
            # Let's calculate months remaining from inicio to fim
            try:
                meses_total = (fim.year - inicio.year) * 12 + fim.month - inicio.month + 1
            except:
                meses_total = 12
            meses_pago = 0  # Will be tracked separately
            ms.append({
                "nome": nome,
                "mensalidade": float(mensalidade),
                "inicio": inicio.strftime("%Y-%m-%d"),
                "fim": fim.strftime("%Y-%m-%d"),
                "pago": pago,
                "meses_total": meses_total,
            })
        st.session_state.data["escola_modulos"] = ms
        save_data(st.session_state.data)
        st.success("Módulo atualizado!")
        st.rerun()

    # Display existing modules
    if ms:
        for i, m in enumerate(ms):
            with st.expander(f"{m['nome']} - R$ {m['mensalidade']:.2f}/mês ({m.get('meses_total', 0)} meses)"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.write(f"Período: {m['inicio']} a {m['fim']}")
                with col2:
                    st.write(f"Mensalidade: R$ {m['mensalidade']:.2f}")
                with col3:
                    st.checkbox("Pago", value=m["pago"], key=f"pago_{i}")

        # Summary
        total_mensal_escola = sum(m["mensalidade"] for m in ms if m["pago"])
        st.metric("Total Mensal (Pago)", fmtBR(total_mensal_escola))
    else:
        st.info("Nenhum módulo cadastrado. Adicione acima.")


# ─── PAGE: Subscrições e Planos ────────────────────────────────────────────
elif page == "Subscrições e Planos":
    st.title("📡 Subscrições e Planos")
    st.caption("Streaming, apps, serviços recorrentes")

    ss = st.session_state.data.setdefault("subs", {"streaming": [], "apps": []})

    # Streaming
    st.subheader("Serviços de Streaming")
    with st.form(key="streaming_form"):
        nome = st.text_input("Nome do Serviço")
        preco = st.number_input("Preço Mensal (R$)", min_value=0.0, step=10.0)
        col1, col2 = st.columns(2)
        with col1:
            ativo = st.checkbox("Ativo?", value=True)
        with col2:
            data_inicio = st.date_input("Data de Início", value=date.today())
        submit_s = st.form_submit_button("Adicionar Streaming")

    if submit_s and nome.strip():
        ss["streaming"].append({
            "nome": nome,
            "preco": float(preco),
            "ativo": ativo,
            "data_inicio": data_inicio.strftime("%Y-%m-%d"),
        })
        st.session_state.data["subs"]["streaming"] = ss["streaming"]
        save_data(st.session_state.data)
        st.success("Streaming adicionado!")
        st.rerun()

    if ss["streaming"]:
        df_stream = pd.DataFrame(ss["streaming"])
        st.dataframe(
            df_stream[["nome", "preco", "ativo", "data_inicio"]]
            .style.format({"preco": fmtBR})
            .hide(axis="index"),
            use_container_width=True,
        )
        st.metric("Total Streaming/Mês", fmtBR(df_stream["preco"].sum()))
    else:
        st.info("Nenhum streaming cadastrado.")

    st.markdown("---")

    # Apps
    st.subheader("Aplicativos e Planos")
    with st.form(key="apps_form"):
        nome = st.text_input("Nome do App/Serviço")
        preco = st.number_input("Preço Mensal (R$)", min_value=0.0, step=10.0)
        col1, col2 = st.columns(2)
        with col1:
            ativo = st.checkbox("Ativo?", value=True)
        with col2:
            data_inicio = st.date_input("Data de Início", value=date.today())
        submit_a = st.form_submit_button("Adicionar App")

    if submit_a and nome.strip():
        ss["apps"].append({
            "nome": nome,
            "preco": float(preco),
            "ativo": ativo,
            "data_inicio": data_inicio.strftime("%Y-%m-%d"),
        })
        st.session_state.data["subs"]["apps"] = ss["apps"]
        save_data(st.session_state.data)
        st.success("App adicionado!")
        st.rerun()

    if ss["apps"]:
        df_apps = pd.DataFrame(ss["apps"])
        st.dataframe(
            df_apps[["nome", "preco", "ativo", "data_inicio"]]
            .style.format({"preco": fmtBR})
            .hide(axis="index"),
            use_container_width=True,
        )
        st.metric("Total Apps/Mês", fmtBR(df_apps["preco"].sum()))
    else:
        st.info("Nenhum app cadastrado.")


# ─── PAGE: Relatórios e Gráficos ───────────────────────────────────────────
elif page == "Relatórios e Gráficos":
    st.title("📈 Relatórios e Gráficos")
    st.caption("Análises avançadas e visualizações")

    # Abas de relatório
    tab1, tab2, tab3 = st.tabs(["Fluxo de Caixa", "Análise por Categoria", "Comparativo Mensal"])

    with tab1:
        st.subheader("Fluxo de Caixa Mensal")
        lanc_df = pd.DataFrame(data["lancamentos"])
        if not lanc_df.empty:
            lanc_df["data"] = pd.to_datetime(lanc_df["data"])
            lanc_df["mes"] = lanc_df["data"].dt.to_period("M").dt.strftime("%Y-%m")
            # Line chart
            receitas_mes = lanc_df[lanc_df["tipo"] == "receita"].groupby("mes")["valor"].sum()
            despesas_mes = lanc_df[lanc_df["tipo"] == "despesa"].groupby("mes")["valor"].sum()

            # Build complete date range safely
            min_date, max_date = safe_date_range_min_max(lanc_df)
            # Use string-based month generation to avoid freq="M" issues
            all_months = []
            current = min_date.replace(day=1)
            end = max_date.replace(day=1)
            while current <= end:
                all_months.append(current.strftime("%Y-%m"))
                # Move to next month
                year = current.year + (current.month // 12)
                month = (current.month % 12) + 1
                current = date(year, month, 1)

            df_plot = pd.DataFrame({"Mês": all_months})
            df_plot["Receitas"] = df_plot["Mês"].apply(lambda m: receitas_mes.get(m, 0) if not receitas_mes.empty else 0)
            df_plot["Despesas"] = df_plot["Mês"].apply(lambda m: despesas_mes.get(m, 0) if not despesas_mes.empty else 0)
            df_plot["Saldo"] = df_plot["Receitas"] - df_plot["Despesas"]

            fig = px.line(df_plot, x="Mês", y=["Receitas", "Despesas", "Saldo"],
                          markers=True, title="Fluxo de Caixa Mensal")
            st.plotly_chart(fig, use_container_width=True)

            # Table
            st.dataframe(
                df_plot.style.format({"Receitas": fmtBR, "Despesas": fmtBR, "Saldo": fmtBR}),
                use_container_width=True,
            )
        else:
            st.info("Nenhum dado para fluxo de caixa.")

    with tab2:
        st.subheader("Análise Detalhada por Categoria")
        lanc_df_cat = pd.DataFrame(data["lancamentos"])
        if not lanc_df_cat.empty:
            despesa_cat = filter_by_type(lanc_df_cat, "despesa")
            despesa_cat = despesa_cat.groupby("categoria")["valor"].sum().reset_index()
            if not despesa_cat.empty:
                fig = px.pie(
                    despesa_cat,
                    values="valor",
                    names="categoria",
                    title="Distribuição de Despesas",
                    color="categoria",
                    color_discrete_map=CATEGORY_COLORS,
                )
                st.plotly_chart(fig, use_container_width=True)

                # Table with totals
                st.dataframe(
                    despesa_cat.style.format({"valor": fmtBR}).hide(axis="index"),
                    use_container_width=True,
                )
            else:
                st.info("Não há despesas registradas.")
        else:
            st.info("Nenhum lançamento cadastrado.")

    with tab3:
        st.subheader("Comparativo Mensal ( últimos 6 meses )")
        lanc_df = pd.DataFrame(data["lancamentos"])
        if not lanc_df.empty:
            lanc_df["data"] = pd.to_datetime(lanc_df["data"])
            lanc_df["mes"] = lanc_df["data"].dt.to_period("M")
            # Last 6 months
            today = pd.Timestamp.today()
            seis_meses_atras = today - pd.DateOffset(months=6)
            recent = lanc_df[lanc_df["data"] >= seis_meses_atras]

            if not recent.empty:
                monthly = recent.groupby(["mes", "tipo"])["valor"].sum().unstack(fill_value=0)
                # Ensure columns
                for t in ["receita", "despesa"]:
                    if t not in monthly.columns:
                        monthly[t] = 0
                monthly = monthly[["receita", "despesa"]].sort_index()
                monthly.index = monthly.index.strftime("%Y-%m")

                fig = px.bar(
                    monthly,
                    title="Receitas vs Despesas por Mês",
                    labels={"value": "Valor (R$)", "index": "Mês"},
                    color_discrete_map={"receita": "#2ECC71", "despesa": "#FF6B6B"},
                )
                st.plotly_chart(fig, use_container_width=True)
                st.dataframe(monthly.style.format(fmtBR), use_container_width=True)
            else:
                st.info("Dados insuficientes para comparativo.")
        else:
            st.info("Nenhum lançamento.")


# ─── PAGE: Configurações ────────────────────────────────────────────────────
elif page == "Configurações":
    st.title("⚙️ Configurações")
    st.caption("Preferências e reinicialização de dados")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑️ Limpar Todos os Dados"):
            st.session_state.data = DEFAULT_DATA.copy()
            save_data(st.session_state.data)
            st.success("Dados limpos!")
            st.rerun()

    with col2:
        if st.button("📥 Importar Dados"):
            uploaded = st.file_uploader("Arquivo JSON", type=["json"], key="import_uploader")
            if uploaded:
                try:
                    imported = json.load(uploaded)
                    # Merge: keep existing, update with imported
                    for k, v in imported.items():
                        if k in st.session_state.data and isinstance(st.session_state.data[k], dict):
                            st.session_state.data[k].update(v)
                        else:
                            st.session_state.data[k] = v
                    save_data(st.session_state.data)
                    st.success("Dados importados!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Erro ao importar: {e}")

    st.markdown("---")
    st.subheader("Estatísticas Rápidas")
    st.write(f"Total de lançamentos: {len(data['lancamentos'])}")
    st.write(f"Total de módulos escolares: {len(data.get('escola_modulos', []))}")
    st.write(f"Total de streamings: {len(data.get('subs', {}).get('streaming', []))}")
    st.write(f"Total de apps: {len(data.get('subs', {}).get('apps', []))}")


# ─── Footer ────────────────────────────────────────────────────────────────
st.sidebar.markdown("---")
st.sidebar.markdown("<span style='font-size: 0.8em;'>Gerenciamento Familiar • 2026</span>", unsafe_allow_html=True)