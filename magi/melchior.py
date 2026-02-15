# -*- coding: utf-8 -*-
"""MELCHIOR - Aggressive Fundamental AI (growth-weighted)"""

def analyze(stock_info, financials=None):
    score = 0
    reasons = []
    src = []

    pe = stock_info.get("pe_ratio")
    if pe is not None:
        if pe < 0: score -= 5; reasons.append(f"PER {pe:.1f}: 赤字")
        elif pe < 8: score += 30; reasons.append(f"PER {pe:.1f}: 超割安")
        elif pe < 12: score += 25; reasons.append(f"PER {pe:.1f}: 割安")
        elif pe < 18: score += 15; reasons.append(f"PER {pe:.1f}: 適正")
        elif pe < 30: score += 5; reasons.append(f"PER {pe:.1f}: やや高め")
        elif pe < 50: score -= 5; reasons.append(f"PER {pe:.1f}: 高い")
        else: score -= 10; reasons.append(f"PER {pe:.1f}: 過大評価")
        src.append("PER: Yahoo Finance")

    pb = stock_info.get("pb_ratio")
    if pb is not None:
        if pb < 0.5: score += 25; reasons.append(f"PBR {pb:.2f}: 超割安")
        elif pb < 0.8: score += 20; reasons.append(f"PBR {pb:.2f}: 割安")
        elif pb < 1.0: score += 15; reasons.append(f"PBR {pb:.2f}: 簿価割れ")
        elif pb < 2.0: score += 5; reasons.append(f"PBR {pb:.2f}: 適正")
        elif pb < 4.0: score -= 5; reasons.append(f"PBR {pb:.2f}: やや割高")
        else: score -= 10; reasons.append(f"PBR {pb:.2f}: 高い")
        src.append("PBR: Yahoo Finance")

    roe = stock_info.get("roe")
    if roe is not None:
        rp = roe * 100 if abs(roe) < 1 else roe
        if rp > 20: score += 30; reasons.append(f"ROE {rp:.1f}%: 超優秀")
        elif rp > 15: score += 25; reasons.append(f"ROE {rp:.1f}%: 優秀")
        elif rp > 10: score += 15; reasons.append(f"ROE {rp:.1f}%: 良好")
        elif rp > 5: score += 5; reasons.append(f"ROE {rp:.1f}%: 標準")
        else: score -= 10; reasons.append(f"ROE {rp:.1f}%: 低い")
        src.append("ROE: Yahoo Finance")

    pm = stock_info.get("profit_margin")
    if pm is not None:
        pp = pm * 100 if abs(pm) < 1 else pm
        if pp > 20: score += 20; reasons.append(f"利益率 {pp:.1f}%: 高収益")
        elif pp > 10: score += 10; reasons.append(f"利益率 {pp:.1f}%: 良好")
        elif pp > 5: score += 5; reasons.append(f"利益率 {pp:.1f}%: 標準")
        elif pp > 0: score -= 5; reasons.append(f"利益率 {pp:.1f}%: 低い")
        else: score -= 15; reasons.append(f"利益率 {pp:.1f}%: 赤字")
        src.append("利益率: Yahoo Finance")

    dy = stock_info.get("dividend_yield", 0) or 0
    if dy > 0:
        dp = dy * 100 if dy < 1 else dy
        if dp > 4: score += 15; reasons.append(f"配当 {dp:.1f}%: 高配当")
        elif dp > 2.5: score += 10; reasons.append(f"配当 {dp:.1f}%: 中配当")
        elif dp > 1: score += 5; reasons.append(f"配当 {dp:.1f}%")
        src.append("配当: Yahoo Finance")

    score = max(-100, min(100, score))
    if score >= 40: label, vote = "強い買い", "approve"
    elif score >= 15: label, vote = "買い", "approve"
    elif score >= -5: label, vote = "中立", "conditional"
    elif score >= -25: label, vote = "売り", "reject"
    else: label, vote = "強い売り", "reject"

    return {"name": "MELCHIOR", "score": score, "label": label, "vote": vote,
            "reasons": reasons, "source": " | ".join(src)}
