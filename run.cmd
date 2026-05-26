@echo off
REM 務必在 3B217063q3 目錄執行，避免連到上層錯誤的 tasks.db
cd /d "%~dp0"
if not exist tasks.db (
    echo [錯誤] 找不到 tasks.db，請確認目前目錄為 3B217063q3
    pause
    exit /b 1
)
if exist env\Scripts\activate.bat (
    call env\Scripts\activate.bat
)
set FLASK_APP=app.py
set FLASK_RUN_HOST=0.0.0.0
set FLASK_RUN_PORT=80
flask run
