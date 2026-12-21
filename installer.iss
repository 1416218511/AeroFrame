; AeroFrame 航帧 安装程序脚本 (Inno Setup 7)
; 目录版产物位于 dist\AeroFrame 航帧\, 由本脚本打包为安装包

#define MyAppName "AeroFrame 航帧"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "醉清风影视制作"
#define MyAppExeName "AeroFrame 航帧.exe"

[Setup]
; 固定 AppId, 保证升级/卸载识别为同一程序
AppId={{A92AE76A-C4DF-4A2A-BE03-58623A394A46}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
DisableDirPage=no
OutputDir=installer_output
OutputBaseFilename=AeroFrame航帧_安装包_1.0.0
SetupIconFile=app.ico
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=admin
PrivilegesRequiredOverridesAllowed=dialog
UninstallDisplayIcon={app}\{#MyAppExeName}
UninstallDisplayName={#MyAppName}
CloseApplications=yes

[Languages]
Name: "chinesesimplified"; MessagesFile: "compiler:Languages\ChineseSimplified.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "在桌面创建快捷方式"; GroupDescription: "快捷方式:"

[Files]
Source: "dist\AeroFrame 航帧\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{commondesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "安装后启动 {#MyAppName}"; Flags: nowait postinstall skipifsilent
