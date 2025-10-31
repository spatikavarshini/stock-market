from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from .models import StockPrediction, StockTicker
from .utils import (
    train_prediction_model, 
    generate_qr_code, 
    get_popular_tickers,
    fetch_realtime_data,
    search_tickers,
    load_tickers_from_csv,
    get_ticker_statistics
)
import json
from django.views.decorators.http import require_http_methods
from django.core.paginator import Paginator

def home(request):
    '''Home page showing popular stocks with real-time prices'''
    tickers = get_popular_tickers()
    
    # Get recent predictions
    recent_predictions = StockPrediction.objects.all()[:5]
    
    context = {
        'tickers': tickers,
        'recent_predictions': recent_predictions,
    }
    
    return render(request, 'home.html', context)

def prediction(request):
    '''Prediction page - handle form submission and display results'''
    context = {}
    
    # Pre-fill ticker if passed as query parameter
    prefill_ticker = request.GET.get('ticker', '')
    if prefill_ticker:
        context['ticker'] = prefill_ticker.upper()
    
    if request.method == 'POST':
        ticker = request.POST.get('ticker', '').upper()
        days = int(request.POST.get('days', 7))
        
        # Validate inputs
        if not ticker:
            messages.error(request, 'Please enter a valid ticker symbol')
            return render(request, 'prediction.html', context)
        
        if days < 1 or days > 30:
            messages.error(request, 'Days must be between 1 and 30')
            return render(request, 'prediction.html', context)
        
        # Train model and get predictions
        predictions, historical, info, score = train_prediction_model(ticker, days)
        
        if predictions is None:
            messages.error(request, f'Could not fetch data for ticker: {ticker}. Please verify the symbol is correct.')
            return render(request, 'prediction.html', context)
        
        # Get real-time data for left chart
        realtime_data = fetch_realtime_data(ticker)
        if realtime_data is not None and not realtime_data.empty:
            realtime_chart_data = [
                {
                    'date': idx.strftime('%H:%M') if 'hour' in str(realtime_data.index.freq).lower() or len(realtime_data) > 100 else idx.strftime('%Y-%m-%d'),
                    'price': float(row['Close'])
                }
                for idx, row in realtime_data.iterrows()
            ]
        else:
            # Use last 7 days of historical data as fallback
            realtime_chart_data = historical[-7:] if len(historical) >= 7 else historical
        
        # Get detailed statistics
        stats = get_ticker_statistics(ticker)
        
        # Generate QR code
        qr_data = f"Stock: {ticker}\nDays: {days}\nPredicted Price: ${predictions[-1]['price']:.2f}"
        qr_file = generate_qr_code(qr_data)
        
        # Save prediction to database
        stock_prediction = StockPrediction.objects.create(
            ticker=ticker,
            days_ahead=days,
            predicted_prices=predictions,
        )
        stock_prediction.qr_code.save(f'qr_{ticker}_{stock_prediction.id}.png', qr_file)
        
        # Calculate prediction summary
        first_price = predictions[0]['price']
        last_price = predictions[-1]['price']
        total_change = last_price - first_price
        total_change_percent = (total_change / first_price) * 100
        
        context = {
            'ticker': ticker,
            'days': days,
            'predictions': predictions,
            'historical': historical,
            'realtime': realtime_chart_data,
            'info': info,
            'stats': stats,
            'score': round(score * 100, 2) if score else None,
            'qr_code_url': stock_prediction.qr_code.url,
            'show_results': True,
            'total_change': total_change,
            'total_change_percent': total_change_percent,
            'prediction_direction': 'up' if total_change > 0 else 'down',
        }
        
        messages.success(request, f'Successfully generated predictions for {ticker}!')
    
    return render(request, 'prediction.html', context)

def ticker_info(request):
    '''Display information about available tickers with search and pagination'''
    search_query = request.GET.get('search', '')
    
    if search_query:
        # Search in CSV data
        tickers = search_tickers(search_query)
        
        # Enrich with real-time data for first 10 results
        enriched_tickers = []
        for ticker_data in tickers[:10]:
            try:
                import yfinance as yf
                stock = yf.Ticker(ticker_data['symbol'])
                info = stock.info
                ticker_data['current_price'] = info.get('currentPrice') or info.get('regularMarketPrice', 0)
                ticker_data['market_cap'] = info.get('marketCap', 0)
            except:
                ticker_data['current_price'] = 0
                ticker_data['market_cap'] = 0
            enriched_tickers.append(ticker_data)
        
        tickers = enriched_tickers
    else:
        # Show popular tickers by default
        tickers = get_popular_tickers()
    
    # Pagination
    paginator = Paginator(tickers, 20)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'total_tickers': len(load_tickers_from_csv()),
    }
    
    return render(request, 'ticker_info.html', context)

@require_http_methods(["GET"])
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

@require_http_methods(["GET"])
def search_tickers_ajax(request):
    '''AJAX endpoint for ticker search'''
    query = request.GET.get('q', '')
    if len(query) < 1:
        return JsonResponse({'results': []})
    
    results = search_tickers(query)
    return JsonResponse({'results': results[:10]})

def prediction_history(request):
    '''View to display prediction history'''
    predictions = StockPrediction.objects.all()
    
    # Pagination
    paginator = Paginator(predictions, 10)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    
    return render(request, 'prediction_history.html', context)

def ticker_detail(request, symbol):
    '''Detailed view for a specific ticker'''
    symbol = symbol.upper()
    
    # Get statistics
    stats = get_ticker_statistics(symbol)
    if not stats:
        messages.error(request, f'Could not fetch data for {symbol}')
        return redirect('stocks:ticker_info')
    
    # Get historical data for chart
    _, historical, info, _ = train_prediction_model(symbol, days_ahead=1)
    
    context = {
        'symbol': symbol,
        'stats': stats,
        'info': info,
        'historical': historical,
    }
    
    return render(request, 'ticker_detail.html', context)