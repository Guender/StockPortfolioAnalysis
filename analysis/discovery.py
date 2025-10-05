import datetime
import yfinance as yf
def discover_trending_stocks(agent, max_stocks=10, portfolio_tickers=None):
    """
    Discover trending stocks from market news, social media, and market data
    Recommends stocks that could complement your existing portfolio
    
    Args:
        max_stocks: Maximum number of stocks to recommend (default: 10)
        portfolio_tickers: List of tickers already in portfolio to avoid duplicates
        
    Returns:
        Dictionary with trending stocks and recommendations
    """
    print(f"\n{'='*70}")
    print(f"🔍 DISCOVERING TRENDING STOCKS")
    print(f"{'='*70}\n")
    
    portfolio_tickers = portfolio_tickers or []
    
    # Step 1: Get trending stocks from multiple sources
    print("📊 Step 1: Scanning market movers...")
    trending_candidates = get_market_movers()
    
    # Step 2: Analyze news mentions
    print("📰 Step 2: Analyzing news mentions...")
    news_trending = get_news_trending_stocks()
    
    # Step 3: Get social sentiment (simulated from news for now)
    print("💬 Step 3: Checking social media buzz...")
    social_trending = get_social_sentiment_stocks(news_trending)
    
    # Step 4: Combine and score all candidates
    print("🧠 Step 4: Scoring candidates...")
    all_candidates = combine_trending_sources(
        trending_candidates, news_trending, social_trending
    )
    
    # Filter out existing portfolio stocks
    all_candidates = [t for t in all_candidates 
                        if t['ticker'] not in portfolio_tickers]
    
    # Step 5: Analyze top candidates
    print(f"📈 Step 5: Deep analysis of top {max_stocks} candidates...")
    analyzed_stocks = []
    
    for candidate in all_candidates[:max_stocks]:
        ticker = candidate['ticker']
        print(f"   Analyzing {ticker}...")
        
        analysis = agent.analyze_stock(ticker, period="3mo")
        if "error" not in analysis:
            analyzed_stocks.append({
                'ticker': ticker,
                'trending_score': candidate['score'],
                'trending_reasons': candidate['reasons'],
                'analysis': analysis,
                'recommendation': analysis['recommendation']
            })
    
    # Step 6: Generate final recommendations
    print("🎯 Step 6: Generating recommendations...")
    recommendations = generate_discovery_recommendations(
        analyzed_stocks, portfolio_tickers
    )
    
    discovery_results = {
        "timestamp": datetime.datetime.now().isoformat(),
        "total_candidates_found": len(all_candidates),
        "analyzed_stocks": analyzed_stocks,
        "recommendations": recommendations
    }
    
    print_discovery_report(discovery_results)
    return discovery_results

def get_market_movers():
    """Get stocks with significant price movements and volume"""
    candidates = []
    
    try:
        # Get most active NASDAQ stocks using predefined list
        # In production, you'd use an API or web scraping
        watchlist = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'META', 
                    'AMD', 'PANW', 'INTC', 'HOOD', 'APP', 'CLS', 'EOSE', 
                    'RKLB','CEG', 'NBIS', 'TSM', 'AVGO', 'SMR','RXRX', 'NKE']
        
        for ticker in watchlist[:15]:  # Check first 15 for speed
            try:
                stock = yf.Ticker(ticker)
                hist = stock.history(period="5d")
                
                if len(hist) < 2:
                    continue
                
                # Calculate metrics
                price_change = ((hist['Close'].iloc[-1] - hist['Close'].iloc[0]) 
                                / hist['Close'].iloc[0]) * 100
                avg_volume = hist['Volume'].mean()
                recent_volume = hist['Volume'].iloc[-1]
                volume_spike = (recent_volume / avg_volume) if avg_volume > 0 else 1
                
                score = 0
                reasons = []
                
                if abs(price_change) > 5:
                    score += 30
                    direction = "up" if price_change > 0 else "down"
                    reasons.append(f"📊 {abs(price_change):.1f}% price move {direction}")
                
                if volume_spike > 1.5:
                    score += 20
                    reasons.append(f"📈 {volume_spike:.1f}x volume spike")
                
                if score > 0:
                    candidates.append({
                        'ticker': ticker,
                        'score': score,
                        'reasons': reasons,
                        'source': 'market_movers'
                    })
            
            except Exception as e:
                continue
        
    except Exception as e:
        print(f"⚠️  Error getting market movers: {e}")
    
    return sorted(candidates, key=lambda x: x['score'], reverse=True)
    pass

