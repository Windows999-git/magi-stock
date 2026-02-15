from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class StockInfo(BaseModel):
    code: str
    name: str
    sector: str = ""
    market: str = ""
    current_price: float = 0
    change_percent: float = 0
    volume: int = 0
    market_cap: float = 0
    pe_ratio: Optional[float] = None
    pb_ratio: Optional[float] = None
    dividend_yield: Optional[float] = None
    net_cash: float = 0
    net_cash_ratio: float = 0
    source: str = "Yahoo Finance"


class PriceData(BaseModel):
    dates: List[str]
    open: List[float]
    high: List[float]
    low: List[float]
    close: List[float]
    volume: List[int]
    source: str = "Yahoo Finance"


class MAGIScore(BaseModel):
    name: str
    score: float = Field(default=0, ge=-100, le=100)
    label: str = ""
    vote: str = ""
    reasons: List[str] = []
    source: str = ""


class RiskScore(BaseModel):
    name: str = "CASPAR"
    score: float = Field(default=50, ge=0, le=100)
    label: str = ""
    vote: str = ""
    reasons: List[str] = []
    stop_loss: float = 0
    position_size_pct: float = 0
    source: str = ""


class MetricsGrade(BaseModel):
    name: str
    grade: str = "C"
    value: float = 0
    description: str = ""
    source: str = ""


class MAGI4Report(BaseModel):
    name: str = "MAGI-4"
    overall_grade: str = "C"
    metrics: List[MetricsGrade] = []
    vote: str = "neutral"
    reasons: List[str] = []


class SeeleReport(BaseModel):
    name: str = "SEELE"
    hype_score: float = Field(default=0, ge=0, le=100)
    label: str = "Cool"
    x_attention: float = 1.0
    bbs_attention: float = 1.0
    volume_ratio: float = 1.0
    rsi_value: float = 50
    reasons: List[str] = []
    recommendation: str = ""


class EntryPoint(BaseModel):
    entry_price: float = 0
    target_price: float = 0
    stop_loss: float = 0
    risk_reward_ratio: float = 0
    win_rate: float = 0
    expected_value: float = 0
    source: str = ""


class MAGIJudgment(BaseModel):
    stock_code: str
    stock_name: str
    melchior: MAGIScore
    balthasar: MAGIScore
    caspar: RiskScore
    magi4: MAGI4Report
    seele: SeeleReport
    final_score: float = 0
    priority_rank: str = "C"
    priority_stars: int = 3
    entry_point: EntryPoint = EntryPoint()
    summary: str = ""
    caution: str = ""
    timestamp: str = ""


class SimpleFinancialRow(BaseModel):
    year: int
    value: float
    formatted: str
    yoy_change: Optional[float] = None
    emoji: str = ""
    comment: str = ""


class SimpleFinancials(BaseModel):
    stock_code: str
    stock_name: str
    revenue: List[SimpleFinancialRow] = []
    operating_income: List[SimpleFinancialRow] = []
    net_income: List[SimpleFinancialRow] = []
    dividends: List[SimpleFinancialRow] = []
    revenue_comment: str = ""
    income_comment: str = ""
    dividend_comment: str = ""
    source: str = "Yahoo Finance / EDINET"


class EarningsImpact(BaseModel):
    date: str
    quarter: str = ""
    result_summary: str = ""
    price_before: float = 0
    price_after: float = 0
    change_pct: float = 0
    market_reaction: str = ""
    emoji: str = ""
    report_link: str = ""
    presentation_link: str = ""
    source: str = ""
