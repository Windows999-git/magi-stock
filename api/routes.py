# -*- coding: utf-8 -*-
from fastapi import APIRouter, HTTPException, Query
from typing import Optional
import traceback

router = APIRouter()

@router.get("/stock/{code}")
async def get_stock(code: str):
    try:
        from data.yahoo_finance import get_stock_info
        return get_stock_info(code)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stock/{code}/price")
async def get_price(code: str, period: str = "1y", interval: str = "1d"):
    try:
        from data.yahoo_finance import get_price_history
        return get_price_history(code, period, interval)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stock/{code}/magi")
async def get_magi_judgment(code: str):
    try:
        from magi.judge import run_judgment
        return run_judgment(code)
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stock/{code}/simple")
async def get_simple_financials(code: str):
    try:
        from data.simple_financials import get_simple_financials
        return get_simple_financials(code)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sectors")
async def get_sectors_api():
    from data.stock_list import get_sectors
    return get_sectors()

@router.get("/themes")
async def get_themes_api():
    from data.stock_list import get_themes
    return get_themes()

@router.get("/stocks")
async def get_stock_list_api(sector: Optional[str] = None, theme: Optional[str] = None):
    from data.stock_list import get_stock_list
    return get_stock_list(sector=sector, theme=theme)

@router.get("/scan")
async def scan_stocks(sector: Optional[str] = None, theme: Optional[str] = None, limit: int = 200):
    from data.stock_list import get_stock_list
    from data.yahoo_finance import get_stock_info, get_price_history
    from magi import melchior, balthasar, caspar
    stocks = get_stock_list(sector=sector, theme=theme)
    results = []
    for s in stocks:
        try:
            info = get_stock_info(s["code"])
            price = get_price_history(s["code"], period="3mo", interval="1d")
            m = melchior.analyze(info)
            b = balthasar.analyze(price, info)
            c = caspar.analyze(price, info)
            total = m["score"] * 0.25 + b["score"] * 0.45 + (100 - c["score"]) * 0.30
            results.append({
                "code": s["code"], "name": info.get("name", s["name"]),
                "sector": s.get("sector", ""),
                "price": info.get("current_price", 0),
                "change_pct": round(info.get("change_percent", 0) or 0, 2),
                "volume": info.get("volume", 0),
                "melchior": m["score"], "balthasar": b["score"], "caspar": c["score"],
                "m_label": m["label"], "b_label": b["label"], "c_label": c["label"],
                "m_vote": m["vote"], "b_vote": b["vote"], "c_vote": c["vote"],
                "total_score": round(total, 1),
                "rsi": round(b.get("rsi", 50), 1),
                "volume_ratio": round(b.get("volume_ratio", 1.0), 1),
                "entry": b.get("entry_price", 0),
                "target": b.get("target_price", 0),
                "stop_loss": c.get("stop_loss", 0),
            })
        except Exception as e:
            print(f"Skip {s['code']}: {e}")
    results.sort(key=lambda x: x["total_score"], reverse=True)
    return results[:limit]
