@echo off
setlocal
:: Ensure script runs in its current folder
cd /d "%~dp0"

echo ═══════════════════════════════════════════════════════════════
echo   SIGNIFY AI - AUTO-RESTART SETUP (ROBUST VERSION)
echo ═══════════════════════════════════════════════════════════════

:: Check for Administrative privileges
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [X] Buni Admin (Administrator) sifatida ishga tushiring!
    pause
    exit /b 1
)

:: NSSM location
set NSSM="C:\Users\saydi\scoop\apps\nssm\current\nssm.exe"
set PYTHON="C:\Users\saydi\OneDrive\Desktop\SignfyAi\venv\Scripts\python.exe"

echo [1/4] Xizmatni to'xtatish...
%NSSM% stop SignifyBot

echo [2/4] Asosiy dasturni sozlash (Python)...
%NSSM% set SignifyBot Application %PYTHON%

echo [3/4] Auto-restart (watchdog) buyrug'ini kiritish...
%NSSM% set SignifyBot AppParameters "watchdog_launcher.py"

echo [4/4] Xizmatni qayta ishga tushirish...
%NSSM% start SignifyBot

echo ═══════════════════════════════════════════════════════════════
echo ✅ TAYYOR! "AI Watchdog" ishga tushdi.
echo Endi har bir .py fayl o'zgarganda bot yangilanadi.
echo ═══════════════════════════════════════════════════════════════
pause
