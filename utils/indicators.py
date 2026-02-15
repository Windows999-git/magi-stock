import numpy as np
import pandas as pd
from typing import List, Optional

def sma(data, period):
    s = pd.Series(data)
    r = s.rolling(window=period).mean()
    return [round(v, 2) if not pd.isna(v) else None for v in r]

def ema(data, period):
    s = pd.Series(data)
    r = s.ewm(span=period, adjust=False).mean()
    return [round(v, 2) if not pd.isna(v) else None for v in r]

def rsi(data, period=14):
    s = pd.Series(data)
    delta = s.diff()
    gain = delta.where(delta > 0, 0.0)
    loss = (-delta).where(delta < 0, 0.0)
    ag = gain.ewm(alpha=1/period, min_periods=period).mean()
    al = loss.ewm(alpha=1/period, min_periods=period).mean()
    rs = ag / al
    r = 100 - (100 / (1 + rs))
    return [round(v, 2) if not pd.isna(v) else None for v in r]

def macd(data, fast=12, slow=26, signal=9):
    s = pd.Series(data)
    ef = s.ewm(span=fast, adjust=False).mean()
    es = s.ewm(span=slow, adjust=False).mean()
    ml = ef - es
    sl = ml.ewm(span=signal, adjust=False).mean()
    h = ml - sl
    to_list = lambda x: [round(v, 2) if not pd.isna(v) else None for v in x]
    return {"macd": to_list(ml), "signal": to_list(sl), "histogram": to_list(h)}

def bollinger_bands(data, period=20, std_dev=2.0):
    s = pd.Series(data)
    m = s.rolling(window=period).mean()
    st = s.rolling(window=period).std()
    u = m + std_dev * st
    lo = m - std_dev * st
    to_list = lambda x: [round(v, 2) if not pd.isna(v) else None for v in x]
    return {"upper": to_list(u), "middle": to_list(m), "lower": to_list(lo)}

def atr(high, low, close, period=14):
    h, l, c = pd.Series(high), pd.Series(low), pd.Series(close)
    pc = c.shift(1)
    tr = pd.concat([h - l, (h - pc).abs(), (l - pc).abs()], axis=1).max(axis=1)
    r = tr.rolling(window=period).mean()
    return [round(v, 2) if not pd.isna(v) else None for v in r]

def adx(high, low, close, period=14):
    h, l, c = pd.Series(high), pd.Series(low), pd.Series(close)
    pdm = h.diff(); mdm = -l.diff()
    pdm[pdm < 0] = 0; mdm[mdm < 0] = 0
    tr = pd.concat([h - l, (h - c.shift(1)).abs(), (l - c.shift(1)).abs()], axis=1).max(axis=1)
    atr_v = tr.ewm(alpha=1/period, min_periods=period).mean()
    pdi = 100 * (pdm.ewm(alpha=1/period, min_periods=period).mean() / atr_v)
    mdi = 100 * (mdm.ewm(alpha=1/period, min_periods=period).mean() / atr_v)
    dx = 100 * ((pdi - mdi).abs() / (pdi + mdi))
    r = dx.ewm(alpha=1/period, min_periods=period).mean()
    return [round(v, 2) if not pd.isna(v) else None for v in r]

def stochastic(high, low, close, k_period=14, d_period=3):
    h, l, c = pd.Series(high), pd.Series(low), pd.Series(close)
    ll = l.rolling(window=k_period).min()
    hh = h.rolling(window=k_period).max()
    k = 100 * (c - ll) / (hh - ll)
    d = k.rolling(window=d_period).mean()
    to_list = lambda x: [round(v, 2) if not pd.isna(v) else None for v in x]
    return {"k": to_list(k), "d": to_list(d)}

def volume_change_rate(volume, period=20):
    v = pd.Series(volume, dtype=float)
    avg = v.rolling(window=period).mean()
    r = v / avg
    return [round(val, 2) if not pd.isna(val) else None for val in r]

def price_ma_deviation(close, period=25):
    c = pd.Series(close)
    ma = c.rolling(window=period).mean()
    dev = (c - ma) / ma * 100
    return [round(v, 2) if not pd.isna(v) else None for v in dev]

def support_resistance(high, low, close, window=20):
    h, l, c = pd.Series(high), pd.Series(low), pd.Series(close)
    res_levels, sup_levels = [], []
    for i in range(window, len(h) - window):
        if h.iloc[i] == h.iloc[i-window:i+window+1].max():
            res_levels.append(round(float(h.iloc[i]), 1))
        if l.iloc[i] == l.iloc[i-window:i+window+1].min():
            sup_levels.append(round(float(l.iloc[i]), 1))
    def dedup(levels, th=0.02):
        if not levels: return []
        levels = sorted(set(levels))
        r = [levels[0]]
        for lv in levels[1:]:
            if abs(lv - r[-1]) / r[-1] > th: r.append(lv)
        return r
    return {"resistance": dedup(res_levels)[-3:], "support": dedup(sup_levels)[:3]}
