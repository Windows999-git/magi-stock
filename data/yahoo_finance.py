import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from cachetools import TTLCache
from typing import Optional, Dict, Any, List

_cache = TTLCache(maxsize=100, ttl=300)


def _ticker(code: str) -> str:
    code = str(code).strip()
    return code if code.endswith(".T") else f"{code}.T"


def get_stock_info(code: str) -> Dict[str, Any]:
    cache_key = f"info_{code}"
    if cache_key in _cache:
        return _cache[cache_key]

    t = yf.Ticker(_ticker(code))
    info = t.info
    cp = info.get("currentPrice", info.get("regularMarketPrice", 0)) or 0
    pc = info.get("previousClose", 0) or 0
    mc = info.get("marketCap", 0) or 0
    tc = info.get("totalCash", 0) or 0
    td = info.get("totalDebt", 0) or 0
    nc = tc - td

    result = {
        "code": code.replace(".T", ""),
        "name": info.get("shortName", info.get("longName", code)),
        "sector": info.get("sector", ""),
        "industry": info.get("industry", ""),
        "market": "Tokyo",
        "current_price": cp,
        "previous_close": pc,
        "change_percent": round((cp - pc) / pc * 100, 2) if pc else 0,
        "volume": info.get("volume", 0) or 0,
        "avg_volume": info.get("averageVolume", 0) or 0,
        "market_cap": mc,
        "pe_ratio": info.get("trailingPE"),
        "forward_pe": info.get("forwardPE"),
        "pb_ratio": info.get("priceToBook"),
        "ps_ratio": info.get("priceToSalesTrailing12Months"),
        "dividend_yield": info.get("dividendYield", 0) or 0,
        "dividend_rate": info.get("dividendRate", 0) or 0,
        "roe": info.get("returnOnEquity"),
        "roa": info.get("returnOnAssets"),
        "profit_margin": info.get("profitMargins"),
        "operating_margin": info.get("operatingMargins"),
        "total_cash": tc,
        "total_debt": td,
        "net_cash": nc,
        "net_cash_ratio": round(nc / mc * 100, 2) if mc > 0 else 0,
        "free_cashflow": info.get("freeCashflow", 0) or 0,
        "revenue": info.get("totalRevenue", 0) or 0,
        "earnings": info.get("netIncomeToCommon", 0) or 0,
        "book_value": info.get("bookValue", 0) or 0,
        "shares_outstanding": info.get("sharesOutstanding", 0) or 0,
        "high_52w": info.get("fiftyTwoWeekHigh", 0) or 0,
        "low_52w": info.get("fiftyTwoWeekLow", 0) or 0,
        "ma_50": info.get("fiftyDayAverage", 0) or 0,
        "ma_200": info.get("twoHundredDayAverage", 0) or 0,
        "beta": info.get("beta"),
        "source": "Yahoo Finance (yfinance)"
    }
    _cache[cache_key] = result
    return result


def get_price_history(code: str, period: str = "1y", interval: str = "1d") -> Dict[str, Any]:
    cache_key = f"price_{code}_{period}_{interval}"
    if cache_key in _cache:
        return _cache[cache_key]

    t = yf.Ticker(_ticker(code))
    df = t.history(period=period, interval=interval)
    if df.empty:
        return {"dates": [], "open": [], "high": [], "low": [], "close": [], "volume": [], "source": "Yahoo Finance"}

    intra = interval in ["1m", "2m", "5m", "15m", "30m", "1h"]
    fmt = "%Y-%m-%d %H:%M" if intra else "%Y-%m-%d"
    result = {
        "dates": [d.strftime(fmt) for d in df.index],
        "open": [round(float(v), 1) for v in df["Open"]],
        "high": [round(float(v), 1) for v in df["High"]],
        "low": [round(float(v), 1) for v in df["Low"]],
        "close": [round(float(v), 1) for v in df["Close"]],
        "volume": [int(v) for v in df["Volume"]],
        "source": "Yahoo Finance (yfinance)"
    }
    _cache[cache_key] = result
    return result


def get_financials(code: str) -> Dict[str, Any]:
    cache_key = f"fin_{code}"
    if cache_key in _cache:
        return _cache[cache_key]

    t = yf.Ticker(_ticker(code))

    def to_dict(df):
        if df is None or df.empty:
            return {}
        r = {}
        for col in df.columns:
            k = col.strftime("%Y") if hasattr(col, "strftime") else str(col)
            r[k] = {}
            for idx in df.index:
                v = df.loc[idx, col]
                r[k][str(idx)] = None if pd.isna(v) else float(v)
        return r

    result = {
        "income_statement": to_dict(t.financials),
        "balance_sheet": to_dict(t.balance_sheet),
        "cashflow": to_dict(t.cashflow),
        "source": "Yahoo Finance (yfinance)"
    }
    _cache[cache_key] = result
    return result


def get_dividends(code: str) -> List[Dict[str, Any]]:
    t = yf.Ticker(_ticker(code))
    divs = t.dividends
    if divs.empty:
        return []
    r = []
    for dt, amt in divs.items():
        r.append({"date": dt.strftime("%Y-%m-%d"), "year": dt.year, "amount": round(float(amt), 2)})
    return r
