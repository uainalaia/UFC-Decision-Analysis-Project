#ifndef BundleDir
  #error BundleDir is required
#endif
#ifndef OutputFolder
  #error OutputFolder is required
#endif
#ifndef VendorDir
  #error VendorDir is required
#endif

[Setup]
AppId={{AEB7301A-D282-4DA3-80D0-56D9466E10DB}
AppName=MMA Decision Lab
AppVersion=1.0.0
AppPublisher=Omar
AppPublisherURL=https://github.com/uainalaia/UFC-Decision-Analysis-Project
AppSupportURL=https://github.com/uainalaia/UFC-Decision-Analysis-Project
DefaultDirName={localappdata}\Programs\MMA Decision Lab
DefaultGroupName=MMA Decision Lab
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.19045
OutputDir={#OutputFolder}
OutputBaseFilename=MMA-Decision-Lab-1.0.0-Windows-x64-Setup
SetupIconFile={#BundleDir}\_internal\resources\desktop\app.ico
UninstallDisplayIcon={app}\MMA Decision Lab.exe
Compression=lzma2/fast
SolidCompression=yes
WizardStyle=modern
DisableProgramGroupPage=yes
CloseApplications=yes
RestartApplications=no
VersionInfoCompany=Omar
VersionInfoDescription=MMA Decision Lab Setup
VersionInfoCopyright=Created by Omar
#ifdef SignCommand
SignTool=desktop_sign
SignedUninstaller=yes
#endif

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Crear un acceso directo en el escritorio"; GroupDescription: "Accesos directos:"; Flags: checkedonce

[Files]
Source: "{#BundleDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "{#VendorDir}\MicrosoftEdgeWebview2Setup.exe"; DestDir: "{tmp}"; Flags: deleteafterinstall; Check: NeedsWebView2

[Icons]
Name: "{group}\MMA Decision Lab"; Filename: "{app}\MMA Decision Lab.exe"
Name: "{group}\Guía visual de uso (español)"; Filename: "{app}\_internal\resources\output\pdf\MMA_Decision_Lab_Guia_Visual_de_Uso.pdf"
Name: "{group}\Desinstalar MMA Decision Lab"; Filename: "{uninstallexe}"
Name: "{autodesktop}\MMA Decision Lab"; Filename: "{app}\MMA Decision Lab.exe"; Tasks: desktopicon

[Run]
Filename: "{tmp}\MicrosoftEdgeWebview2Setup.exe"; Parameters: "/silent /install"; StatusMsg: "Preparando el componente de ventana de Microsoft…"; Check: NeedsWebView2; Flags: waituntilterminated runhidden
Filename: "{app}\MMA Decision Lab.exe"; Description: "Abrir MMA Decision Lab"; Check: HasWebView2; Flags: nowait postinstall skipifsilent

[Code]
function NeedsWebView2: Boolean;
var Version: String;
begin
  Result := not (
    (RegQueryStringValue(HKLM32, 'SOFTWARE\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}', 'pv', Version) and (Version <> '') and (Version <> '0.0.0.0')) or
    (RegQueryStringValue(HKCU, 'Software\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}', 'pv', Version) and (Version <> '') and (Version <> '0.0.0.0'))
  );
end;

function HasWebView2: Boolean;
begin
  Result := not NeedsWebView2;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := '';
  if NeedsWebView2 then
    if MsgBox('Esta aplicación necesita Microsoft WebView2. El instalador descargará ese componente oficial durante la instalación; se requiere conexión a Internet. ¿Deseas continuar?', mbConfirmation, MB_YESNO) = IDNO then
      Result := 'Instalación cancelada: Microsoft WebView2 no está disponible.';
end;
