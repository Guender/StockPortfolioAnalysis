def technical_analysis(df):
    """Calculate technical indicators"""
    analysis = {}
    
    # Calculate indicators
    close = df['Close']
    
    # Moving Averages
    ma20 = close.rolling(window=20).mean()
    ma50 = close.rolling(window=50).mean()
    ma200 = close.rolling(window=200).mean() if len(df) >= 200 else None
    
    analysis['ma20'] = ma20.iloc[-1]
    analysis['ma50'] = ma50.iloc[-1]
    analysis['ma200'] = ma200.iloc[-1] if ma200 is not None else None
    
    # RSI (Relative Strength Index)
    delta = close.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    analysis['rsi'] = rsi.iloc[-1]
    
    # MACD
    exp1 = close.ewm(span=12, adjust=False).mean()
    exp2 = close.ewm(span=26, adjust=False).mean()
    macd = exp1 - exp2
    signal = macd.ewm(span=9, adjust=False).mean()
    analysis['macd'] = macd.iloc[-1]
    analysis['macd_signal'] = signal.iloc[-1]
    
    # Bollinger Bands
    bb_middle = close.rolling(window=20).mean()
    bb_std = close.rolling(window=20).std()
    bb_upper = bb_middle + (bb_std * 2)
    bb_lower = bb_middle - (bb_std * 2)
    
    current_price = close.iloc[-1]
    analysis['bb_upper'] = bb_upper.iloc[-1]
    analysis['bb_lower'] = bb_lower.iloc[-1]
    analysis['bb_position'] = (current_price - bb_lower.iloc[-1]) / (bb_upper.iloc[-1] - bb_lower.iloc[-1])
    
    # Trend signals
    analysis['trend_signal'] = determine_trend(current_price, ma20.iloc[-1], ma50.iloc[-1])
    analysis['momentum_signal'] = determine_momentum(analysis['rsi'], analysis['macd'], analysis['macd_signal'])
    
    return analysis

def determine_trend(price, ma20, ma50):
    """Determine trend based on moving averages"""
    if price > ma20 > ma50:
        return "BULLISH"
    elif price < ma20 < ma50:
        return "BEARISH"
    else:
        return "NEUTRAL"

def determine_momentum(rsi, macd, signal):
    """Determine momentum signals"""
    signals = []
    
    if rsi > 70:
        signals.append("OVERBOUGHT")
    elif rsi < 30:
        signals.append("OVERSOLD")
    
    if macd > signal:
        signals.append("BULLISH_CROSS")
    else:
        signals.append("BEARISH_CROSS")
    
    return " | ".join(signals) if signals else "NEUTRAL"