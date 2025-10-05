from .data import fetch_stock_data
from .technical import technical_analysis, determine_trend, determine_momentum
from .fundamental import fundamental_analysis, score_fundamentals
from .sentiment import sentiment_analysis
from .recommendation import generate_recommendation
from .discovery import (
    discover_trending_stocks, get_market_movers, get_news_trending_stocks,
    get_social_sentiment_stocks, combine_trending_sources, generate_discovery_recommendations,
    get_diversification_suggestion, print_discovery_report
)
from .portfolio import (
    analyze_portfolio, calculate_portfolio_metrics, generate_portfolio_recommendations, print_portfolio_report
)

class StockAnalysisAgent:
    def __init__(self, alpha_vantage_key=None):
        self.av_key = alpha_vantage_key
        self.analysis_results = {}

    def analyze_stock(self, ticker, period="6mo"):
        stock_data = fetch_stock_data(ticker, period)
        if stock_data is None:
            return {"error": f"Could not fetch data for {ticker}"}
        technical = technical_analysis(stock_data)
        fundamentals = fundamental_analysis(ticker, self.av_key)
        sentiment = sentiment_analysis(ticker)
        recommendation = generate_recommendation(
            ticker, technical, fundamentals, sentiment, stock_data
        )
        self.analysis_results = {
            "ticker": ticker,
            "timestamp": None,  # Set as needed
            "current_price": stock_data['Close'].iloc[-1],
            "technical_analysis": technical,
            "fundamental_analysis": fundamentals,
            "sentiment_analysis": sentiment,
            "recommendation": recommendation
        }
        self.print_report()
        return self.analysis_results

    def analyze_portfolio(self, holdings, cash=0):
        return analyze_portfolio(self, holdings, cash)

    def discover_trending_stocks(self, max_stocks=10, portfolio_tickers=None):
        return discover_trending_stocks(self, max_stocks, portfolio_tickers)

    def print_report(self):
        """Print formatted analysis report"""
        r = self.analysis_results
        
        print(f"\n{'='*60}")
        print(f"📊 STOCK ANALYSIS REPORT: {r['ticker']}")
        print(f"{'='*60}")
        print(f"⏰ Generated: {r['timestamp']}")
        print(f"💵 Current Price: ${r['current_price']:.2f}")
        print(f"\n{'─'*60}")
        
        # Technical
        tech = r['technical_analysis']
        print(f"\n📈 TECHNICAL ANALYSIS")
        print(f"   Trend: {tech['trend_signal']}")
        print(f"   RSI: {tech['rsi']:.2f}")
        print(f"   MACD: {tech['macd']:.2f} (Signal: {tech['macd_signal']:.2f})")
        print(f"   MA20: ${tech['ma20']:.2f} | MA50: ${tech['ma50']:.2f}")
        
        # Fundamental
        fund = r['fundamental_analysis']
        print(f"\n💰 FUNDAMENTAL ANALYSIS")
        print(f"   Signal: {fund.get('fundamental_signal', 'N/A')}")
        if 'pe_ratio' in fund:
            print(f"   P/E Ratio: {fund['pe_ratio']:.2f}")
        if 'profit_margin' in fund:
            print(f"   Profit Margin: {fund['profit_margin']*100:.1f}%")
        
        # Sentiment
        sent = r['sentiment_analysis']
        print(f"\n📰 SENTIMENT ANALYSIS")
        print(f"   Sentiment: {sent['sentiment']}")
        print(f"   News Articles: {sent['news_count']}")
        
        # Recommendation
        rec = r['recommendation']
        print(f"\n{'─'*60}")
        print(f"\n🎯 RECOMMENDATION: {rec['action']}")
        print(f"   Score: {rec['score']}/100")
        print(f"   Confidence: {rec['confidence']:.0f}%")
        print(f"   Risk Level: {rec['risk_level']}")
        print(f"\n   {rec['explanation']}")
        print(f"\n   Key Reasons:")
        for reason in rec['key_reasons']:
            print(f"   {reason}")
        
        print(f"\n{'='*60}\n")