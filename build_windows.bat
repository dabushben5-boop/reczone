@echo off
setlocal
cd /d "%~dp0"

echo ========================================
echo             RECZONE BUILD
echo ========================================

where py >nul 2>nul
if errorlevel 1 (
  echo Python launcher was not found. Install Python 3.11 or newer.
  pause
  exit /b 1
)

py -3 -m venv .venv
if errorlevel 1 goto :error
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
if errorlevel 1 goto :error
pip install -r requirements.txt
if errorlevel 1 goto :error

pyinstaller --noconfirm --clean --windowed --name RECZONE --collect-all imageio_ffmpeg main.py
if errorlevel 1 goto :error

echo.
echo Build complete. App folder: dist\RECZONE
echo The FFmpeg executable is bundled through imageio-ffmpeg.
pause
exit /b 0

:error
echo.
echo Build failed. Read the error above.
pause
exit /b 1
