import numpy as np
import pandas as pd
from typing import Dict, Any, List

def detect_cup_with_handle(close, volume, min_cup_days=30, max_cup_days=180):
    if len(close) < min_cup_days + 10:
        return {"detected": False, "score": 0, "reason": "Insufficient data"}
    c = np.array(close)
    v = np.array(volume, dtype=float)
    best_score = 0
    best_result = {"detected": False, "score": 0, "reason": "No pattern found"}
    for cup_len in range(min_cup_days, min(max_cup_days, len(c) - 10), 5):
        seg = c[-cup_len:]
        vs = v[-cup_len:]
        lr = seg[:int(cup_len * 0.15)].max()
        rr = seg[int(cup_len * 0.85):].max()
        cb = seg[int(cup_len * 0.3):int(cup_len * 0.7)].min()
        if lr == 0 or rr == 0: continue
        depth = (lr - cb) / lr * 100
        if depth < 12 or depth > 35: continue
        rim_d = abs(lr - rr) / lr * 100
        if rim_d > 10: continue
        lv = vs[:int(cup_len * 0.3)].mean()
        bv = vs[int(cup_len * 0.3):int(cup_len * 0.7)].mean()
        rv = vs[int(cup_len * 0.7):].mean()
        score = 0
        reasons = []
        if 15 <= depth <= 30: score += 30; reasons.append(f"Cup depth {depth:.1f}%")
        else: score += 15; reasons.append(f"Cup depth {depth:.1f}%")
        if rim_d < 3: score += 25; reasons.append("Excellent rim symmetry")
        elif rim_d < 7: score += 15; reasons.append("Good rim symmetry")
        else: score += 5
        if bv < lv: score += 20; reasons.append("Volume dry-up at bottom")
        if rv > bv: score += 15; reasons.append("Volume increase on right side")
        hd = c[-min(25, int(cup_len * 0.2)):]
        if len(hd) >= 5:
            hdrop = (hd.max() - hd.min()) / hd.max() * 100
            if 2 <= hdrop <= 12: score += 10; reasons.append(f"Handle: {hdrop:.1f}% pullback")
        if score > best_score:
            best_score = score
            best_result = {"detected": score >= 50, "score": min(score, 100),
                "cup_depth_pct": round(depth, 1), "cup_length_days": cup_len,
                "reasons": reasons, "source": "CWH analysis (O'Neil CANSLIM)"}
    return best_result

def detect_golden_dead_cross(close):
    if len(close) < 80:
        return {"signal": "none", "reason": "Insufficient data"}
    c = pd.Series(close)
    ma25 = c.rolling(25).mean()
    ma75 = c.rolling(75).mean()
    rd = ma25.iloc[-1] - ma75.iloc[-1]
    pd_val = ma25.iloc[-2] - ma75.iloc[-2]
    if pd_val <= 0 and rd > 0:
        return {"signal": "golden_cross", "description": "MA25 > MA75 crossover"}
    elif pd_val >= 0 and rd < 0:
        return {"signal": "dead_cross", "description": "MA25 < MA75 crossover"}
    elif rd > 0:
        return {"signal": "bullish", "description": "MA25 above MA75"}
    else:
        return {"signal": "bearish", "description": "MA25 below MA75"}
