@echo off
echo ==========================================
echo Creating Python Virtual Environment (.venv)
echo ==========================================
python -m venv .venv

echo.
echo ==========================================
echo Activating Virtual Environment
echo ==========================================
call .venv\Scripts\activate.bat

echo.
echo ==========================================
echo Installing Dependencies...
echo ==========================================
pip install --upgrade pip
pip install -r requirements.txt

echo.
echo ==========================================
echo Setup Complete!
echo To activate your environment later, run:
echo    .venv\Scripts\Activate.ps1
echo ==========================================
pause
