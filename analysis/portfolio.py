import datetime

def analyze_portfolio(agent, holdings, cash=0):
    """
    Analyze an entire portfolio of stocks

    Args:
        holdings: Dictionary of {ticker: shares_owned}
                    Example: {"AAPL": 50, "MSFT": 30, "GOOGL": 20}
        cash: Cash balance in portfolio (default: 0)

    Returns:
        Complete portfolio analysis with recommendations
    """
    print(f"\n{'='*70}")
    print(f"🎯 PORTFOLIO ANALYSIS")
    print(f"{'='*70}\n")
    
    portfolio_data = []
    total_value = cash
    
    # Analyze each holding
    for ticker, shares in holdings.items():
        print(f"\n📍 Analyzing {ticker} ({shares} shares)...")
        analysis = agent.analyze_stock(ticker, period="6mo")
        
        if "error" in analysis:
            print(f"⚠️  Skipping {ticker}: {analysis['error']}")
            continue
        
        position_value = analysis['current_price'] * shares
        total_value += position_value
        
        portfolio_data.append({
            'ticker': ticker,
            'shares': shares,
            'current_price': analysis['current_price'],
            'position_value': position_value,
            'recommendation': analysis['recommendation'],
            'technical': analysis['technical_analysis'],
            'fundamentals': analysis['fundamental_analysis'],
            'sentiment': analysis['sentiment_analysis']
        })
    
    if not portfolio_data:
        return {"error": "No valid holdings to analyze"}
    
    # Calculate portfolio metrics
    portfolio_metrics = calculate_portfolio_metrics(
        portfolio_data, total_value, cash
    )
    
    # Generate portfolio recommendations
    portfolio_recommendations = generate_portfolio_recommendations(
        portfolio_data, portfolio_metrics
    )
    
    portfolio_analysis = {
        "timestamp": datetime.datetime.now().isoformat(),
        "total_value": total_value,
        "cash": cash,
        "invested_value": total_value - cash,
        "holdings": portfolio_data,
        "metrics": portfolio_metrics,
        "recommendations": portfolio_recommendations
    }
    
    print_portfolio_report(portfolio_analysis)
    return portfolio_analysis


def calculate_portfolio_metrics(portfolio_data, total_value, cash):
    """Calculate portfolio-level metrics"""
    metrics = {}
    
    # Position sizing
    positions = []
    for holding in portfolio_data:
        allocation = (holding['position_value'] / total_value) * 100
        positions.append({
            'ticker': holding['ticker'],
            'allocation': allocation,
            'value': holding['position_value']
        })
    
    metrics['positions'] = sorted(positions, key=lambda x: x['allocation'], reverse=True)
    metrics['cash_allocation'] = (cash / total_value) * 100 if total_value > 0 else 0
    
    # Diversification score (simple version)
    num_holdings = len(portfolio_data)
    largest_position = max([p['allocation'] for p in positions]) if positions else 0
    
    if num_holdings >= 10 and largest_position < 15:
        metrics['diversification'] = "EXCELLENT"
    elif num_holdings >= 6 and largest_position < 25:
        metrics['diversification'] = "GOOD"
    elif num_holdings >= 3 and largest_position < 40:
        metrics['diversification'] = "MODERATE"
    else:
        metrics['diversification'] = "POOR"
    
    # Risk assessment
    high_risk_count = sum(1 for h in portfolio_data 
                            if h['recommendation']['risk_level'] == 'HIGH')
    risk_ratio = high_risk_count / len(portfolio_data) if portfolio_data else 0
    
    if risk_ratio > 0.5:
        metrics['portfolio_risk'] = "HIGH"
    elif risk_ratio > 0.25:
        metrics['portfolio_risk'] = "MODERATE"
    else:
        metrics['portfolio_risk'] = "LOW"
    
    # Action summary
    actions = {}
    for holding in portfolio_data:
        action = holding['recommendation']['action']
        actions[action] = actions.get(action, 0) + 1
    metrics['action_summary'] = actions
    
    # Sentiment distribution
    sentiments = {}
    for holding in portfolio_data:
        sent = holding['sentiment']['sentiment']
        sentiments[sent] = sentiments.get(sent, 0) + 1
    metrics['sentiment_distribution'] = sentiments
    
    # Average recommendation score
    avg_score = sum(h['recommendation']['score'] for h in portfolio_data) / len(portfolio_data)
    metrics['avg_recommendation_score'] = round(avg_score, 1)
    
    if avg_score >= 60:
        metrics['portfolio_health'] = "STRONG"
    elif avg_score >= 50:
        metrics['portfolio_health'] = "HEALTHY"
    elif avg_score >= 40:
        metrics['portfolio_health'] = "FAIR"
    else:
        metrics['portfolio_health'] = "WEAK"
    
    return metrics
    

