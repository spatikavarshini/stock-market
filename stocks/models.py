from django.db import models
from django.utils import timezone

class StockPrediction(models.Model):
    '''Model to store prediction history'''
    ticker = models.CharField(max_length=10)
    days_ahead = models.IntegerField()
    predicted_prices = models.JSONField()
    created_at = models.DateTimeField(default=timezone.now)
    qr_code = models.ImageField(upload_to='qr_codes/', blank=True, null=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.ticker} - {self.days_ahead} days - {self.created_at.strftime('%Y-%m-%d %H:%M')}"

class StockTicker(models.Model):
    '''Model to store ticker information'''
    symbol = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=200)
    sector = models.CharField(max_length=100, blank=True)
    industry = models.CharField(max_length=100, blank=True)
    market_cap = models.BigIntegerField(null=True, blank=True)
    last_updated = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.symbol} - {self.name}"