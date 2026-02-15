# -*- coding: utf-8 -*-
"""CASPAR - Aggressive Risk AI (tolerates more risk for higher returns)"""
import numpy as np
import pandas as pd
from utils.indicators import atr
from typing import Dict, Any

def analyze(price_data, stock_info=None):
    close = price_data.get("close", [])
    high = price_data.get("high", [])
    low = price_data.get("low", [])
    volume = price_data.get("volume", [])

    if len(close) < 20:
        return {"name": "CASPAR", "score": 50, "label": "不明", "vote": "conditional",
                "reasons": ["データ不足"], "stop_loss": 0, "position_size_pct": 5, "source": "N/A"}

    risk = 0
    reasons = []

    returns = pd.Series(close).pct_change().dropna()
    vol = returns.std() * np.sqrt(252) * 100
    # Aggressive: higher volatility tolerance
    if vol > 80: risk += 25; reasons.append(f"ボラティリティ {vol:.0f}%: 超高")
    elif vol > 50: risk += 15; reasons.append(f"ボラティリティ {vol:.0f}%: 高め")
    elif vol > 30: risk += 8; reasons.append(f"ボラティリティ {vol:.0f}%: 普通")
    else: risk += 3; reasons.append(f"ボラティリティ {vol:.0f}%: 低い")

    c = pd.Series(close)
    peak = c.expanding(min_periods=1).max()
    dd = (c - peak) / peak * 100
    max_dd = dd.min()
    if max_dd < -40: risk += 20; reasons.append(f"最大DD {max_dd:.0f}%: 深い")
    elif max_dd < -25: risk += 12; reasons.append(f"最大DD {max_dd:.0f}%: 注意")
    elif max_dd < -15: risk += 6; reasons.append(f"最大DD {max_dd:.0f}%: 軽微")
    else: risk += 2; reasons.append(f"最大DD {max_dd:.0f}%: 良好")

    avg_vol = np.mean(volume[-20:]) if len(volume) >= 20 else np.mean(volume)
    if avg_vol < 30000: risk += 20; reasons.append(f"出来高 {avg_vol:.0f}: 低流動性")
    elif avg_vol < 100000: risk += 8; reasons.append(f"出来高 {avg_vol:.0f}: やや低い")
    else: risk += 0; reasons.append(f"出来高 {avg_vol:.0f}: 十分")

    atr_vals = atr(high, low, close)
    la = next((v for v in reversed(atr_vals) if v is not None), close[-1] * 0.02)
    stop_loss = round(close[-1] - la * 1.5, 1)  # tighter stop for aggressive

    # Aggressive position sizing
    win_rate = 0.55
    avg_win = abs(returns[returns > 0].mean()) if len(returns[returns > 0]) > 0 else 0.01
    avg_loss = abs(returns[returns < 0].mean()) if len(returns[returns < 0]) > 0 else 0.01
    if avg_loss > 0:
        kelly = win_rate - (1 - win_rate) / (avg_win / avg_loss)
        kelly = max(0, min(kelly * 100 * 1.5, 35))  # more aggressive sizing
    else:
        kelly = 8
    position_size = round(kelly, 1)

    risk = max(0, min(100, risk))
    if risk >= 65: label, vote = "高リスク", "reject"
    elif risk >= 45: label, vote = "中リスク", "conditional"
    elif risk >= 25: label, vote = "許容範囲", "approve"
    else: label, vote = "低リスク", "approve"

    return {"name": "CASPAR", "score": risk, "label": label, "vote": vote,
            "reasons": reasons, "stop_loss": stop_loss, "position_size_pct": position_size,
            "source": "リスク分析（ボラティリティ/DD/ATR/Kelly）"}
