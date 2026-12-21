#define MyAppName "RECZONE"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "RECZONE"
#define MyAppExeName "RECZONE.exe"

[Setup]
AppId={{A9E4F6B2-5B38-4A5D-9C16-RECZONE10001}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\RECZONE
DefaultGroupName=RECZONE
OutputDir=installer-output
OutputBaseFilename=RECZONE-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=admin
UninstallDisplayIcon={app}\{#MyAppExeName}

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"; Flags: unchecked

[Files]
Source: "dist\RECZONE\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\RECZONE"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\RECZONE"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch RECZONE"; Flags: postinstall nowait skipifsilent
