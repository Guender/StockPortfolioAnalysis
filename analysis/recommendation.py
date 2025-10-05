def generate_recommendation(ticker, technical, fundamentals, sentiment, df):
    """Generate final buy/sell/hold recommendation using reasoning"""
    
    # Scoring system
    score = 0
    max_score = 0
    reasons = []
    
    # Technical Analysis Weight: 40%
    max_score += 40
    tech_score = 0
    
    if technical['trend_signal'] == 'BULLISH':
        tech_score += 15
        reasons.append("✅ Bullish trend (price above MA20 and MA50)")
    elif technical['trend_signal'] == 'BEARISH':
        tech_score -= 15
        reasons.append("❌ Bearish trend (price below moving averages)")
    
    if 'OVERSOLD' in technical['momentum_signal']:
        tech_score += 10
        reasons.append("✅ RSI indicates oversold (potential bounce)")
    elif 'OVERBOUGHT' in technical['momentum_signal']:
        tech_score -= 10
        reasons.append("❌ RSI indicates overbought (potential pullback)")
    
    if 'BULLISH_CROSS' in technical['momentum_signal']:
        tech_score += 8
        reasons.append("✅ MACD bullish crossover")
    elif 'BEARISH_CROSS' in technical['momentum_signal']:
        tech_score -= 8
        reasons.append("❌ MACD bearish crossover")
    
    if technical['bb_position'] < 0.2:
        tech_score += 7
        reasons.append("✅ Near lower Bollinger Band (potential support)")
    elif technical['bb_position'] > 0.8:
        tech_score -= 7
        reasons.append("❌ Near upper Bollinger Band (potential resistance)")
    
    score += tech_score
    
    # Fundamental Analysis Weight: 35%
    max_score += 35
    fund_score = 0
    
    fund_signal = fundamentals.get('fundamental_signal', 'INSUFFICIENT_DATA')
    if fund_signal == 'STRONG':
        fund_score += 25
        reasons.append("✅ Strong fundamentals (good PE, margins, growth)")
    elif fund_signal == 'MODERATE':
        fund_score += 15
        reasons.append("⚠️  Moderate fundamentals")
    elif fund_signal == 'WEAK':
        fund_score -= 10
        reasons.append("❌ Weak fundamentals")
    
    if 'target_price' in fundamentals:
        current = df['Close'].iloc[-1]
        target = fundamentals['target_price']
        upside = ((target - current) / current) * 100
        if upside > 15:
            fund_score += 10
            reasons.append(f"✅ Analyst target shows {upside:.1f}% upside")
        elif upside < -10:
            fund_score -= 10
            reasons.append(f"❌ Analyst target shows {upside:.1f}% downside")
    
    score += fund_score
    
    # Sentiment Analysis Weight: 25%
    max_score += 25
    sent_score = 0
    
    if sentiment['sentiment'] == 'POSITIVE':
        sent_score += 20
        reasons.append("✅ Positive news sentiment")
    elif sentiment['sentiment'] == 'NEGATIVE':
        sent_score -= 20
        reasons.append("❌ Negative news sentiment")
    else:
        sent_score += 5
        reasons.append("⚠️  Neutral news sentiment")
    
    score += sent_score
    
    # Normalize score to 0-100
    normalized_score = ((score + max_score/2) / max_score) * 100
    confidence = abs(normalized_score - 50) * 2  # Confidence based on distance from neutral
    
    # Determine recommendation
    if normalized_score >= 65:
        action = "BUY"
        explanation = f"Strong buying opportunity with {confidence:.0f}% confidence"
    elif normalized_score >= 55:
        action = "HOLD/ACCUMULATE"
        explanation = f"Moderate buy signals with {confidence:.0f}% confidence"
    elif normalized_score >= 45:
        action = "HOLD"
        explanation = f"Neutral signals, monitor for better entry/exit"
    elif normalized_score >= 35:
        action = "HOLD/REDUCE"
        explanation = f"Moderate sell signals with {confidence:.0f}% confidence"
    else:
        action = "SELL/AVOID"
        explanation = f"Strong selling signals with {confidence:.0f}% confidence"
    
    return {
        "action": action,
        "score": round(normalized_score, 1),
        "confidence": round(confidence, 1),
        "explanation": explanation,
        "key_reasons": reasons[:5],  # Top 5 reasons
        "risk_level": "HIGH" if confidence < 50 else "MODERATE" if confidence < 70 else "LOW"
    }