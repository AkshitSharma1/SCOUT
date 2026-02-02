@echo off

echo ======================================
echo    Scout - Domain Reconnaissance Tool
echo ======================================
echo.

echo [~] Checking Python installation...

python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [!] Python is not installed or not in PATH
    echo     Please install Python 3.6+ from https://www.python.org/downloads/
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYVER=%%i
echo [+] Found Python %PYVER%

echo [~] Checking pip installation...

pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [!] pip is not installed
    echo     Try: python -m ensurepip --upgrade
    pause
    exit /b 1
)

echo [+] pip found

echo.
echo [~] Installing Python dependencies...

pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo [!] Failed to install dependencies
    pause
    exit /b 1
)

echo [+] Dependencies installed successfully

echo.
echo [~] Creating scout.bat wrapper...

echo @echo off > scout.bat
echo python "%~dp0scout.py" %%* >> scout.bat

echo [+] Created scout.bat

echo.
echo ======================================
echo    Installation Complete!
echo ======================================
echo.
echo To use Scout from anywhere, add this folder to your PATH:
echo    %cd%
echo.
echo Or run directly with:
echo    python scout.py --help
echo    scout.bat -f domains.txt -l
echo.

pause
