from django.urls import path
from . import views

app_name = 'stocks'

urlpatterns = [
    path('', views.home, name='home'),
    path('prediction/', views.prediction, name='prediction'),
    path('ticker-info/', views.ticker_info, name='ticker_info'),
    path('ticker/<str:symbol>/', views.ticker_detail, name='ticker_detail'),
    path('prediction-history/', views.prediction_history, name='prediction_history'),
    
    # AJAX endpoints
    path('api/stock-data/', views.get_stock_data_ajax, name='stock_data_ajax'),
    path('api/search-tickers/', views.search_tickers_ajax, name='search_tickers_ajax'),
]