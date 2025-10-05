import yfinance as yf
import pandas as pd

def fetch_stock_data(ticker: str, period: str) -> pd.DataFrame:
    try:
        stock = yf.Ticker(ticker)
        df = stock.history(period=period)
        if df.empty:
            print(f"❌ No data found for {ticker}")
            return None
        return df
    except Exception as e:
        print(f"❌ Error fetching data: {e}")
        return None