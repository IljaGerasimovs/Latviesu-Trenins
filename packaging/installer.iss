; Inno Setup 6:  ISCC.exe /DAppVersion=2.8.0 packaging\installer.iss   (сначала собери dist\LatviesuTrenins через PyInstaller)
#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif

[Setup]
AppId={{B5E3F6C2-6A0D-4F57-9C63-4D1A7E2B9A11}
AppName=Latviešu trenīnš
AppVersion={#AppVersion}
AppPublisher=Iļja Gerasimovs
AppCopyright=© 2026 Iļja Gerasimovs (MIT / CC BY-SA 4.0)
DefaultDirName={autopf}\LatviesuTrenins
DefaultGroupName=Latviesu trenins
DisableProgramGroupPage=yes
; Установка для текущего пользователя: не нужны права администратора. В диалоге можно выбрать «для всех».
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir=..\dist_installer
OutputBaseFilename=LatviesuTrenins-Setup-{#AppVersion}
SetupIconFile=..\assets\icon.ico
UninstallDisplayIcon={app}\LatviesuTrenins.exe
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "..\dist\LatviesuTrenins\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Latviešu treniņš"; Filename: "{app}\LatviesuTrenins.exe"
Name: "{autodesktop}\Latviešu treniņš"; Filename: "{app}\LatviesuTrenins.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\LatviesuTrenins.exe"; Description: "{cm:LaunchProgram,Latviešu treniņš}"; Flags: nowait postinstall skipifsilent

; Прогресс, база и настройки лежат в %APPDATA%\LatviesuTrenins — при удалении и обновлении программы они НЕ затрагиваются.