def get_news_trending_stocks():
    """Analyze news to find frequently mentioned stocks"""
    trending = []
    
    try:
        # Sample tickers to check for news
        tickers = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'META', 
                    'AMD', 'PANW', 'INTC', 'HOOD', 'APP', 'CLS', 'EOSE', 
                    'RKLB','CEG', 'NBIS', 'TSM', 'AVGO', 'SMR','RXRX', 'NKE']
        
        for ticker in tickers:
            try:
                stock = yf.Ticker(ticker)
                news = stock.news
                
                if not news:
                    continue
                
                # Count recent news (last 7 days)
                recent_news = [n for n in news 
                                if (datetime.now().timestamp() - 
                                    n.get('providerPublishTime', 0)) < 7*24*3600]
                
                if len(recent_news) >= 3:
                    score = len(recent_news) * 5
                    reasons = [f"📰 {len(recent_news)} news articles this week"]
                    
                    # Check for positive keywords
                    titles = ' '.join([n.get('title', '').lower() 
                                        for n in recent_news[:5]])
                    
                    positive_keywords = ['surge', 'rally', 'gains', 'breakthrough', 
                                        'deal', 'partnership', 'innovation', 'record']
                    negative_keywords = ['lawsuit', 'decline', 'investigation', 
                                        'concern', 'warning']
                    
                    pos_count = sum(1 for kw in positive_keywords if kw in titles)
                    neg_count = sum(1 for kw in negative_keywords if kw in titles)
                    
                    if pos_count > neg_count:
                        score += 15
                        reasons.append("💚 Positive news sentiment")
                    elif neg_count > pos_count:
                        score -= 10
                        reasons.append("⚠️  Negative news sentiment")
                    
                    trending.append({
                        'ticker': ticker,
                        'score': score,
                        'reasons': reasons,
                        'source': 'news'
                    })
            
            except Exception:
                continue
    
    except Exception as e:
        print(f"⚠️  Error analyzing news: {e}")
    
    return sorted(trending, key=lambda x: x['score'], reverse=True)


def get_social_sentiment_stocks(news_trending):
    """
    Simulate social media sentiment analysis
    In production, this would integrate with Twitter API, Reddit API, etc.
    For now, we'll use news sentiment as a proxy
    """
    social_trending = []
    
    # Keywords that indicate social media buzz
    buzz_indicators = [
        'trending', 'viral', 'reddit', 'wallstreetbets', 'twitter', 
        'social media', 'retail investors', 'meme'
    ]
    
    for stock in news_trending[:10]:
        ticker = stock['ticker']
        try:
            stock_obj = yf.Ticker(ticker)
            news = stock_obj.news[:10]
            
            buzz_score = 0
            reasons = []
            
            for article in news:
                title = article.get('title', '').lower()
                summary = article.get('summary', '').lower()
                text = title + ' ' + summary
                
                for indicator in buzz_indicators:
                    if indicator in text:
                        buzz_score += 10
                        if indicator not in [r.split()[-1] for r in reasons]:
                            reasons.append(f"💬 Social media buzz detected")
                        break
            
            if buzz_score > 0:
                social_trending.append({
                    'ticker': ticker,
                    'score': buzz_score,
                    'reasons': reasons,
                    'source': 'social'
                })
        
        except Exception:
            continue
    
    return sorted(social_trending, key=lambda x: x['score'], reverse=True)
# Move your _get_social_sentiment_stocks logic here
pass

def combine_trending_sources(market_movers, news_trending, social_trending):
    """Combine and aggregate scores from all trending sources"""
    
    combined = {}
    
    # Aggregate all sources
    for source_list in [market_movers, news_trending, social_trending]:
        for item in source_list:
            ticker = item['ticker']
            
            if ticker not in combined:
                combined[ticker] = {
                    'ticker': ticker,
                    'score': 0,
                    'reasons': [],
                    'sources': []
                }
            
            combined[ticker]['score'] += item['score']
            combined[ticker]['reasons'].extend(item['reasons'])
            combined[ticker]['sources'].append(item['source'])
    
    # Remove duplicates from reasons
    for ticker in combined:
        combined[ticker]['reasons'] = list(set(combined[ticker]['reasons']))
    
    # Convert to list and sort
    result = list(combined.values())
    return sorted(result, key=lambda x: x['score'], reverse=True)
    # Move your _combine_trending_sources logic here
pass

