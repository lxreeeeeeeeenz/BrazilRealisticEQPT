@echo off
chcp 65001 >nul
cd /d "%~dp0"
python BrazilRealisticEQPT.py
if errorlevel 1 (
    echo.
    echo Python não encontrado ou erro no programa. Verifique se o Python 3 está instalado.
    pause
)
