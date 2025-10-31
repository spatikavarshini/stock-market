from django.contrib import admin
from .models import StockPrediction, StockTicker

@admin.register(StockPrediction)
class StockPredictionAdmin(admin.ModelAdmin):
    list_display = ['ticker', 'days_ahead', 'created_at']
    list_filter = ['ticker', 'created_at']
    search_fields = ['ticker']

@admin.register(StockTicker)
class StockTickerAdmin(admin.ModelAdmin):
    list_display = ['symbol', 'name', 'sector', 'industry', 'last_updated']
    list_filter = ['sector', 'industry']
    search_fields = ['symbol', 'name']