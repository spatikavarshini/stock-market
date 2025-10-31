from django.urls import path
from . import views

app_name = 'stocks'

urlpatterns = [
    path('', views.home, name='home'),
    path('prediction/', views.prediction, name='prediction'),
    path('ticker-info/', views.ticker_info, name='ticker_info'),
    path('api/stock-data/', views.get_stock_data_ajax, name='stock_data_ajax'),
]