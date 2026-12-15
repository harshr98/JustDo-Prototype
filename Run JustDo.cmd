@echo off
title JustDo
cd /d "%~dp0"

where python >nul 2>&1
if errorlevel 1 (
  echo Python 3.10 or newer is required to run JustDo.
  echo Install it from https://www.python.org/downloads/ and tick
  echo "Add python.exe to PATH", then run this file again.
  pause
  exit /b 1
)

python -c "import flask" >nul 2>&1
if errorlevel 1 (
  echo Installing JustDo's Python requirements...
  python -m pip install -r requirements.txt
  if errorlevel 1 (
    echo.
    echo Could not install the requirements. Check the error above.
    pause
    exit /b 1
  )
)

set "JUSTDO_OPEN_BROWSER=1"
python app.py

echo.
echo JustDo has stopped. You can close this window.
pause
