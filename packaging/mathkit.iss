; Inno-Setup-Skript: dist\Mathkit (PyInstaller onedir) -> Mathkit-Setup.exe
;   iscc packaging\mathkit.iss
; Installiert pro Benutzer, ohne Admin-Rechte.

#define AppVersion GetEnv("MATHKIT_VERSION")
#if AppVersion == ""
  #define AppVersion "0.1.0"
#endif

[Setup]
AppId={{6C1E2B6A-3F0B-4C1D-9C55-6E0B2E7A9A41}
AppName=Mathkit
AppVersion={#AppVersion}
AppPublisher=Ennio Arnold
DefaultDirName={localappdata}\Programs\Mathkit
DefaultGroupName=Mathkit
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=..
OutputBaseFilename=Mathkit-Setup
SetupIconFile=..\mathkit\assets\icon.ico
UninstallDisplayIcon={app}\Mathkit.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\Mathkit.exe

[Languages]
Name: "german"; MessagesFile: "compiler:Languages\German.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\dist\Mathkit\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Mathkit"; Filename: "{app}\Mathkit.exe"
Name: "{autodesktop}\Mathkit"; Filename: "{app}\Mathkit.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\Mathkit.exe"; Description: "{cm:LaunchProgram,Mathkit}"; Flags: nowait postinstall skipifsilent
