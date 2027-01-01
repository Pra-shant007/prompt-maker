param([switch]$CheckOnly)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot
$engine=Join-Path $root 'Nightfall4'
$bundle=Join-Path $PSScriptRoot 'Kissa-Studio-5.2.mcpb'
foreach($file in @($bundle,"$engine\app\bootstrap.ps1","$engine\app\studio.py","$root\Nightfall41\app\studio.py")){
 if(!(Test-Path -LiteralPath $file -PathType Leaf)){throw "Missing $file. Extract the complete KISSA ZIP."}
}
function Test-KissaRuntime {
 $runtime=Join-Path $engine '.nightfall'
 try {
  $cfg=Get-Content -LiteralPath "$runtime\ready.json" -Raw | ConvertFrom-Json
  foreach($file in @('python\python.exe',($cfg.engine+'\llama-server.exe'),$cfg.writer,$cfg.review,$cfg.projector)){
   if(!$file){return $false}
   if(![IO.Path]::IsPathRooted($file)){$file=Join-Path $runtime $file}
   if(!(Test-Path -LiteralPath $file -PathType Leaf)){return $false}
  }
  return $true
 }catch{return $false}
}
$ready=Test-KissaRuntime
if($CheckOnly){Write-Host "Files present. Runtime ready = $ready";exit 0}
if(!$ready){
 Write-Host 'Preparing the local runtime and models. Allow 15 GB free and about 9-10 GB of downloads.'
 & "$PSHOME\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File "$engine\app\bootstrap.ps1"
 if($LASTEXITCODE -ne 0 -or !(Test-KissaRuntime)){throw 'Engine setup failed. For GPU loading errors run Nightfall4\INSTALL-CPU.cmd first.'}
}
Write-Host 'KISSA engine ready. In Claude, approve the extension and select this installation folder:'
Write-Host $root -ForegroundColor Cyan
Write-Host 'If Claude does not open, use Settings > Desktop app > Extensions > Manage > Advanced settings > Install Extension.'
Write-Host $bundle
Write-Host 'Then ask Claude to call kissa_status. For offline use, open START.cmd.'
if(Test-Path 'Registry::HKEY_CLASSES_ROOT\.mcpb'){
 try {Start-Process -FilePath $bundle;exit 0}catch{Write-Host 'Please select the extension manually.'}
}
Start-Process -FilePath explorer.exe -ArgumentList ('/select,"'+$bundle+'"')
