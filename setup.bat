@echo off
echo ==================================
echo Stock Predictor Setup (Windows)
echo ==================================
echo.

REM Check Python installation
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from python.org
    pause
    exit /b 1
)
echo [OK] Python found

REM Create virtual environment
echo.
echo Creating virtual environment...
python -m venv venv
echo [OK] Virtual environment created

REM Activate virtual environment
echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo [OK] Virtual environment activated

REM Upgrade pip
echo.
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo.
echo Installing dependencies...
pip install -r requirements.txt
echo [OK] Dependencies installed

REM Check for CSV files
echo.
echo Checking for CSV files...
if exist "Tickers.csv" (
    echo [OK] Tickers.csv found
) else if exist "new_tickers.csv" (
    echo [OK] new_tickers.csv found
) else (
    echo [WARNING] CSV files not found
    echo Please place Tickers.csv and/or new_tickers.csv in the project root
)

REM Create media directories
echo.
echo Creating media directories...
if not exist "media\qr_codes" mkdir media\qr_codes
echo [OK] Media directories created

REM Database setup
echo.
echo Setting up database...
python manage.py makemigrations
python manage.py migrate
echo [OK] Database setup complete

REM Prompt for superuser
echo.
set /p create_superuser="Create superuser for admin access? (y/n): "
if /i "%create_superuser%"=="y" (
    python manage.py createsuperuser
)

REM Prompt for ticker loading
echo.
if exist "Tickers.csv" (
    set /p load_tickers="Load tickers from CSV into database? (y/n): "
    if /i "%load_tickers%"=="y" (
        set /p limit="How many tickers to load? (press Enter for all): "
        if "%limit%"=="" (
            python manage.py load_tickers
        ) else (
            python manage.py load_tickers --limit %limit%
        )
        echo [OK] Tickers loaded
    )
)

REM Done
echo.
echo ==================================
echo [OK] Setup Complete!
echo ==================================
echo.
echo To start the development server, run:
echo   python manage.py runserver
echo.
echo Then visit: http://127.0.0.1:8000/
echo.
echo Admin panel: http://127.0.0.1:8000/admin/
echo.
echo Happy predicting! 📈
echo.
pause