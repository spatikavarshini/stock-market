# Quick Reference Guide

## Common Commands

### Development

```bash
# Start development server
python manage.py runserver

# Run on specific port
python manage.py runserver 8080

# Run on all interfaces (accessible from other devices)
python manage.py runserver 0.0.0.0:8000
```

### Database

```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Reset database (CAREFUL - deletes all data)
python manage.py flush

# Create superuser
python manage.py createsuperuser

# Open Django shell
python manage.py shell
```

### Ticker Management

```bash
# Load all tickers from CSV
python manage.py load_tickers

# Load limited number
python manage.py load_tickers --limit 100

# Update existing tickers
python manage.py load_tickers --update

# Load and update
python manage.py load_tickers --limit 50 --update
```

### Testing

```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test stocks

# Check for issues
python manage.py check

# Collect static files (for production)
python manage.py collectstatic
```

## Project Structure Quick Map

```
stock_predictor/
│
├── manage.py                    # Django management script
├── requirements.txt             # Python dependencies
├── Tickers.csv                 # Your ticker data
├── new_tickers.csv             # Additional tickers
├── setup.sh / setup.bat        # Setup scripts
│
├── stock_predictor/            # Main project folder
│   ├── settings.py            # Django settings
│   ├── urls.py                # Main URL routing
│   └── wsgi.py                # WSGI config
│
├── stocks/                     # Main app
│   ├── models.py              # Database models
│   ├── views.py               # View logic
│   ├── urls.py                # App URLs
│   ├── utils.py               # Helper functions & ML
│   ├── admin.py               # Admin interface
│   │
│   ├── templates/             # HTML templates
│   │   ├── base.html
│   │   ├── home.html
│   │   ├── prediction.html
│   │   ├── ticker_info.html
│   │   └── prediction_history.html
│   │
│   ├── static/                # Static files
│   │   └── css/
│   │       └── style.css
│   │
│   └── management/            # Custom commands
│       └── commands/
│           └── load_tickers.py
│
├── media/                      # User uploads
│   └── qr_codes/              # Generated QR codes
│
└── db.sqlite3                 # SQLite database
```

## URLs Quick Reference

| URL | Purpose |
|-----|---------|
| `/` | Homepage with popular stocks |
| `/prediction/` | Make predictions |
| `/ticker-info/` | Browse all tickers |
| `/ticker-info/?search=AAPL` | Search tickers |
| `/prediction-history/` | View past predictions |
| `/admin/` | Admin panel |
| `/api/stock-data/?ticker=AAPL` | AJAX stock data |
| `/api/search-tickers/?q=apple` | AJAX search |

## Model Fields Quick Reference

### StockPrediction Model
- `ticker` - Stock symbol (e.g., AAPL)
- `days_ahead` - Number of days predicted
- `predicted_prices` - JSON of predictions
- `created_at` - When prediction was made
- `qr_code` - Generated QR code image

### StockTicker Model
- `symbol` - Stock ticker symbol
- `name` - Company name
- `sector` - Business sector
- `industry` - Specific industry
- `market_cap` - Market capitalization
- `last_updated` - Last update timestamp

## CSS Classes Quick Reference

### Custom Classes (in style.css)
- `.hero-section` - Homepage hero banner
- `.stock-card` - Stock display cards
- `.feature-card` - Feature highlight cards

### Bootstrap Classes Used
- `.card` - Card container
- `.btn-primary` - Primary button
- `.alert` - Alert messages
- `.table-responsive` - Responsive tables
- `.badge` - Badges for labels
- `.modal` - Modal dialogs

## Common Functions Quick Reference

### In stocks/utils.py

```python
# Load tickers from CSV files
load_tickers_from_csv()

# Fetch stock data
fetch_stock_data(ticker, period='1mo')

# Fetch real-time intraday data
fetch_realtime_data(ticker)

# Train ML model and predict
train_prediction_model(ticker, days_ahead=7)

# Generate QR code
generate_qr_code(data)

# Get popular tickers with prices
get_popular_tickers()

# Search tickers
search_tickers(query)

# Get detailed statistics
get_ticker_statistics(ticker)
```

## Django Shell Quick Commands

