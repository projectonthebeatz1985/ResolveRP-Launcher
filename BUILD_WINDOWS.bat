@echo off
setlocal
py -m pip install -r requirements.txt
py -m PyInstaller --noconfirm --clean --windowed --name "Resolve RP Launcher" --add-data "assets;assets" launcher.py
echo.
echo Build finished. Your application is in the dist folder.
pause