def generate_portfolio_recommendations(portfolio_data, metrics):
    """Generate portfolio-level recommendations"""
    recommendations = {
        'immediate_actions': [],
        'rebalancing': [],
        'diversification': [],
        'overall_strategy': ''
    }
    
    # Immediate actions based on individual stock recommendations
    for holding in portfolio_data:
        ticker = holding['ticker']
        action = holding['recommendation']['action']
        score = holding['recommendation']['score']
        
        if action in ['SELL/AVOID'] or score < 35:
            recommendations['immediate_actions'].append(
                f"🔴 Consider selling {ticker} - Score: {score}/100"
            )
        elif action == 'BUY' and score > 70:
            recommendations['immediate_actions'].append(
                f"🟢 Consider adding to {ticker} position - Score: {score}/100"
            )
    
    # Rebalancing recommendations
    positions = metrics['positions']
    if positions:
        largest = positions[0]
        if largest['allocation'] > 30:
            recommendations['rebalancing'].append(
                f"⚖️  Reduce {largest['ticker']} position (currently {largest['allocation']:.1f}% - target <25%)"
            )
        
        # Identify underweight positions with good scores
        for holding in portfolio_data:
            ticker = holding['ticker']
            allocation = next(p['allocation'] for p in positions if p['ticker'] == ticker)
            score = holding['recommendation']['score']
            
            if allocation < 10 and score > 60:
                recommendations['rebalancing'].append(
                    f"⚖️  Consider increasing {ticker} (currently {allocation:.1f}%, score {score}/100)"
                )
    
    # Diversification advice
    if metrics['diversification'] in ['POOR', 'MODERATE']:
        num_holdings = len(portfolio_data)
        recommendations['diversification'].append(
            f"🎯 Portfolio needs more diversification (currently {num_holdings} holdings)"
        )
        recommendations['diversification'].append(
            "   Consider adding 3-5 more quality stocks from different sectors"
        )
    
    if metrics['cash_allocation'] > 20:
        recommendations['diversification'].append(
            f"💰 High cash allocation ({metrics['cash_allocation']:.1f}%) - consider deploying capital"
        )
    elif metrics['cash_allocation'] < 5:
        recommendations['diversification'].append(
            f"💰 Low cash reserves ({metrics['cash_allocation']:.1f}%) - consider keeping 5-10% in cash"
        )
    
    # Overall strategy
    health = metrics['portfolio_health']
    risk = metrics['portfolio_risk']
    
    if health == 'STRONG' and risk == 'LOW':
        recommendations['overall_strategy'] = "✅ Portfolio is well-positioned. Maintain current strategy and rebalance as needed."
    elif health in ['STRONG', 'HEALTHY'] and risk == 'MODERATE':
        recommendations['overall_strategy'] = "⚠️  Portfolio is performing well but has moderate risk. Monitor positions closely."
    elif health == 'FAIR':
        recommendations['overall_strategy'] = "⚠️  Portfolio needs attention. Review underperforming positions and consider rebalancing."
    else:
        recommendations['overall_strategy'] = "🔴 Portfolio requires immediate action. Consider reducing weak positions and reallocating."
    
    return recommendations
    

def print_portfolio_report(analysis):
    """Print formatted portfolio analysis report"""
    print(f"\n{'='*70}")
    print(f"📊 PORTFOLIO ANALYSIS REPORT")
    print(f"{'='*70}")
    print(f"⏰ Generated: {analysis['timestamp']}")
    print(f"\n💰 PORTFOLIO VALUE")
    print(f"   Total Value: ${analysis['total_value']:,.2f}")
    print(f"   Invested: ${analysis['invested_value']:,.2f}")
    print(f"   Cash: ${analysis['cash']:,.2f} ({analysis['metrics']['cash_allocation']:.1f}%)")
    
    print(f"\n📈 HOLDINGS BREAKDOWN")
    print(f"   {'Ticker':<8} {'Shares':<8} {'Price':<10} {'Value':<12} {'Allocation':<12} {'Action':<15} {'Score'}")
    print(f"   {'-'*85}")
    
    for holding in analysis['holdings']:
        ticker = holding['ticker']
        shares = holding['shares']
        price = holding['current_price']
        value = holding['position_value']
        allocation = (value / analysis['total_value']) * 100
        action = holding['recommendation']['action']
        score = holding['recommendation']['score']
        
        # Color coding for action
        action_emoji = "🟢" if "BUY" in action else "🔴" if "SELL" in action else "🟡"
        
        print(f"   {ticker:<8} {shares:<8.0f} ${price:<9.2f} ${value:<11,.2f} {allocation:<11.1f}% {action_emoji} {action:<13} {score}/100")
    
    metrics = analysis['metrics']
    
    print(f"\n📊 PORTFOLIO METRICS")
    print(f"   Overall Health: {metrics['portfolio_health']}")
    print(f"   Portfolio Risk: {metrics['portfolio_risk']}")
    print(f"   Diversification: {metrics['diversification']}")
    print(f"   Avg Recommendation Score: {metrics['avg_recommendation_score']}/100")
    
    print(f"\n🎯 ACTION SUMMARY")
    for action, count in metrics['action_summary'].items():
        print(f"   {action}: {count} position(s)")
    
    print(f"\n📰 SENTIMENT DISTRIBUTION")
    for sentiment, count in metrics['sentiment_distribution'].items():
        print(f"   {sentiment}: {count} position(s)")
    
    recs = analysis['recommendations']
    
    if recs['immediate_actions']:
        print(f"\n🚨 IMMEDIATE ACTIONS")
        for action in recs['immediate_actions']:
            print(f"   {action}")
    
    if recs['rebalancing']:
        print(f"\n⚖️  REBALANCING RECOMMENDATIONS")
        for rec in recs['rebalancing']:
            print(f"   {rec}")
    
    if recs['diversification']:
        print(f"\n🎯 DIVERSIFICATION ADVICE")
        for advice in recs['diversification']:
            print(f"   {advice}")
    
    print(f"\n💡 OVERALL STRATEGY")
    print(f"   {recs['overall_strategy']}")
    
    print(f"\n{'='*70}\n")

