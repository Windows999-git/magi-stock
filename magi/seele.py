import numpy as np
from utils.indicators import rsi, volume_change_rate, price_ma_deviation
from typing import Dict, Any

def analyze(price_data: Dict[str, Any], stock_info: Dict[str, Any] = None, sentiment: Dict[str, Any] = None) -> Dict[str, Any]:
    close = price_data.get("close", [])
    volume = price_data.get("volume", [])
    reasons = []
    hype = 0

    # Volume overheating
    vol_rates = volume_change_rate(volume)
    latest_vr = next((v for v in reversed(vol_rates) if v is not None), 1.0)
    if latest_vr > 3.0: hype += 25; reasons.append(f"Volume {latest_vr:.1f}x average: extreme")
    elif latest_vr > 2.0: hype += 15; reasons.append(f"Volume {latest_vr:.1f}x average: high")
    elif latest_vr > 1.5: hype += 5; reasons.append(f"Volume {latest_vr:.1f}x average: elevated")

    # RSI overheating
    rsi_vals = rsi(close, 14)
    latest_rsi = next((v for v in reversed(rsi_vals) if v is not None), 50)
    if latest_rsi > 80: hype += 25; reasons.append(f"RSI {latest_rsi:.1f}: extremely overbought")
    elif latest_rsi > 70: hype += 15; reasons.append(f"RSI {latest_rsi:.1f}: overbought")
    elif latest_rsi > 60: hype += 5; reasons.append(f"RSI {latest_rsi:.1f}: slightly elevated")
    elif latest_rsi < 30: hype -= 10; reasons.append(f"RSI {latest_rsi:.1f}: oversold")

    # Price deviation from MA25
    devs = price_ma_deviation(close, 25)
    latest_dev = next((v for v in reversed(devs) if v is not None), 0)
    if latest_dev > 15: hype += 20; reasons.append(f"MA25 deviation +{latest_dev:.1f}%: very stretched")
    elif latest_dev > 8: hype += 10; reasons.append(f"MA25 deviation +{latest_dev:.1f}%: stretched")
    elif latest_dev > 5: hype += 5; reasons.append(f"MA25 deviation +{latest_dev:.1f}%")
    elif latest_dev < -15: hype -= 10; reasons.append(f"MA25 deviation {latest_dev:.1f}%: oversold")

    # Consecutive up days
    if len(close) >= 10:
        up_streak = 0
        for i in range(len(close)-1, 0, -1):
            if close[i] > close[i-1]: up_streak += 1
            else: break
        if up_streak >= 7: hype += 15; reasons.append(f"{up_streak} consecutive up days")
        elif up_streak >= 5: hype += 10; reasons.append(f"{up_streak} consecutive up days")

    # Sentiment data (if available)
    x_attn = 1.0
    bbs_attn = 1.0
    if sentiment:
        x_attn = sentiment.get("x_attention", 1.0)
        bbs_attn = sentiment.get("bbs_attention", 1.0)
        if x_attn > 3: hype += 15; reasons.append(f"X attention {x_attn:.1f}x normal")
        elif x_attn > 2: hype += 10; reasons.append(f"X attention {x_attn:.1f}x normal")
        if bbs_attn > 3: hype += 10; reasons.append(f"BBS attention {bbs_attn:.1f}x normal")

    hype = max(0, min(100, hype))
    if hype >= 75: label = "Overheated"; rec = "Wait for cooldown before entry"
    elif hype >= 50: label = "Hot"; rec = "Caution: elevated interest"
    elif hype >= 25: label = "Warm"; rec = "Normal market attention"
    else: label = "Cool"; rec = "Low attention, good for quiet entry"

    return {"name": "SEELE", "hype_score": hype, "label": label,
            "x_attention": x_attn, "bbs_attention": bbs_attn,
            "volume_ratio": latest_vr, "rsi_value": latest_rsi,
            "reasons": reasons, "recommendation": rec}
