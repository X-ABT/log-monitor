@echo off
cd /d "C:\Users\53636\Desktop\应聘项目\log-monitor"
set PYTHON=C:\Users\53636\AppData\Local\Programs\Python\Python312\python.exe

echo Starting Log Monitor...
start "LogGenerator" cmd /k "%PYTHON% log_generator.py"
timeout /t 1 >nul
start "Monitor" cmd /k "%PYTHON% monitor.py --threshold 3 --window 10 --accum-threshold 50"
timeout /t 1 >nul
start "Dashboard" cmd /k "%PYTHON% dashboard.py"

echo.
echo All three services started!
echo Open http://localhost:8080 in your browser.
echo.
pause
