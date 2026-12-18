@echo off
chcp 65001 >nul
cd /d "%~dp0"
where python >nul 2>nul || (
    echo Python не знайдено. Встанови його з https://www.python.org/downloads/ ^(познач "Add python.exe to PATH"^)
    pause
    exit /b
)
start "" cmd /c "timeout /t 2 >nul & start http://127.0.0.1:8000"
python server.py
pause
