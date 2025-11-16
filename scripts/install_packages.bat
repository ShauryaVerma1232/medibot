@echo off
echo ========================================
echo    Package Installer
echo ========================================

echo.
echo [1/2] Installing Python packages...
cd backend
python -m venv venv
call venv\Scripts\activate.bat
pip install -r requirements.txt
cd ..

echo.
echo [2/2] Installing npm packages...
cd frontend
npm install
cd ..

echo.
echo ========================================
echo Installation Complete!
echo ========================================
pause
