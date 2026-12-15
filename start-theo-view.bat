@echo off
title Theo View - MetaTrader 5
cd /d "%~dp0"
echo.
echo  Theo View starten...
echo.
set PY=
for %%C in ("py -3" "python" "python3") do (
  if not defined PY (
    %%~C -c "import sys;sys.exit(0 if sys.version_info>=(3,9) else 1)" >nul 2>nul
    if not errorlevel 1 set PY=%%~C
  )
)
if not defined PY goto nopython
%PY% -c "import MetaTrader5, tzdata" >nul 2>nul
if errorlevel 1 (
  echo  Eenmalig: benodigde onderdelen installeren, even geduld...
  %PY% -m pip install --user -r requirements.txt
  if errorlevel 1 (
    echo.
    echo  Installeren is mislukt. Controleer je internetverbinding en probeer opnieuw.
    echo  Lukt het dan nog niet: installeer Python 3.12 van python.org.
    pause
    exit /b 1
  )
)
%PY% server.py
echo.
echo  Theo View is gestopt.
pause
exit /b 0

:nopython
echo  Er is geen werkende Python gevonden op deze computer.
echo.
echo  1. Ga naar https://www.python.org/downloads/ en download Python 3.12 (Windows installer, 64-bit).
echo     Niet de Microsoft Store-versie gebruiken.
echo  2. Vink tijdens de installatie "Add python.exe to PATH" aan en klik op Install Now.
echo  3. Dubbelklik daarna opnieuw op start-theo-view.bat.
echo.
pause
exit /b 1
