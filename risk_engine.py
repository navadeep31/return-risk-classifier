"""Product / category / revenue-loss intelligence. Reads tables built by build_risk_data.py."""
from pathlib import Path
import json
import pandas as pd

DIR = Path(__file__).resolve().parent / "risk_data"
products = pd.read_csv(DIR / "product_risk.csv", dtype={"StockCode": str})
categories = pd.read_csv(DIR / "category_risk.csv")
metrics = json.load(open(DIR / "return_model_metrics.json"))
_by_code = products.set_index("StockCode", drop=False)
_search = products[products.IsMerchandise].copy()
_search["_k"] = (_search.StockCode + " " + _search.ProductName).str.upper()

def clean(d):
    return {k: (None if pd.isna(v) else (v.item() if hasattr(v, "item") else v)) for k, v in d.items()}

def search(q, limit=15):
    q = q.strip().upper()
    if not q: return []
    hits = _search[_search._k.str.contains(q, regex=False)]
    hits = hits.assign(_s=hits.StockCode.str.upper().eq(q) * 2 + hits.ProductName.str.upper().str.startswith(q) * 1)
    hits = hits.sort_values(["_s", "TotalSold"], ascending=False).head(limit)
    cols = ["StockCode", "ProductName", "Category", "AveragePrice", "RiskLevel", "ReturnRate", "TotalSold"]
    return [clean(r) for r in hits[cols].to_dict("records")]

def get_product(code):
    if code not in _by_code.index: return None
    return clean(_by_code.loc[code].to_dict())

def product_list(level=None, category=None, sort="ReturnedValue", limit=100):
    d = products[products.IsMerchandise]
    if level: d = d[d.RiskLevel == level]
    if category: d = d[d.Category == category]
    if sort not in d.columns: sort = "ReturnedValue"
    cols = ["StockCode", "ProductName", "Category", "AveragePrice", "TotalSold", "TotalReturned", "ReturnRate",
            "RiskLevel", "ReturnedValue", "ReturnLikelihood"]
    return [clean(r) for r in d.sort_values(sort, ascending=False).head(limit)[cols].to_dict("records")]

def summary():
    m = products[products.IsMerchandise]
    return {"levels": m.RiskLevel.value_counts().to_dict(), "merchandise_products": int(len(m)),
            "thresholds": {"low": "0-5%", "moderate": ">5-15%", "high": ">15%", "min_units": 20}}

def category_table():
    return [clean(r) for r in categories.to_dict("records")]

def revenue_loss(limit=15):
    m = products[products.IsMerchandise]
    tot_ret, tot_rev = float(m.ReturnedValue.sum()), float(m.TotalRevenue.sum())
    top = m.sort_values("ReturnedValue", ascending=False).head(limit)
    cols = ["StockCode", "ProductName", "Category", "TotalReturned", "ReturnRate", "ReturnedValue", "RiskLevel"]
    return {"total_returned_value": round(tot_ret, 2), "total_revenue": round(tot_rev, 2),
            "share_of_revenue_pct": round(tot_ret / tot_rev * 100, 2) if tot_rev else 0,
            "method": "Estimated credited/returned sales value = recorded returned units × average selling price. Not actual refunds or profit loss; cancellation and physical return events cannot be separated.",
            "top_products": [clean(r) for r in top[cols].to_dict("records")],
            "by_category": category_table()}

def analyse_items(items):
    """items: [{stock_code, quantity}] -> enriched lines, weighted risk, warnings."""
    pts = {"Low": 1, "Moderate": 2, "High": 3}
    lines, unknown = [], []
    for it in items:
        p = get_product(it["stock_code"])
        if not p or not p["IsMerchandise"]: unknown.append(it["stock_code"]); continue
        qty = int(it["quantity"]); value = round(qty * p["AveragePrice"], 2)
        lines.append({**{k: p[k] for k in ["StockCode", "ProductName", "Category", "AveragePrice", "ReturnRate", "RiskLevel",
                      "Explanation", "ReturnLikelihood"]}, "quantity": qty, "line_value": value})
    total = sum(l["line_value"] for l in lines)
    rated = [l for l in lines if l["RiskLevel"] in pts]
    rv = sum(l["line_value"] for l in rated)
    score = sum(pts[l["RiskLevel"]] * l["line_value"] for l in rated) / rv if rv else None
    warnings = [f"{l['ProductName']} ({l['StockCode']}) is HIGH risk: {l['ReturnRate']:.1f}% historical credit/return share."
                for l in lines if l["RiskLevel"] == "High"]
    warnings += [f"{l['ProductName']} ({l['StockCode']}) has insufficient product history; category reference only."
                 for l in lines if l["RiskLevel"] == "Insufficient Data"]
    exposure = round(sum(l["line_value"] * (l["ReturnRate"] or 0) / 100 for l in rated), 2)
    return {"lines": lines, "total_amount": round(total, 2), "total_items": sum(l["quantity"] for l in lines),
            "product_risk_score": None if score is None else round(score, 2),
            "product_risk_level": None if score is None else ("High" if score >= 2.5 else "Moderate" if score >= 1.5 else "Low"),
            "expected_return_exposure": exposure, "rated_value_coverage": round(rv / total * 100, 1) if total else 0, "warnings": warnings, "unknown_codes": unknown}
