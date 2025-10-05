import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis.agent import StockAnalysisAgent

def save_results_to_md(filename, results):
    import json
    with open(filename, "w") as f:
        f.write("# Stock Analysis Results\n\n")
        f.write("```json\n")
        f.write(json.dumps(results, indent=2))
        f.write("\n```\n")

if __name__ == "__main__":
    agent = StockAnalysisAgent(alpha_vantage_key="O22C8CGXOYF23S4Y")
    
    # Example 1: Analyze a single stock
    # ticker = "AAPL"
    # results = agent.analyze_stock(ticker, period="6mo")
    # save_results_to_md("AAPL_analysis.md", results)

    # Example 2: Analyze entire portfolio
    my_portfolio = {
        "MSFT": 5,
        "NVDA": 22,
        "AMZN": 19,
        "META": 5,
        "AMD": 18,
        "PANW": 4, 
        "INTC": 16, 
        "HOOD": 6, 
        "APP": 1, 
        "CLS": 1, 
        "EOSE": 50, 
        "RKLB": 17,
        "CEG": 3, 
        "NBIS": 8, 
        "TSM":  3, 
        "AVGO": 2,
        "SMR": 14,
        "RXRX": 45,
        "NKE": 10
    }

    cash_balance = 5000
    portfolio_results = agent.analyze_portfolio(my_portfolio, cash=cash_balance)
    save_results_to_md("portfolio_analysis.md", portfolio_results)
    
    # Example 3: Discover trending stocks
    discovery_results = agent.discover_trending_stocks(
        max_stocks=10,
        portfolio_tickers=list(my_portfolio.keys())
    )
    print(discovery_results)
