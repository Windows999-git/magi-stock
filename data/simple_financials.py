from data.yahoo_finance import get_stock_info, get_financials, get_dividends
from typing import Dict, Any, List

def _fmt_yen(val):
    if val is None: return "N/A"
    av = abs(val)
    if av >= 1e12: return f"{val/1e12:.1f} trillion yen"
    if av >= 1e8: return f"{val/1e8:.0f} hundred million yen"
    if av >= 1e4: return f"{val/1e4:.0f} ten thousand yen"
    return f"{val:.0f} yen"

def _emoji_change(pct):
    if pct is None: return ""
    if pct >= 20: return "rocket"
    if pct >= 10: return "chart_up"
    if pct >= 0: return "slight_up"
    if pct >= -10: return "slight_down"
    if pct >= -20: return "chart_down"
    return "crash"

def _simple_comment(rows, name):
    if len(rows) < 2: return ""
    pos = sum(1 for r in rows[1:] if r.get("yoy_change") and r["yoy_change"] > 0)
    neg = sum(1 for r in rows[1:] if r.get("yoy_change") and r["yoy_change"] < 0)
    total = len(rows) - 1
    if pos == total: return f"{name} has been growing every year for {total} years! Very strong!"
    if neg == total: return f"{name} has been declining every year. Needs attention."
    if pos > neg: return f"{name} is generally on an upward trend. Good sign!"
    if neg > pos: return f"{name} shows a declining trend overall."
    return f"{name} is mixed - some years up, some down."

def get_simple_financials(code: str) -> Dict[str, Any]:
    info = get_stock_info(code)
    fins = get_financials(code)
    divs = get_dividends(code)

    revenue_rows = []
    income_rows = []
    net_income_rows = []

    is_stmt = fins.get("income_statement", {})
    years = sorted(is_stmt.keys(), reverse=False)[-5:]

    prev_rev, prev_op, prev_ni = None, None, None
    for yr in years:
        data = is_stmt[yr]
        rev = data.get("Total Revenue", data.get("TotalRevenue"))
        op = data.get("Operating Income", data.get("OperatingIncome"))
        ni = data.get("Net Income", data.get("NetIncome"))

        # Revenue
        yoy = round((rev - prev_rev) / abs(prev_rev) * 100, 1) if rev and prev_rev else None
        revenue_rows.append({"year": int(yr), "value": rev or 0, "formatted": _fmt_yen(rev),
            "yoy_change": yoy, "emoji": _emoji_change(yoy), "comment": ""})
        prev_rev = rev

        # Operating income
        yoy_op = round((op - prev_op) / abs(prev_op) * 100, 1) if op and prev_op else None
        income_rows.append({"year": int(yr), "value": op or 0, "formatted": _fmt_yen(op),
            "yoy_change": yoy_op, "emoji": _emoji_change(yoy_op), "comment": ""})
        prev_op = op

        # Net income
        yoy_ni = round((ni - prev_ni) / abs(prev_ni) * 100, 1) if ni and prev_ni else None
        net_income_rows.append({"year": int(yr), "value": ni or 0, "formatted": _fmt_yen(ni),
            "yoy_change": yoy_ni, "emoji": _emoji_change(yoy_ni), "comment": ""})
        prev_ni = ni

    # Dividends
    div_by_year = {}
    for d in divs:
        yr = d["year"]
        if yr not in div_by_year: div_by_year[yr] = 0
        div_by_year[yr] += d["amount"]

    div_rows = []
    prev_div = None
    for yr in sorted(div_by_year.keys())[-5:]:
        amt = div_by_year[yr]
        yoy = round((amt - prev_div) / abs(prev_div) * 100, 1) if prev_div else None
        div_rows.append({"year": yr, "value": amt, "formatted": f"{amt:.0f} yen",
            "yoy_change": yoy, "emoji": _emoji_change(yoy), "comment": ""})
        prev_div = amt

    return {
        "stock_code": info["code"],
        "stock_name": info["name"],
        "revenue": revenue_rows,
        "operating_income": income_rows,
        "net_income": net_income_rows,
        "dividends": div_rows,
        "revenue_comment": _simple_comment(revenue_rows, "Revenue"),
        "income_comment": _simple_comment(income_rows, "Operating income"),
        "dividend_comment": _simple_comment(div_rows, "Dividend"),
        "source": "Yahoo Finance (yfinance)"
    }
