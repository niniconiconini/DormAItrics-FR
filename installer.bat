@echo off
cd /d "%~dp0"
echo ============================================
echo  SPUM Dorms - Facial Station Installer
echo ============================================

echo [1/4] Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH.
    echo Please install Python 3.10 - 3.12 with "Add Python to PATH" checked.
    pause
    exit /b 1
)

echo [2/4] Creating virtual environment (venv)...
if not exist "venv" (
    python -m venv venv
)

echo [3/4] Installing dependencies (no C++ compiler needed)...
venv\Scripts\python.exe -m pip install --upgrade pip "setuptools<81" wheel
venv\Scripts\python.exe -m pip install flask requests opencv-python numpy dlib-bin Pillow Click
venv\Scripts\python.exe -m pip install face_recognition --no-deps
venv\Scripts\python.exe -m pip install face_recognition_models

echo [4/4] Adding auto-start shortcut to Windows Startup...
set "STARTUP_DIR=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup"
powershell -NoProfile -Command "$s=(New-Object -COM WScript.Shell).CreateShortcut('%STARTUP_DIR%\SPUM_Facial_Agent.lnk'); $s.TargetPath='%~dp0start_station.bat'; $s.WorkingDirectory='%~dp0'; $s.WindowStyle=7; $s.Save()"

echo.
echo ============================================
echo  Installation Complete!
echo  Starting local camera agent now...
echo ============================================
start "" "%~dp0start_fr.bat"
pause
