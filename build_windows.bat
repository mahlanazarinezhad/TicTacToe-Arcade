@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Installing project dependencies...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if errorlevel 1 goto failed

echo Building Windows executable...
python -m PyInstaller --noconfirm --clean --onefile --windowed --name TicTacToeArcade --add-data "game-logic.py;." main.py
if errorlevel 1 goto failed

echo.
echo Build complete: dist\TicTacToeArcade.exe
pause
exit /b 0
:failed
echo.
echo Build failed. Please check the error messages above.
pause
exit /b 1
