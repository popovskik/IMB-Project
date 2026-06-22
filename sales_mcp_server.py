"""MCP server exposing sales analytics tools over the orders.csv dataset."""
from pathlib import Path
import json
import pandas as pd
from mcp.server.fastmcp import FastMCP

DATA = Path(__file__).parent / "data" / "orders.csv"

mcp = FastMCP("sales-analytics")

def _load() -> pd.DataFrame:
    df = pd.read_csv(DATA, parse_dates=["order_date"])
    df["revenue"] = df["quantity"] * df["unit_price"]
    df["month"] = df["order_date"].dt.to_period("M").astype(str)
    return df


@mcp.tool()
def query_revenue(start_month: str = "", end_month: str = "") -> str:
    """Return total and monthly revenue, optionally filtered by month range (YYYY-MM)."""
    df = _load()
    if start_month:
        df = df[df["month"] >= start_month]
    if end_month:
        df = df[df["month"] <= end_month]
    monthly = df.groupby("month")["revenue"].sum().sort_index()
    result = {
        "total_revenue": round(float(monthly.sum()), 2),
        "monthly": {m: round(float(v), 2) for m, v in monthly.items()},
    }
    return json.dumps(result)


@mcp.tool()
def top_products(n: int = 10, category: str = "") -> str:
    """Return the top N products by revenue. Optionally filter by category."""
    df = _load()
    if category:
        df = df[df["category"].str.lower() == category.lower()]
    top = (
        df.groupby(["product_name", "category"])["revenue"]
        .sum()
        .sort_values(ascending=False)
        .head(n)
        .reset_index()
    )
    result = [
        {"product": row["product_name"], "category": row["category"], "revenue": round(row["revenue"], 2)}
        for _, row in top.iterrows()
    ]
    return json.dumps(result)


@mcp.tool()
def category_breakdown(month: str = "") -> str:
    """Return revenue split by category. Optionally filter to a single month (YYYY-MM)."""
    df = _load()
    if month:
        df = df[df["month"] == month]
    breakdown = df.groupby("category")["revenue"].sum().sort_values(ascending=False)
    result = {cat: round(float(val), 2) for cat, val in breakdown.items()}
    return json.dumps(result)


@mcp.tool()
def monthly_trend(category: str = "") -> str:
    """Return monthly order count and revenue trend. Optionally filter by category."""
    df = _load()
    if category:
        df = df[df["category"].str.lower() == category.lower()]
    trend = df.groupby("month").agg(orders=("order_id", "count"), revenue=("revenue", "sum")).sort_index()
    result = [
        {"month": m, "orders": int(row["orders"]), "revenue": round(float(row["revenue"]), 2)}
        for m, row in trend.iterrows()
    ]
    return json.dumps(result)


if __name__ == "__main__":
    mcp.run(transport="stdio")
