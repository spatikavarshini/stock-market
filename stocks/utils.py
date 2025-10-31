import yfinance as yf
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from datetime import datetime, timedelta
import qrcode
from io import BytesIO
from django.core.files import File
import json
import os
from django.conf import settings

def load_tickers_from_csv():
    '''Load tickers from CSV files and combine them'''
    tickers_list = []
    
    # Try to load from both CSV files
    csv_files = ['Tickers.csv', 'new_tickers.csv']
    
    for csv_file in csv_files:
        try:
            csv_path = os.path.join(settings.BASE_DIR, csv_file)
            if os.path.exists(csv_path):
                df = pd.read_csv(csv_path)
                
                # Handle different CSV formats
                if 'Symbol' in df.columns and 'Name' in df.columns:
                    for _, row in df.iterrows():
                        ticker_data = {
                            'symbol': str(row['Symbol']).strip(),
                            'name': str(row['Name']).strip() if pd.notna(row['Name']) else 'N/A',
                            'sector': str(row.get('Sector', 'N/A')).strip() if 'Sector' in row and pd.notna(row.get('Sector')) else 'N/A',
                            'industry': str(row.get('Industry', 'N/A')).strip() if 'Industry' in row and pd.notna(row.get('Industry')) else 'N/A',
                            'market_cap': row.get('Market Cap', None),
                            'country': str(row.get('Country', 'USA')).strip() if 'Country' in row else 'USA',
                        }
                        tickers_list.append(ticker_data)
                        
        except Exception as e:
            print(f"Error loading {csv_file}: {e}")
            continue
    
    # Remove duplicates based on symbol
    seen_symbols = set()
    unique_tickers = []
    for ticker in tickers_list:
        if ticker['symbol'] not in seen_symbols:
            seen_symbols.add(ticker['symbol'])
            unique_tickers.append(ticker)
    
    return unique_tickers

def fetch_stock_data(ticker, period='1mo'):
    '''Fetch historical stock data using yfinance'''
    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period=period)
        
        if hist.empty:
            return None, None
            
        info = stock.info
        return hist, info
    except Exception as e:
        print(f"Error fetching data for {ticker}: {e}")
        return None, None

def fetch_realtime_data(ticker):
    '''Fetch real-time intraday stock data (1 day, 5-minute intervals)'''
    try:
        stock = yf.Ticker(ticker)
        # Get 1 day of data with 5-minute intervals
        hist = stock.history(period='1d', interval='5m')
        
        # If intraday data is not available, try 5 days with 1-hour intervals
        if hist.empty:
            hist = stock.history(period='5d', interval='1h')
        
        return hist
    except Exception as e:
        print(f"Error fetching real-time data for {ticker}: {e}")
        return None

def train_prediction_model(ticker, days_ahead=7):
    '''Train Linear Regression model and predict future prices'''
    # Fetch historical data (1 year for better training)
    hist, info = fetch_stock_data(ticker, period='1y')
    
    if hist is None or hist.empty:
        return None, None, None, None
    
    # Prepare data
    df = hist.reset_index()
    df['Date_Ordinal'] = pd.to_datetime(df['Date']).map(datetime.toordinal)
    
    # Features and target
    X = df[['Date_Ordinal']].values
    y = df['Close'].values
    
    # Split data for validation
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Train model
    model = LinearRegression()
    model.fit(X_train, y_train)
    
    # Calculate R² score for model accuracy
    score = model.score(X_test, y_test)
    
    # Predict future prices
    last_date = df['Date'].max()
    future_dates = [last_date + timedelta(days=i+1) for i in range(days_ahead)]
    future_ordinals = np.array([d.toordinal() for d in future_dates]).reshape(-1, 1)
    
    predictions = model.predict(future_ordinals)
    
    # Format predictions
    prediction_data = [
        {
            'date': date.strftime('%Y-%m-%d'),
            'price': float(price),
            'change': float(price - y[-1]),
            'change_percent': float((price - y[-1]) / y[-1] * 100)
        }
        for date, price in zip(future_dates, predictions)
    ]
    
    # Historical data for chart (last 30 days)
    historical_data = [
        {
            'date': row['Date'].strftime('%Y-%m-%d'),
            'price': float(row['Close'])
        }
        for _, row in df.tail(30).iterrows()
    ]
    
    return prediction_data, historical_data, info, score

def generate_qr_code(data):
    '''Generate QR code for prediction results'''
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Save to BytesIO
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    
    return File(buffer, name='qr_code.png')

def get_popular_tickers():
    '''Return list of popular stock tickers with real-time info'''
    # First try to load from CSV
    csv_tickers = load_tickers_from_csv()
    
    if csv_tickers:
        # Use first 10 tickers from CSV
        selected_tickers = csv_tickers[:10]
    else:
        # Fallback to hardcoded popular tickers
        selected_tickers = [
            {'symbol': symbol, 'name': 'Loading...', 'sector': 'N/A', 'industry': 'N/A'}
            for symbol in ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA', 'META', 'NVDA', 'JPM', 'V', 'WMT']
        ]
    
    # Fetch current prices for selected tickers
    enriched_tickers = []
    for ticker_data in selected_tickers:
        symbol = ticker_data['symbol']
        try:
            stock = yf.Ticker(symbol)
            info = stock.info
            
            enriched_tickers.append({
                'symbol': symbol,
                'name': ticker_data.get('name') or info.get('longName', 'N/A'),
                'sector': ticker_data.get('sector') or info.get('sector', 'N/A'),
                'industry': ticker_data.get('industry') or info.get('industry', 'N/A'),
                'market_cap': info.get('marketCap', 0),
                'current_price': info.get('currentPrice') or info.get('regularMarketPrice', 0),
                'country': ticker_data.get('country', 'USA'),
            })
        except Exception as e:
            print(f"Error fetching info for {symbol}: {e}")
            # Still add the ticker but with basic info
            enriched_tickers.append({
                'symbol': symbol,
                'name': ticker_data.get('name', 'N/A'),
                'sector': ticker_data.get('sector', 'N/A'),
                'industry': ticker_data.get('industry', 'N/A'),
                'market_cap': 0,
                'current_price': 0,
                'country': ticker_data.get('country', 'USA'),
            })
    
    return enriched_tickers

def search_tickers(query):
    '''Search for tickers from CSV based on symbol or name'''
    all_tickers = load_tickers_from_csv()
    query = query.upper().strip()
    
    results = [
        ticker for ticker in all_tickers
        if query in ticker['symbol'].upper() or query in ticker['name'].upper()
    ]
    
    return results[:20]  # Return max 20 results

def get_ticker_statistics(ticker):
    '''Get detailed statistics for a ticker'''
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        hist = stock.history(period='1mo')
        
        if hist.empty:
            return None
        
        current_price = hist['Close'].iloc[-1]
        month_high = hist['High'].max()
        month_low = hist['Low'].min()
        avg_volume = hist['Volume'].mean()
        
        stats = {
            'current_price': float(current_price),
            'day_high': float(hist['High'].iloc[-1]),
            'day_low': float(hist['Low'].iloc[-1]),
            'month_high': float(month_high),
            'month_low': float(month_low),
            'avg_volume': int(avg_volume),
            'market_cap': info.get('marketCap', 0),
            'pe_ratio': info.get('trailingPE', 'N/A'),
            'dividend_yield': info.get('dividendYield', 0),
            '52_week_high': info.get('fiftyTwoWeekHigh', 'N/A'),
            '52_week_low': info.get('fiftyTwoWeekLow', 'N/A'),
        }
        
        return stats
    except Exception as e:
        print(f"Error fetching statistics for {ticker}: {e}")
        return None