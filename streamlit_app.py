"""Streamlit sales dashboard + Claude chat with MCP tool use."""
import json
import subprocess
import sys
import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# ── page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Adriatica Sales Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA = Path(__file__).parent / "data" / "orders.csv"
MCP_SERVER = Path(__file__).parent / "sales_mcp_server.py"

# ── load data ─────────────────────────────────────────────────────────────────
@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA, parse_dates=["order_date"])
    df["revenue"] = df["quantity"] * df["unit_price"]
    df["month"] = df["order_date"].dt.to_period("M").astype(str)
    return df

df = load_data()

# ── sidebar filters ───────────────────────────────────────────────────────────
st.sidebar.title("📊 Adriatica Sales")
st.sidebar.markdown("---")

all_categories = sorted(df["category"].unique())
selected_cats = st.sidebar.multiselect("Category", all_categories, default=all_categories)

months = sorted(df["month"].unique())
month_range = st.sidebar.select_slider(
    "Month range",
    options=months,
    value=(months[0], months[-1]),
)

filtered = df[
    df["category"].isin(selected_cats) &
    (df["month"] >= month_range[0]) &
    (df["month"] <= month_range[1])
]

# ── KPI row ───────────────────────────────────────────────────────────────────
st.title("Adriatica Sales Dashboard")

total_rev = filtered["revenue"].sum()
total_orders = filtered["order_id"].nunique()
avg_order = filtered.groupby("order_id")["revenue"].sum().mean() if total_orders else 0
top_cat = filtered.groupby("category")["revenue"].sum().idxmax() if len(filtered) else "—"

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Revenue", f"${total_rev:,.0f}")
k2.metric("Orders", f"{total_orders:,}")
k3.metric("Avg Order Value", f"${avg_order:,.2f}")
k4.metric("Top Category", top_cat)

st.markdown("---")

# ── charts row 1 ─────────────────────────────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    monthly = filtered.groupby("month")["revenue"].sum().reset_index()
    fig = px.bar(monthly, x="month", y="revenue", title="Monthly Revenue",
                 color_discrete_sequence=["#4F8EF7"])
    fig.update_layout(xaxis_title="", yaxis_title="Revenue ($)", height=320)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    cat_rev = filtered.groupby("category")["revenue"].sum().reset_index()
    fig = px.pie(cat_rev, values="revenue", names="category",
                 title="Revenue by Category", hole=0.4)
    fig.update_layout(height=320)
    st.plotly_chart(fig, use_container_width=True)

# ── charts row 2 ─────────────────────────────────────────────────────────────
col3, col4 = st.columns(2)

with col3:
    top_products = (
        filtered.groupby("product_name")["revenue"].sum()
        .sort_values(ascending=False).head(10).reset_index()
    )
    fig = px.bar(top_products, x="revenue", y="product_name", orientation="h",
                 title="Top 10 Products", color_discrete_sequence=["#22C55E"])
    fig.update_layout(yaxis_title="", xaxis_title="Revenue ($)", height=340,
                      yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig, use_container_width=True)

with col4:
    monthly_orders = filtered.groupby("month")["order_id"].nunique().reset_index()
    monthly_orders.columns = ["month", "orders"]
    fig = px.line(monthly_orders, x="month", y="orders", title="Monthly Order Count",
                  markers=True, color_discrete_sequence=["#F59E0B"])
    fig.update_layout(xaxis_title="", yaxis_title="Orders", height=340)
    st.plotly_chart(fig, use_container_width=True)

# ── AI chat ───────────────────────────────────────────────────────────────────
st.markdown("---")
st.subheader("🤖 Ask Claude about the data")
st.caption("Powered by Claude + sales MCP server tools")

