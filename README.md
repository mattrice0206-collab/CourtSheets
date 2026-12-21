<img src="assets/banner.png" alt="CourtSheet" width="100%">

<p align="center">A live basketball spotting sheet for broadcasters.<br><em>A Matthew Rice Productions Product</em></p>

## Requirements
- Windows
- **CourtStats** (A Matthew Rice Productions Product). CourtSheet gets its rosters, substitutions and stats from the CourtStats `live.json` game file, so it needs CourtStats to run a live game.

## Features
- Both teams side by side, sorted by jersey number
- Substitutions and stats update automatically from the CourtStats game file
- Class, height, name, season stats and live stats for each player
- Team colors, logos and timeouts
- Switch either team between on court and bench
- Foul count turns red at 4

## Download
**[Download the latest release](../../releases/latest)**, then get `CourtSheetSetup.exe` under **Assets**.

Windows may warn you because the app isn't signed. Click **More info**, then **Run anyway**.

## How to use
1. Run `CourtSheetSetup.exe` to install, then open CourtSheet.
2. Click **Open game file** and pick the `live.json` from CourtStats. CourtSheet remembers it.
3. Click **Home bench** or **Away bench** to see a bench. Click again to return to the court.
4. If a player has no first name in the file, click **+ first** to add it.

## Build it yourself
With Python installed on Windows:

```bat
py -m pip install pyinstaller pillow
py -m PyInstaller --onefile --windowed --name CourtSheet --icon assets/icon.ico --add-data "assets;assets" courtsheet.py
```

The exe appears in the `dist` folder.

---
A Matthew Rice Productions Product
