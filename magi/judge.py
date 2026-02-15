import math
from datetime import datetime
from typing import Dict, Any
from magi import melchior, balthasar, caspar, magi4, seele
from data.yahoo_finance import get_stock_info, get_price_history, get_financials

def run_judgment(code: str) -> Dict[str, Any]:
    info = get_stock_info(code)
    price = get_price_history(code, period="1y", interval="1d")
    fins = get_financials(code)

    m = melchior.analyze(info, fins)
    b = balthasar.analyze(price, info)
    c = caspar.analyze(price, info)
    d = magi4.analyze(info, price, fins)
    s = seele.analyze(price, info)

    # Weighted score
    w_m, w_b, w_r, w_d = 0.25, 0.30, 0.20, 0.25
    fund_score = m["score"]
    mom_score = b["score"]
    risk_adj = 100 - c["score"]  # invert: low risk = high score
    met_score = d.get("avg_score", 50)

    final = fund_score * w_m + mom_score * w_b + risk_adj * w_r + (met_score - 50) * w_d
    final = max(-100, min(100, final))

    # Seele adjustment
    if s["hype_score"] >= 75: final *= 0.8
    elif s["hype_score"] >= 50: final *= 0.9

    # Priority
    if final >= 60: rank, stars = "S", 5
    elif final >= 40: rank, stars = "A", 4
    elif final >= 20: rank, stars = "B", 3
    elif final >= 0: rank, stars = "C", 2
    else: rank, stars = "D", 1

    # Entry point calculation
    entry_price = b.get("entry_price", info["current_price"] * 0.95)
    target_price = b.get("target_price", info["current_price"] * 1.15)
    stop_loss = c.get("stop_loss", info["current_price"] * 0.90)

    if stop_loss and entry_price and target_price:
        risk = abs(entry_price - stop_loss) if entry_price > stop_loss else 1
        reward = abs(target_price - entry_price) if target_price > entry_price else 1
        rr_ratio = round(reward / risk, 2) if risk > 0 else 0
    else:
        rr_ratio = 0

    # Win rate estimation (simplified)
    votes = [m["vote"], b["vote"], d["vote"]]
    approves = sum(1 for v in votes if v == "approve")
    wr = 0.45 + approves * 0.06
    if s["hype_score"] >= 70: wr -= 0.05
    if c["score"] <= 30: wr += 0.03
    wr = round(max(0.30, min(0.75, wr)) * 100, 1)

    ev = round(wr/100 * rr_ratio - (1 - wr/100), 2) if rr_ratio > 0 else 0

    # Cautions
    cautions = []
    if s["hype_score"] >= 50: cautions.append(f"SEELE overheating warning ({s['hype_score']}/100)")
    if c["score"] >= 60: cautions.append(f"CASPAR high risk ({c['score']}/100)")

    result = {
        "stock_code": info["code"],
        "stock_name": info["name"],
        "melchior": m,
        "balthasar": b,
        "caspar": c,
        "magi4": d,
        "seele": s,
        "final_score": round(final, 1),
        "priority_rank": rank,
        "priority_stars": stars,
        "entry_point": {
            "entry_price": round(entry_price, 1),
            "target_price": round(target_price, 1),
            "stop_loss": round(stop_loss, 1),
            "risk_reward_ratio": rr_ratio,
            "win_rate": wr,
            "expected_value": ev,
            "source": "BALTHASAR entry + CASPAR stop-loss + historical pattern"
        },
        "summary": f"{rank} rank | Score {final:.0f} | Win rate {wr}% | R:R 1:{rr_ratio}",
        "caution": " | ".join(cautions) if cautions else "No significant warnings",
        "timestamp": datetime.now().isoformat()
    }
    return result
