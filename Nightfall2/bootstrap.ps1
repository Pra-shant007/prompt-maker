$env:PSModulePath = "$PSHOME\Modules;$env:PSModulePath"
$ErrorActionPreference = 'Stop'
if ($env:PROCESSOR_ARCHITECTURE -ne 'AMD64') { throw 'Use Windows x64.' }
$store = Join-Path (Split-Path $PSScriptRoot) '.nightfall'
$python = Join-Path $store 'python'
$zip = Join-Path $store 'python.zip'
New-Item -ItemType Directory -Force -Path $store | Out-Null
function Receive-File($url, $destination) {
    & "$env:SystemRoot\System32\curl.exe" -fSL --proto '=https' --retry 3 --connect-timeout 30 -o $destination $url
    if ($LASTEXITCODE) { throw "Download failed for $url" }
}
if (!(Test-Path "$env:SystemRoot\System32\msvcp140.dll") -or !(Test-Path "$env:SystemRoot\System32\vcruntime140_1.dll")) {
    $vc = Join-Path $store 'vc_redist.x64.exe'
    Receive-File 'https://aka.ms/vs/17/release/vc_redist.x64.exe' $vc
    $sig = Get-AuthenticodeSignature -LiteralPath $vc
    if ($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'CN=Microsoft Corporation,') { throw 'Microsoft signature check failed.' }
    $result = Start-Process -FilePath $vc -ArgumentList '/install /passive /norestart' -Wait -PassThru -WindowStyle Hidden
    if ($result.ExitCode -eq 3010) { throw 'Restart Windows and run INSTALL.cmd again.' }
    if ($result.ExitCode -ne 0) { throw "VC++ runtime install failed ($($result.ExitCode))." }
}
Write-Host 'Preparing private Python 3.12 runtime...'
$hash = '4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3'
if (!(Test-Path -LiteralPath $zip) -or (Get-FileHash -LiteralPath $zip).Hash -ne $hash) {
    Receive-File 'https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip' $zip
}
if ((Get-FileHash -LiteralPath $zip).Hash -ne $hash) { throw 'Python checksum mismatch.' }
Expand-Archive -LiteralPath $zip -DestinationPath $python -Force
Set-Content -LiteralPath "$python\python312._pth" -Encoding Ascii -Value @('python312.zip','.','packages','..\..\Nightfall2')
& "$python\python.exe" -B -X utf8 -u "$PSScriptRoot\install.py"
exit $LASTEXITCODE
