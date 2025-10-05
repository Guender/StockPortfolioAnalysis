import yfinance as yf
import requests
from .openbb_integration import get_seeking_alpha_summary

def fundamental_analysis(ticker, av_key=None):
    """
    Analyze fundamental data from Yahoo Finance, Alpha Vantage (if available), and Seeking Alpha (via OpenBB),
    then combine the results for a robust signal.
    """
    results = {}

    # --- Yahoo Finance ---
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        yahoo_fundamentals = {
            "market_cap": info.get("marketCap"),
            "pe_ratio": info.get("trailingPE"),
            "forward_pe": info.get("forwardPE"),
            "peg_ratio": info.get("pegRatio"),
            "price_to_book": info.get("priceToBook"),
            "profit_margin": info.get("profitMargins"),
            "revenue_growth": info.get("revenueGrowth"),
            "earnings_growth": info.get("earningsGrowth"),
            "debt_to_equity": info.get("debtToEquity"),
            "current_ratio": info.get("currentRatio"),
            "recommendation": info.get("recommendationKey"),
            "target_price": info.get("targetMeanPrice")
        }
        yahoo_fundamentals = {k: v for k, v in yahoo_fundamentals.items() if v is not None}
        yahoo_fundamentals['fundamental_signal'] = score_fundamentals(yahoo_fundamentals)
        results['yahoo'] = yahoo_fundamentals
    except Exception as e:
        print(f"⚠️  Yahoo Finance error: {e}")
        results['yahoo'] = {"fundamental_signal": "INSUFFICIENT_DATA"}

    # --- Alpha Vantage ---
    if av_key:
        try:
            url = f"https://www.alphavantage.co/query?function=OVERVIEW&symbol={ticker}&apikey={av_key}"
            resp = requests.get(url)
            data = resp.json()
            if "Symbol" in data:
                av_fundamentals = {
                    "market_cap": float(data.get("MarketCapitalization", 0)),
                    "pe_ratio": float(data.get("PERatio", 0)),
                    "peg_ratio": float(data.get("PEGRatio", 0)),
                    "price_to_book": float(data.get("PriceToBookRatio", 0)),
                    "profit_margin": float(data.get("ProfitMargin", 0)),
                    "revenue_growth": float(data.get("QuarterlyRevenueGrowthYOY", 0)),
                    "debt_to_equity": float(data.get("DebtToEquity", 0)),
                    "current_ratio": float(data.get("CurrentRatio", 0)),
                    "target_price": float(data.get("AnalystTargetPrice", 0))
                }
                av_fundamentals = {k: v for k, v in av_fundamentals.items() if v}
                av_fundamentals['fundamental_signal'] = score_fundamentals(av_fundamentals)
                results['alpha_vantage'] = av_fundamentals
            else:
                results['alpha_vantage'] = {"fundamental_signal": "INSUFFICIENT_DATA"}
        except Exception as e:
            print(f"⚠️  Alpha Vantage error: {e}")
            results['alpha_vantage'] = {"fundamental_signal": "INSUFFICIENT_DATA"}
    else:
        results['alpha_vantage'] = {"fundamental_signal": "NO_API_KEY"}

    # --- Seeking Alpha via OpenBB ---
    try:
        sa_summary = get_seeking_alpha_summary(ticker)
        # Only keep relevant fields for scoring
        sa_fields = {k: sa_summary.get(k) for k in ["pe_ratio", "profit_margin", "revenue_growth", "debt_to_equity"]}
        sa_fields = {k: v for k, v in sa_fields.items() if v is not None}
        sa_fields['fundamental_signal'] = score_fundamentals(sa_fields)
        results['seeking_alpha'] = sa_fields
    except Exception as e:
        results['seeking_alpha'] = {"fundamental_signal": "INSUFFICIENT_DATA", "error": str(e)}

    # --- Combine signals ---
    signals = [
        results['yahoo'].get('fundamental_signal', 'INSUFFICIENT_DATA'),
        results['alpha_vantage'].get('fundamental_signal', 'INSUFFICIENT_DATA'),
        results['seeking_alpha'].get('fundamental_signal', 'INSUFFICIENT_DATA')
    ]

    # Example: majority vote logic
    if signals.count("STRONG") >= 2:
        combined = "STRONG"
    elif signals.count("WEAK") >= 2:
        combined = "WEAK"
    elif "STRONG" in signals:
        combined = "MODERATE"
    else:
        combined = "INSUFFICIENT_DATA"

    results['fundamental_signal'] = combined

    return results

def score_fundamentals(data):
    """Score fundamentals as STRONG, MODERATE, or WEAK"""
    score = 0
    checks = 0
    
    # P/E ratio check (lower is better, but not too low)
    if "pe_ratio" in data and data["pe_ratio"]:
        checks += 1
        if 10 < data["pe_ratio"] < 25:
            score += 1
    
    # Profit margin check
    if "profit_margin" in data and data["profit_margin"]:
        checks += 1
        if data["profit_margin"] > 0.15:  # 15%+
            score += 1
    
    # Revenue growth check
    if "revenue_growth" in data and data["revenue_growth"]:
        checks += 1
        if data["revenue_growth"] > 0.1:  # 10%+
            score += 1
    
    # Debt to equity check
    if "debt_to_equity" in data and data["debt_to_equity"]:
        checks += 1
        if data["debt_to_equity"] < 100:  # Less than 1:1
            score += 1
    
    if checks == 0:
        return "INSUFFICIENT_DATA"
    
    ratio = score / checks
    if ratio >= 0.7:
        return "STRONG"
    elif ratio >= 0.4:
        return "MODERATE"
    else:
        return "WEAK"