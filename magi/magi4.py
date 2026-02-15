from typing import Dict, Any, List

def _grade(value, thresholds):
    for threshold, g in thresholds:
        if value >= threshold:
            return g
    return "E"

def analyze(stock_info: Dict[str, Any], price_data: Dict[str, Any] = None, financials: Dict[str, Any] = None) -> Dict[str, Any]:
    metrics = []
    reasons = []

    # 1. Undervaluation (PER + PBR combined)
    pe = stock_info.get("pe_ratio")
    pb = stock_info.get("pb_ratio")
    val_score = 50
    if pe is not None:
        if pe < 10: val_score += 30
        elif pe < 15: val_score += 15
        elif pe < 25: val_score += 0
        else: val_score -= 20
    if pb is not None:
        if pb < 0.5: val_score += 20
        elif pb < 1.0: val_score += 10
        elif pb < 1.5: val_score += 0
        else: val_score -= 10
    val_grade = _grade(val_score, [(80, "A"), (60, "B"), (40, "C"), (20, "D")])
    metrics.append({"name": "Undervaluation", "grade": val_grade, "value": val_score,
        "description": f"PER={pe}, PBR={pb}", "source": "Yahoo Finance"})

    # 2. Growth
    growth_score = 50
    rev = stock_info.get("revenue", 0) or 0
    earn = stock_info.get("earnings", 0) or 0
    roe = stock_info.get("roe")
    if roe:
        roe_pct = roe * 100 if abs(roe) < 1 else roe
        if roe_pct > 15: growth_score += 25
        elif roe_pct > 10: growth_score += 10
    if rev > 0 and earn > 0: growth_score += 10
    growth_grade = _grade(growth_score, [(80, "A"), (60, "B"), (40, "C"), (20, "D")])
    metrics.append({"name": "Growth", "grade": growth_grade, "value": growth_score,
        "description": f"ROE={roe}", "source": "Yahoo Finance"})

    # 3. Stability
    stab_score = 50
    pm = stock_info.get("profit_margin")
    if pm:
        pm_pct = pm * 100 if abs(pm) < 1 else pm
        if pm_pct > 10: stab_score += 20
        elif pm_pct > 5: stab_score += 10
        elif pm_pct < 0: stab_score -= 20
    if stock_info.get("dividend_yield", 0) and stock_info["dividend_yield"] > 0.02:
        stab_score += 10
    stab_grade = _grade(stab_score, [(80, "A"), (60, "B"), (40, "C"), (20, "D")])
    metrics.append({"name": "Stability", "grade": stab_grade, "value": stab_score,
        "description": f"Profit margin={pm}", "source": "Yahoo Finance"})

    # 4. Cash Rich (CRITICAL)
    nc = stock_info.get("net_cash", 0)
    ncr = stock_info.get("net_cash_ratio", 0)
    td = stock_info.get("total_debt", 0) or 0
    cash_score = 50
    if ncr > 50: cash_score = 95
    elif ncr > 30: cash_score = 80
    elif ncr > 10: cash_score = 65
    elif ncr > 0: cash_score = 55
    elif ncr > -10: cash_score = 40
    else: cash_score = 20
    if td == 0: cash_score = min(cash_score + 10, 100)
    cash_grade = _grade(cash_score, [(80, "A"), (60, "B"), (40, "C"), (20, "D")])
    metrics.append({"name": "Cash Rich", "grade": cash_grade, "value": cash_score,
        "description": f"Net cash ratio={ncr}%, Debt={td}", "source": "Yahoo Finance"})
    if cash_grade in ["A", "B"]: reasons.append(f"Cash rich company (net cash ratio {ncr}%)")

    # 5. Margin trading ratio (placeholder - needs scraping)
    metrics.append({"name": "Margin Ratio", "grade": "C", "value": 50,
        "description": "Data pending", "source": "To be scraped"})

    # 6. Overhead resistance
    if price_data and len(price_data.get("close", [])) > 50:
        close = price_data["close"]
        high_52 = stock_info.get("high_52w", max(close))
        current = close[-1]
        if high_52 > 0:
            dist_to_high = (high_52 - current) / current * 100
            if dist_to_high < 3: oh_score = 85; reasons.append("Near 52w high - light overhead")
            elif dist_to_high < 10: oh_score = 70
            elif dist_to_high < 20: oh_score = 50
            else: oh_score = 30; reasons.append(f"{dist_to_high:.0f}% below high - heavy overhead")
            oh_grade = _grade(oh_score, [(80, "A"), (60, "B"), (40, "C"), (20, "D")])
        else: oh_grade, oh_score = "C", 50
    else: oh_grade, oh_score = "C", 50
    metrics.append({"name": "Overhead", "grade": oh_grade, "value": oh_score,
        "description": "Distance to 52w high", "source": "Yahoo Finance"})

    # 7. CWH (from patterns)
    cwh_score = 50
    if price_data and len(price_data.get("close", [])) > 40:
        from utils.patterns import detect_cup_with_handle
        cwh = detect_cup_with_handle(price_data["close"], price_data["volume"])
        if cwh.get("detected"): cwh_score = cwh["score"]; reasons.append("CWH pattern detected!")
    cwh_grade = _grade(cwh_score, [(80, "A"), (60, "B"), (40, "C"), (20, "D")])
    metrics.append({"name": "CWH Pattern", "grade": cwh_grade, "value": cwh_score,
        "description": "Cup with Handle", "source": "Pattern analysis"})

    # Overall grade
    avg_score = sum(m["value"] for m in metrics) / len(metrics)
    overall = _grade(avg_score, [(80, "A"), (60, "B"), (40, "C"), (20, "D")])
    if avg_score >= 60: vote = "approve"
    elif avg_score >= 40: vote = "conditional"
    else: vote = "reject"

    return {"name": "MAGI-4", "overall_grade": overall, "metrics": metrics,
            "vote": vote, "reasons": reasons, "avg_score": avg_score}
