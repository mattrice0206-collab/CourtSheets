#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif

[Setup]
AppId={{8F3C2A71-5B4E-4D9A-9C1E-7A2B6D0E4F15}
AppName=CourtSheet
AppVersion={#AppVersion}
AppPublisher=Matthew Rice Productions
DefaultDirName={autopf}\CourtSheet
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=dist
OutputBaseFilename=CourtSheetSetup
SetupIconFile=assets\icon.ico
UninstallDisplayIcon={app}\CourtSheet.exe
CloseApplications=yes

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"

[Files]
Source: "dist\CourtSheet.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\CourtSheet"; Filename: "{app}\CourtSheet.exe"
Name: "{autodesktop}\CourtSheet"; Filename: "{app}\CourtSheet.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\CourtSheet.exe"; Description: "Open CourtSheet"; Flags: nowait postinstall skipifsilent
