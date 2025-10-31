from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from .models import StockPrediction, StockTicker
from .utils import (
    train_prediction_model, 
    generate_qr_code, 
    get_popular_tickers,
    fetch_realtime_data
)
import json

def home(request):
    '''Home page showing popular stocks with real-time prices'''
    tickers = get_popular_tickers()
    return render(request, 'home.html', {'tickers': tickers})

def prediction(request):
    '''Prediction page - handle form submission and display results'''
    context = {}
    
    if request.method == 'POST':
        ticker = request.POST.get('ticker', '').upper()
        days = int(request.POST.get('days', 7))
        
        # Validate inputs
        if not ticker or days < 1 or days > 30:
            messages.error(request, 'Please enter valid ticker and days (1-30)')
            return render(request, 'prediction.html', context)
        
        # Train model and get predictions
        predictions, historical, info, score = train_prediction_model(ticker, days)
        
        if predictions is None:
            messages.error(request, f'Could not fetch data for ticker: {ticker}')
            return render(request, 'prediction.html', context)
        
        # Get real-time data for left chart
        realtime_data = fetch_realtime_data(ticker)
        if realtime_data is not None and not realtime_data.empty:
            realtime_chart_data = [
                {
                    'date': idx.strftime('%H:%M'),
                    'price': float(row['Close'])
                }
                for idx, row in realtime_data.iterrows()
            ]
        else:
            realtime_chart_data = []
        
        # Generate QR code
        qr_data = f"Ticker: {ticker}, Days: {days}, Predictions: {json.dumps(predictions)}"
        qr_file = generate_qr_code(qr_data)
        
        # Save prediction to database
        stock_prediction = StockPrediction.objects.create(
            ticker=ticker,
            days_ahead=days,
            predicted_prices=predictions,
        )
        stock_prediction.qr_code.save(f'qr_{ticker}_{stock_prediction.id}.png', qr_file)
        
        context = {
            'ticker': ticker,
            'days': days,
            'predictions': predictions,
            'historical': historical,
            'realtime': realtime_chart_data,
            'info': info,
            'score': round(score * 100, 2) if score else None,
            'qr_code_url': stock_prediction.qr_code.url,
            'show_results': True
        }
    
    return render(request, 'prediction.html', context)

def ticker_info(request):
    '''Display information about available tickers'''
    tickers = get_popular_tickers()
    return render(request, 'ticker_info.html', {'tickers': tickers})

def get_stock_data_ajax(request):
    '''AJAX endpoint for fetching real-time stock data'''
    ticker = request.GET.get('ticker', '')
    if not ticker:
        return JsonResponse({'error': 'No ticker provided'}, status=400)
    
    data = fetch_realtime_data(ticker)
    if data is None or data.empty:
        return JsonResponse({'error': 'Could not fetch data'}, status=400)
    
    chart_data = [
        {
            'date': idx.strftime('%H:%M'),
            'price': float(row['Close'])
        }
        for idx, row in data.iterrows()
    ]
    
    return JsonResponse({'data': chart_data})