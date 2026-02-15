# -*- coding: utf-8 -*-
"""BALTHASAR - Aggressive Momentum AI (trend & breakout weighted)"""
from utils.indicators import rsi, macd, sma, atr, volume_change_rate, support_resistance
from utils.patterns import detect_cup_with_handle, detect_golden_dead_cross

def analyze(price_data, stock_info=None):
    close = price_data.get("close", [])
    high = price_data.get("high", [])
    low = price_data.get("low", [])
    volume = price_data.get("volume", [])

    if len(close) < 30:
        return {"name": "BALTHASAR", "score": 0, "label": "データ不足",
                "vote": "conditional", "reasons": ["データ不足"], "source": "N/A"}

    score = 0
    reasons = []

    # RSI - aggressive: favor momentum, not just oversold
    rsi_vals = rsi(close, 14)
    lr = next((v for v in reversed(rsi_vals) if v is not None), 50)
    if lr < 30: score += 20; reasons.append(f"RSI {lr:.1f}: 売られ過ぎ＝買い場")
    elif lr < 45: score += 10; reasons.append(f"RSI {lr:.1f}: 反発余地あり")
    elif 50 <= lr <= 65: score += 15; reasons.append(f"RSI {lr:.1f}: 上昇トレンド")
    elif lr < 75: score += 5; reasons.append(f"RSI {lr:.1f}: やや過熱")
    else: score -= 10; reasons.append(f"RSI {lr:.1f}: 過熱")

    # MACD - aggressive: stronger signal bonus
    md = macd(close)
    if md["histogram"][-1] is not None:
        h = md["histogram"][-1]
        ph = md["histogram"][-2] if len(md["histogram"]) > 1 else 0
        if h > 0 and (ph or 0) <= 0: score += 25; reasons.append("MACD: ゴールデンクロス")
        elif h > 0 and h > (ph or 0): score += 15; reasons.append("MACD: 上昇加速")
        elif h > 0: score += 8; reasons.append("MACD: 買いシグナル")
        elif h < 0 and (ph or 0) >= 0: score -= 20; reasons.append("MACD: デッドクロス")
        else: score -= 8; reasons.append("MACD: 売りシグナル")

    # MA trend - aggressive: full trend alignment heavily weighted
    ma5 = sma(close, 5)
    ma25 = sma(close, 25)
    ma75 = sma(close, 75)
    if ma5[-1] and ma25[-1] and ma75[-1]:
        if close[-1] > ma5[-1] > ma25[-1] > ma75[-1]:
            score += 25; reasons.append("パーフェクトオーダー（強い上昇トレンド）")
        elif close[-1] > ma25[-1] > ma75[-1]:
            score += 15; reasons.append("上昇トレンド（MA25>MA75）")
        elif close[-1] > ma25[-1]:
            score += 5; reasons.append("短期上昇（MA25上）")
        elif close[-1] < ma5[-1] < ma25[-1] < ma75[-1]:
            score -= 20; reasons.append("完全下降トレンド")
        elif close[-1] < ma25[-1]:
            score -= 10; reasons.append("MA25割れ")

    # Golden/Dead Cross
    gc = detect_golden_dead_cross(close)
    if gc["signal"] == "golden_cross": score += 20; reasons.append("ゴールデンクロス発生！")
    elif gc["signal"] == "dead_cross": score -= 20; reasons.append("デッドクロス発生")

    # Volume surge (aggressive)
    vr = volume_change_rate(volume)
    lvr = next((v for v in reversed(vr) if v is not None), 1.0)
    if lvr > 3.0 and close[-1] > close[-2]: score += 20; reasons.append(f"出来高急増 {lvr:.1f}x＋株価上昇")
    elif lvr > 2.0 and close[-1] > close[-2]: score += 12; reasons.append(f"出来高増 {lvr:.1f}x＋株価上昇")
    elif lvr > 2.0 and close[-1] < close[-2]: score -= 8; reasons.append(f"出来高増 {lvr:.1f}x＋株価下落")

    # CWH
    cwh = detect_cup_with_handle(close, volume)
    if cwh.get("detected"): score += 25; reasons.append(f"CWHパターン検出（スコア: {cwh['score']}）")

    # New high proximity
    if stock_info:
        h52 = stock_info.get("high_52w", 0)
        if h52 and h52 > 0:
            dist = (h52 - close[-1]) / h52 * 100
            if dist < 3: score += 15; reasons.append("52週高値圏（ブレイクアウト近い）")
            elif dist < 8: score += 8; reasons.append(f"52週高値まで{dist:.1f}%")

    # Support/Resistance
    sr = support_resistance(high, low, close) if len(high) > 40 else {"resistance": [], "support": []}

    # Entry/Exit
    atr_vals = atr(high, low, close)
    la = next((v for v in reversed(atr_vals) if v is not None), close[-1] * 0.02)
    entry_price = round(close[-1] - la * 0.3, 1)
    target_price = round(close[-1] + la * 4, 1)
    stop_loss = round(close[-1] - la * 1.5, 1)

    score = max(-100, min(100, score))
    if score >= 40: label, vote = "強いモメンタム", "approve"
    elif score >= 15: label, vote = "ポジティブ", "approve"
    elif score >= -10: label, vote = "中立", "conditional"
    elif score >= -30: label, vote = "弱い", "reject"
    else: label, vote = "ネガティブ", "reject"

    return {"name": "BALTHASAR", "score": score, "label": label, "vote": vote,
            "reasons": reasons, "source": "テクニカル分析（RSI/MACD/MA/出来高/CWH）",
            "entry_price": entry_price, "target_price": target_price, "stop_loss": stop_loss,
            "rsi": lr, "volume_ratio": lvr, "support_resistance": sr, "cwh": cwh}
