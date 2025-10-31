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

def fetch_stock_data(ticker, period='1mo'):
    '''Fetch historical stock data using yfinance'''
    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period=period)
        return hist, stock.info
    except Exception as e:
        print(f"Error fetching data for {ticker}: {e}")
        return None, None

def fetch_realtime_data(ticker):
    '''Fetch real-time intraday stock data (1 day, 5-minute intervals)'''
    try:
        stock = yf.Ticker(ticker)
        # Get 1 day of data with 5-minute intervals
        hist = stock.history(period='1d', interval='5m')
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
            'price': float(price)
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
    '''Return list of popular stock tickers with info'''
    tickers = ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA', 'META', 'NVDA', 'JPM', 'V', 'WMT']
    ticker_info = []
    
    for symbol in tickers:
        try:
            stock = yf.Ticker(symbol)
            info = stock.info
            ticker_info.append({
                'symbol': symbol,
                'name': info.get('longName', 'N/A'),
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'market_cap': info.get('marketCap', 0),
                'current_price': info.get('currentPrice', 0),
            })
        except:
            continue
    
    return ticker_info