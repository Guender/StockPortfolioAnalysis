import yfinance as yf

def sentiment_analysis(ticker):
    """Analyze news sentiment (basic version using yfinance news)"""
    try:
        stock = yf.Ticker(ticker)
        news = stock.news
        
        if not news:
            return {"sentiment": "NEUTRAL", "news_count": 0}
        
        # Simple sentiment based on news titles
        positive_words = ['surge', 'jump', 'gain', 'rise', 'bull', 'upgrade', 'beat', 'strong', 'growth']
        negative_words = ['fall', 'drop', 'decline', 'bear', 'downgrade', 'miss', 'weak', 'loss', 'crash']
        
        sentiment_score = 0
        for article in news[:10]:  # Check last 10 articles
            title = article.get('title', '').lower()
            sentiment_score += sum(1 for word in positive_words if word in title)
            sentiment_score -= sum(1 for word in negative_words if word in title)
        
        if sentiment_score > 2:
            sentiment = "POSITIVE"
        elif sentiment_score < -2:
            sentiment = "NEGATIVE"
        else:
            sentiment = "NEUTRAL"
        
        return {
            "sentiment": sentiment,
            "sentiment_score": sentiment_score,
            "news_count": len(news)
        }
    except Exception as e:
        print(f"⚠️  Could not fetch news: {e}")
        return {"sentiment": "NEUTRAL", "news_count": 0}