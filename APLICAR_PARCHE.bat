@echo off
setlocal
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
title Parche HelpMe + Autoridades
echo ============================================================
echo   HelpMe + Autoridades (SWAT, militares, helicoptero,
echo   guardia costera, cazas y tanque)  -  parche 1.1.0 a 1.2.1
echo   Mod original: keiranross  -  Parche: ver LEEME.txt
echo ============================================================
echo.
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY (
  echo [ERROR] Necesitas Python 3 instalado: https://www.python.org/downloads/
  echo Al instalarlo marca "Add Python to PATH".
  pause
  exit /b 1
)
%PY% -I "%~dp0parche\aplicar.py" "%~dp0."
echo.
pause
