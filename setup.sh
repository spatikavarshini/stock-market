#!/bin/bash

# Stock Predictor Setup Script
# This script automates the setup process

echo "=================================="
echo "Stock Predictor Setup"
echo "=================================="
echo ""

# Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✓ Python 3 found"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

echo "✓ Virtual environment activated"

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo "✓ Dependencies installed"

# Check for CSV files
echo ""
echo "Checking for CSV files..."
if [ -f "Tickers.csv" ] || [ -f "new_tickers.csv" ]; then
    echo "✓ CSV files found"
else
    echo "⚠ Warning: CSV files not found in project root"
    echo "  Please place Tickers.csv and/or new_tickers.csv in the project root directory"
fi

# Create media directories
echo ""
echo "Creating media directories..."
mkdir -p media/qr_codes
echo "✓ Media directories created"

# Database setup
echo ""
echo "Setting up database..."
python manage.py makemigrations
python manage.py migrate
echo "✓ Database setup complete"

# Prompt for superuser creation
echo ""
read -p "Do you want to create a superuser for admin access? (y/n) " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python manage.py createsuperuser
fi

# Prompt for ticker loading
echo ""
if [ -f "Tickers.csv" ] || [ -f "new_tickers.csv" ]; then
    read -p "Do you want to load tickers from CSV into the database? (y/n) " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        read -p "How many tickers to load? (press Enter for all, or enter a number): " limit
        if [ -z "$limit" ]; then
            python manage.py load_tickers
        else
            python manage.py load_tickers --limit "$limit"
        fi
        echo "✓ Tickers loaded"
    fi
fi

# Done
echo ""
echo "=================================="
echo "✓ Setup Complete!"
echo "=================================="
echo ""
echo "To start the development server, run:"
echo "  python manage.py runserver"
echo ""
echo "Then visit: http://127.0.0.1:8000/"
echo ""
echo "Admin panel: http://127.0.0.1:8000/admin/"
echo ""
echo "Happy predicting! 📈"