# tool definitions for Claude
TOOLS = [
    {
        "name": "query_revenue",
        "description": "Return total and monthly revenue, optionally filtered by month range (YYYY-MM).",
        "input_schema": {
            "type": "object",
            "properties": {
                "start_month": {"type": "string", "description": "Start month YYYY-MM"},
                "end_month": {"type": "string", "description": "End month YYYY-MM"},
            },
        },
    },
    {
        "name": "top_products",
        "description": "Return the top N products by revenue. Optionally filter by category.",
        "input_schema": {
            "type": "object",
            "properties": {
                "n": {"type": "integer", "description": "Number of top products", "default": 10},
                "category": {"type": "string", "description": "Filter by category name"},
            },
        },
    },
    {
        "name": "category_breakdown",
        "description": "Return revenue split by category. Optionally filter to a single month (YYYY-MM).",
        "input_schema": {
            "type": "object",
            "properties": {
                "month": {"type": "string", "description": "Month YYYY-MM to filter to"},
            },
        },
    },
    {
        "name": "monthly_trend",
        "description": "Return monthly order count and revenue trend. Optionally filter by category.",
        "input_schema": {
            "type": "object",
            "properties": {
                "category": {"type": "string", "description": "Filter by category name"},
            },
        },
    },
]


def call_mcp_tool(tool_name: str, tool_input: dict) -> str:
    """Call a tool on the local MCP server via subprocess."""
    # build a minimal JSON-RPC call payload
    payload = {"tool": tool_name, "input": tool_input}
    script = f"""
import sys, json
sys.path.insert(0, r'{Path(__file__).parent}')
from sales_mcp_server import _load
import pandas as pd

tool = '{tool_name}'
inp = {json.dumps(tool_input)}

from sales_mcp_server import query_revenue, top_products, category_breakdown, monthly_trend
fn = dict(query_revenue=query_revenue, top_products=top_products,
          category_breakdown=category_breakdown, monthly_trend=monthly_trend)[tool]
print(fn(**inp))
"""
    result = subprocess.run(
        [sys.executable, "-c", script],
        capture_output=True, text=True, timeout=15,
        cwd=str(Path(__file__).parent),
    )
    if result.returncode != 0:
        return f"Error: {result.stderr.strip()}"
    return result.stdout.strip()


def run_claude_turn(messages: list, api_key: str) -> str:
    """Run one agentic turn: Claude → tool calls → tool results → final answer."""
    try:
        import anthropic
    except ImportError:
        return "anthropic package not installed. Run: pip install anthropic"

    client = anthropic.Anthropic(api_key=api_key)
    turn_messages = list(messages)

    while True:
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1024,
            system=(
                "You are a sales analytics assistant. Use the available tools to answer "
                "questions about the Adriatica retail sales dataset (orders from July 2024 "
                "onwards across categories: Electronics, Sports & Outdoor, Home & Kitchen, "
                "Office, Beauty, Toys). Always use a tool before answering quantitative "
                "questions. Be concise and include relevant numbers."
            ),
            tools=TOOLS,
            messages=turn_messages,
        )

        if response.stop_reason == "end_turn":
            text_blocks = [b.text for b in response.content if hasattr(b, "text")]
            return "\n".join(text_blocks)

        if response.stop_reason == "tool_use":
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    result = call_mcp_tool(block.name, block.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result,
                    })
            turn_messages.append({"role": "assistant", "content": response.content})
            turn_messages.append({"role": "user", "content": tool_results})
            continue

        break

    return "No response generated."


# API key input
api_key = st.text_input(
    "Anthropic API key",
    type="password",
    placeholder="sk-ant-...",
    help="Your key is never stored — it lives only in this browser session.",
)

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# display history
for msg in st.session_state.chat_history:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# chat input
if prompt := st.chat_input("Ask about sales, revenue, products…"):
    if not api_key:
        st.warning("Enter your Anthropic API key above to chat.")
    else:
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        api_messages = [{"role": m["role"], "content": m["content"]}
                        for m in st.session_state.chat_history]

        with st.chat_message("assistant"):
            with st.spinner("Thinking…"):
                reply = run_claude_turn(api_messages, api_key)
            st.markdown(reply)

        st.session_state.chat_history.append({"role": "assistant", "content": reply})