```python
# Open shell
python manage.py shell

# Import models
from stocks.models import StockPrediction, StockTicker

# Get all predictions
predictions = StockPrediction.objects.all()

# Get predictions for specific ticker
aapl_predictions = StockPrediction.objects.filter(ticker='AAPL')

# Get latest prediction
latest = StockPrediction.objects.latest('created_at')

# Count predictions
count = StockPrediction.objects.count()

# Get all tickers
tickers = StockTicker.objects.all()

# Search tickers
tech_stocks = StockTicker.objects.filter(sector='Technology')

# Delete old predictions (older than 30 days)
from django.utils import timezone
from datetime import timedelta
old_date = timezone.now() - timedelta(days=30)
StockPrediction.objects.filter(created_at__lt=old_date).delete()
```

## Troubleshooting Quick Fixes

### Problem: Port already in use
```bash
# Kill process on port 8000 (Linux/Mac)
lsof -ti:8000 | xargs kill -9

# Windows
netstat -ano | findstr :8000
taskkill /PID <PID_NUMBER> /F
```

### Problem: Migration conflicts
```bash
# Reset migrations (careful!)
find . -path "*/migrations/*.py" -not -name "__init__.py" -delete
find . -path "*/migrations/*.pyc" -delete
python manage.py makemigrations
python manage.py migrate
```

### Problem: Static files not loading
```bash
# Collect static files
python manage.py collectstatic --noinput

# In development, ensure DEBUG=True in settings.py
```

### Problem: CSV not loading
```bash
# Check file exists
ls -la *.csv

# Check file format
head -5 Tickers.csv

# Try loading with limit
python manage.py load_tickers --limit 5
```

## Git Quick Commands

```bash
# Initialize repository
git init

# Add all files
git add .

# Commit changes
git commit -m "Initial commit"

# Add remote
git remote add origin <your-repo-url>

# Push to remote
git push -u origin main

# Check status
git status

# View changes
git diff

# Create new branch
git checkout -b feature/new-feature
```

## Virtual Environment Quick Commands

```bash
# Create virtual environment
python -m venv venv

# Activate (Linux/Mac)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate

# Deactivate
deactivate

# Install requirements
pip install -r requirements.txt

# Update requirements
pip freeze > requirements.txt

# Show installed packages
pip list
```

## Environment Variables (.env)

Create a `.env` file for sensitive data:

```
SECRET_KEY=your-secret-key-here
DEBUG=True
DATABASE_URL=sqlite:///db.sqlite3
ALLOWED_HOSTS=localhost,127.0.0.1
```

Load in settings.py:
```python
from dotenv import load_dotenv
import os

load_dotenv()

SECRET_KEY = os.getenv('SECRET_KEY')
DEBUG = os.getenv('DEBUG', 'False') == 'True'
```

## Useful Keyboard Shortcuts (Server)

- `Ctrl+C` - Stop development server
- `Ctrl+Z` - Suspend process
- `Ctrl+D` - Exit Python shell

## Quick Checklist

Before committing:
- [ ] Run tests: `python manage.py test`
- [ ] Check for issues: `python manage.py check`
- [ ] Update requirements: `pip freeze > requirements.txt`
- [ ] Test all features manually
- [ ] Check responsive design
- [ ] Review error handling

Before deploying:
- [ ] Set `DEBUG=False`
- [ ] Change `SECRET_KEY`
- [ ] Update `ALLOWED_HOSTS`
- [ ] Set up proper database
- [ ] Configure static files
- [ ] Set up environment variables
- [ ] Test on production environment
- [ ] Set up SSL certificate
- [ ] Configure backup system

## Useful Links

- Django Admin: `http://127.0.0.1:8000/admin/`
- Main Site: `http://127.0.0.1:8000/`
- Django Docs: https://docs.djangoproject.com/
- Bootstrap Docs: https://getbootstrap.com/docs/
- Chart.js Docs: https://www.chartjs.org/docs/

## Support

For issues:
1. Check console/terminal for errors
2. Review Django error page (if DEBUG=True)
3. Check logs in terminal
4. Verify all files are in place
5. Test with simple ticker like "AAPL"

---

**Pro Tip**: Keep this file open while developing for quick reference! 📚