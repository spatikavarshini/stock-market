"""
Management command to load tickers from CSV files into the database

Usage: python manage.py load_tickers
Place this file in: stocks/management/commands/load_tickers.py
"""

from django.core.management.base import BaseCommand
from stocks.models import StockTicker
from stocks.utils import load_tickers_from_csv
import yfinance as yf

class Command(BaseCommand):
    help = 'Load stock tickers from CSV files into the database'

    def add_arguments(self, parser):
        parser.add_argument(
            '--limit',
            type=int,
            default=None,
            help='Limit the number of tickers to load'
        )
        parser.add_argument(
            '--update',
            action='store_true',
            help='Update existing tickers with fresh data'
        )

    def handle(self, *args, **options):
        limit = options.get('limit')
        update = options.get('update')
        
        self.stdout.write(self.style.SUCCESS('Loading tickers from CSV...'))
        
        # Load tickers from CSV
        tickers_list = load_tickers_from_csv()
        
        if not tickers_list:
            self.stdout.write(self.style.ERROR('No tickers found in CSV files!'))
            return
        
        self.stdout.write(f'Found {len(tickers_list)} tickers in CSV files')
        
        if limit:
            tickers_list = tickers_list[:limit]
            self.stdout.write(f'Processing first {limit} tickers...')
        
        created_count = 0
        updated_count = 0
        error_count = 0
        
        for i, ticker_data in enumerate(tickers_list, 1):
            symbol = ticker_data['symbol']
            
            try:
                # Check if ticker exists
                ticker_obj, created = StockTicker.objects.get_or_create(
                    symbol=symbol,
                    defaults={
                        'name': ticker_data['name'],
                        'sector': ticker_data.get('sector', 'N/A'),
                        'industry': ticker_data.get('industry', 'N/A'),
                    }
                )
                
                if created:
                    created_count += 1
                    self.stdout.write(
                        self.style.SUCCESS(f'[{i}/{len(tickers_list)}] Created: {symbol}')
                    )
                elif update:
                    # Update existing ticker
                    ticker_obj.name = ticker_data['name']
                    ticker_obj.sector = ticker_data.get('sector', 'N/A')
                    ticker_obj.industry = ticker_data.get('industry', 'N/A')
                    ticker_obj.save()
                    updated_count += 1
                    self.stdout.write(
                        self.style.WARNING(f'[{i}/{len(tickers_list)}] Updated: {symbol}')
                    )
                else:
                    self.stdout.write(f'[{i}/{len(tickers_list)}] Exists: {symbol}')
                
                # Optionally fetch market cap from yfinance (slower but more accurate)
                if created or update:
                    try:
                        stock = yf.Ticker(symbol)
                        info = stock.info
                        ticker_obj.market_cap = info.get('marketCap', 0)
                        ticker_obj.save()
                    except:
                        pass  # Skip if API call fails
                        
            except Exception as e:
                error_count += 1
                self.stdout.write(
                    self.style.ERROR(f'[{i}/{len(tickers_list)}] Error with {symbol}: {str(e)}')
                )
        
        # Summary
        self.stdout.write(self.style.SUCCESS('\n' + '='*50))
        self.stdout.write(self.style.SUCCESS('SUMMARY:'))
        self.stdout.write(self.style.SUCCESS(f'Created: {created_count}'))
        self.stdout.write(self.style.SUCCESS(f'Updated: {updated_count}'))
        self.stdout.write(self.style.ERROR(f'Errors: {error_count}'))
        self.stdout.write(self.style.SUCCESS('='*50))
        self.stdout.write(self.style.SUCCESS('\nTicker loading completed!'))