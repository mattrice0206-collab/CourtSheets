py -m pip install pyinstaller pillow
py -m PyInstaller --onefile --windowed --name CourtSheet --icon assets/icon.ico --add-data "assets;assets" courtsheet.py
pause
