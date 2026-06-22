"""FastAPI backend — sales data + Claude AI chat with MCP tool use."""
from pathlib import Path
import json
import os
import subprocess
import sys

import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

DATA = Path(__file__).parent / "data" / "orders.csv"

app = FastAPI(title="Adriatica Sales API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def load() -> pd.DataFrame:
    df = pd.read_csv(DATA, parse_dates=["order_date"])
    df["revenue"] = df["quantity"] * df["unit_price"]
    df["month"] = df["order_date"].dt.to_period("M").astype(str)
    return df


@app.get("/api/kpis")
def kpis():
    df = load()
    top_cat = df.groupby("category")["revenue"].sum().idxmax()
    return {
        "total_revenue": round(float(df["revenue"].sum()), 2),
        "total_orders": int(df["order_id"].nunique()),
        "avg_order_value": round(float(df.groupby("order_id")["revenue"].sum().mean()), 2),
        "top_category": top_cat,
    }


@app.get("/api/monthly-revenue")
def monthly_revenue():
    df = load()
    m = df.groupby("month")["revenue"].sum().sort_index().reset_index()
    return [{"month": r["month"], "revenue": round(float(r["revenue"]), 2)} for _, r in m.iterrows()]


@app.get("/api/category-breakdown")
def category_breakdown():
    df = load()
    c = df.groupby("category")["revenue"].sum().sort_values(ascending=False).reset_index()
    return [{"category": r["category"], "revenue": round(float(r["revenue"]), 2)} for _, r in c.iterrows()]


@app.get("/api/top-products")
def top_products(n: int = 10):
    df = load()
    t = (
        df.groupby(["product_name", "category"])["revenue"]
        .sum().sort_values(ascending=False).head(n).reset_index()
    )
    return [
        {"product": r["product_name"], "category": r["category"], "revenue": round(float(r["revenue"]), 2)}
        for _, r in t.iterrows()
    ]


@app.get("/api/monthly-orders")
def monthly_orders():
    df = load()
    m = df.groupby("month")["order_id"].nunique().sort_index().reset_index()
    m.columns = ["month", "orders"]
    return [{"month": r["month"], "orders": int(r["orders"])} for _, r in m.iterrows()]


@app.get("/api/categories")
def categories():
    df = load()
    return sorted(df["category"].unique().tolist())


# ── AI chat ────────────────────────────────────────────────────────────────────

TOOLS = [
    {
        "name": "query_revenue",
        "description": "Return total and monthly revenue, optionally filtered by month range (YYYY-MM).",
        "input_schema": {
            "type": "object",
            "properties": {
                "start_month": {"type": "string"},
                "end_month": {"type": "string"},
            },
        },
    },
    {
        "name": "top_products",
        "description": "Return the top N products by revenue. Optionally filter by category.",
        "input_schema": {
            "type": "object",
            "properties": {
                "n": {"type": "integer", "default": 10},
                "category": {"type": "string"},
            },
        },
    },
    {
        "name": "category_breakdown",
        "description": "Return revenue split by category. Optionally filter to a single month (YYYY-MM).",
        "input_schema": {
            "type": "object",
            "properties": {"month": {"type": "string"}},
        },
    },
    {
        "name": "monthly_trend",
        "description": "Return monthly order count and revenue trend. Optionally filter by category.",
        "input_schema": {
            "type": "object",
            "properties": {"category": {"type": "string"}},
        },
    },
]


def call_tool(tool_name: str, tool_input: dict) -> str:
    script = f"""
import sys, json
sys.path.insert(0, r'{Path(__file__).parent}')
from sales_mcp_server import query_revenue, top_products, category_breakdown, monthly_trend
fn = dict(query_revenue=query_revenue, top_products=top_products,
          category_breakdown=category_breakdown, monthly_trend=monthly_trend)['{tool_name}']
print(fn(**{json.dumps(tool_input)}))
"""
    r = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, timeout=15,
                       cwd=str(Path(__file__).parent))
    return r.stdout.strip() if r.returncode == 0 else f"Error: {r.stderr.strip()}"


class ChatRequest(BaseModel):
    messages: list
    api_key: str


@app.post("/api/chat")
def chat(req: ChatRequest):
    try:
        import anthropic
    except ImportError:
        raise HTTPException(500, "anthropic package not installed")

    client = anthropic.Anthropic(api_key=req.api_key)
    messages = list(req.messages)

    while True:
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1024,
            system=(
                "You are a sales analytics assistant for Adriatica retail. "
                "Use tools to answer quantitative questions about orders data "
                "(Jul 2024–Jun 2025, categories: Electronics, Sports & Outdoor, "
                "Home & Kitchen, Office, Beauty, Toys). Be concise with numbers."
            ),
            tools=TOOLS,
            messages=messages,
        )

        if response.stop_reason == "end_turn":
            texts = [b.text for b in response.content if hasattr(b, "text")]
            return {"reply": "\n".join(texts)}

        if response.stop_reason == "tool_use":
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    result = call_tool(block.name, block.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result,
                    })
            messages.append({"role": "assistant", "content": response.content})
            messages.append({"role": "user", "content": tool_results})
            continue

        return {"reply": "No response generated."}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