def generate_discovery_recommendations(analyzed_stocks, portfolio_tickers):
    """Generate recommendations for discovered stocks"""
    
    recommendations = {
        'strong_buys': [],
        'potential_adds': [],
        'watch_list': [],
        'avoid': [],
        'diversification_analysis': {}
    }
    
    for stock in analyzed_stocks:
        ticker = stock['ticker']
        rec_score = stock['recommendation']['score']
        rec_action = stock['recommendation']['action']
        trending_score = stock['trending_score']
        
        # Calculate combined score (60% recommendation, 40% trending)
        combined_score = (rec_score * 0.6) + (trending_score * 0.4)
        
        stock_info = {
            'ticker': ticker,
            'recommendation_score': rec_score,
            'trending_score': trending_score,
            'combined_score': round(combined_score, 1),
            'action': rec_action,
            'trending_reasons': stock['trending_reasons'][:3],
            'key_strengths': stock['recommendation']['key_reasons'][:3]
        }
        
        # Categorize
        if combined_score >= 65 and 'BUY' in rec_action:
            recommendations['strong_buys'].append(stock_info)
        elif combined_score >= 55 and rec_action in ['BUY', 'HOLD/ACCUMULATE']:
            recommendations['potential_adds'].append(stock_info)
        elif combined_score >= 45:
            recommendations['watch_list'].append(stock_info)
        else:
            recommendations['avoid'].append(stock_info)
    
    # Diversification analysis
    if portfolio_tickers:
        recommendations['diversification_analysis'] = {
            'message': f"Found {len(analyzed_stocks)} trending stocks not in your portfolio",
            'portfolio_size': len(portfolio_tickers),
            'suggestion': get_diversification_suggestion(
                len(portfolio_tickers), 
                len(recommendations['strong_buys'])
            )
        }
    return recommendations
    # Move your _generate_discovery_recommendations logic here

def get_diversification_suggestion(portfolio_size, strong_buys):

        """Generate diversification suggestion"""
        
        if portfolio_size < 5:
            return f"Your portfolio has {portfolio_size} stocks. Consider adding 2-3 of the strong buy recommendations to improve diversification."
        elif portfolio_size < 10:
            return f"Your portfolio is moderately diversified with {portfolio_size} stocks. You could add 1-2 more if they fit your strategy."
        else:
            return f"Your portfolio is well-diversified with {portfolio_size} stocks. Only add new positions if they significantly improve your holdings."
  

def print_discovery_report(results):
    """Print formatted discovery report"""     
    print(f"\n{'='*70}")
    print(f"🔍 STOCK DISCOVERY REPORT")
    print(f"{'='*70}")
    print(f"⏰ Generated: {results['timestamp']}")
    print(f"📊 Total Candidates Scanned: {results['total_candidates_found']}")
    print(f"📈 Stocks Analyzed: {len(results['analyzed_stocks'])}")
    
    recs = results['recommendations']
    
    # Strong Buys
    if recs['strong_buys']:
        print(f"\n{'─'*70}")
        print(f"\n🟢 STRONG BUY RECOMMENDATIONS ({len(recs['strong_buys'])})")
        print(f"\n{'Ticker':<8} {'Combined':<10} {'Action':<15} {'Why Trending'}")
        print(f"{'-'*70}")
        
        for stock in recs['strong_buys']:
            print(f"{stock['ticker']:<8} {stock['combined_score']:<10.1f} {stock['action']:<15} {stock['trending_reasons'][0]}")
            if len(stock['trending_reasons']) > 1:
                for reason in stock['trending_reasons'][1:2]:
                    print(f"{'':8} {'':10} {'':15} {reason}")
    
    # Potential Adds
    if recs['potential_adds']:
        print(f"\n{'─'*70}")
        print(f"\n🟡 POTENTIAL ADDITIONS ({len(recs['potential_adds'])})")
        print(f"\n{'Ticker':<8} {'Combined':<10} {'Action':<15} {'Why Trending'}")
        print(f"{'-'*70}")
        
        for stock in recs['potential_adds']:
            print(f"{stock['ticker']:<8} {stock['combined_score']:<10.1f} {stock['action']:<15} {stock['trending_reasons'][0]}")
    
    # Watch List
    if recs['watch_list']:
        print(f"\n{'─'*70}")
        print(f"\n👁️  WATCH LIST ({len(recs['watch_list'])})")
        tickers = [s['ticker'] for s in recs['watch_list']]
        print(f"   {', '.join(tickers)}")
    
    # Diversification
    if 'diversification_analysis' in recs and recs['diversification_analysis']:
        div = recs['diversification_analysis']
        print(f"\n{'─'*70}")
        print(f"\n🎯 DIVERSIFICATION ANALYSIS")
        print(f"   {div['message']}")
        print(f"   💡 {div['suggestion']}")
    
    print(f"\n{'='*70}\n")