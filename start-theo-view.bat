@echo off
title Theo View - MetaTrader 5
cd /d "%~dp0"
echo.
echo  Theo View starten...
echo.
set "PY="
rem MetaTrader5 werkt alleen met 64-bit Python 3.9 t/m 3.14. We zoeken zelf een geschikte versie (voorkeur 3.12).
for %%V in (3.12 3.13 3.11 3.14 3.10 3.9) do (
  if not defined PY (
    py -%%V-64 -c "pass" >nul 2>nul && set "PY=py -%%V-64"
  )
)
if not defined PY (
  for %%C in (python python3) do (
    if not defined PY (
      %%C -c "import sys,struct;sys.exit(0 if (3,9)<=sys.version_info[:2]<=(3,14) and struct.calcsize('P')==8 else 1)" >nul 2>nul && set "PY=%%C"
    )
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
    echo  Lukt het dan nog niet: installeer Python 3.12 (64-bit) van python.org.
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
echo  Er is geen geschikte Python gevonden op deze computer.
echo.
echo  Theo View heeft Python 3.9 t/m 3.14 nodig, in de 64-bit versie. Aanbevolen: Python 3.12.
echo  Een nieuwere versie (zoals 3.15) of een 32-bit versie werkt NIET met MetaTrader 5.
echo.
echo  1. Ga naar https://www.python.org/downloads/ en download Python 3.12 (Windows installer, 64-bit).
echo     Niet de Microsoft Store-versie gebruiken.
echo  2. Vink tijdens de installatie "Add python.exe to PATH" aan en klik op Install Now.
echo     Je mag een nieuwere Python laten staan; die wordt dan genegeerd.
echo  3. Dubbelklik daarna opnieuw op start-theo-view.bat.
echo.
pause
exit /b 1
