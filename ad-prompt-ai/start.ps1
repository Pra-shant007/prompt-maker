param([switch]$Check)

$ErrorActionPreference = 'Stop'
$env:OLLAMA_HOST = '127.0.0.1:11439'
$env:OLLAMA_MODELS = Join-Path $PSScriptRoot 'models'
$env:OLLAMA_NO_CLOUD = '1'
$modelSelection = Join-Path $PSScriptRoot 'active-model.txt'
if (-not $env:AD_PROMPT_MODEL -and (Test-Path -LiteralPath $modelSelection)) {
    $env:AD_PROMPT_MODEL = (Get-Content -LiteralPath $modelSelection -Raw).Trim()
}
if ($env:AD_PROMPT_MODEL -eq 'ad-prompt-studio:qlora-v4') {
    $env:OLLAMA_HOST='127.0.0.1:11440'
    $env:OLLAMA_MODELS='D:\Ad-Prompt-Studio-Models'
}
$engineUrl='http://'+$env:OLLAMA_HOST
$ollamaExe = Join-Path $env:LOCALAPPDATA 'Programs\Ollama\ollama.exe'
if (-not (Test-Path -LiteralPath $ollamaExe)) { $ollamaExe = (Get-Command ollama.exe).Source }
$nodeExe = 'C:\Program Files\nodejs\node.exe'
if (-not (Test-Path -LiteralPath $nodeExe)) { $nodeExe = (Get-Command node.exe).Source }
$env:AD_PROMPT_NODE = $nodeExe
$engineProcess = $null

function Read-LocalJson($address) {
    try { Invoke-RestMethod -Uri $address -TimeoutSec 2 } catch { $null }
}

$firstWindow = $false
$launchLock = [System.Threading.Mutex]::new($true, 'Local\AdPromptStudioPersonal', [ref]$firstWindow)
if (-not $firstWindow) {
    $launchLock.Dispose()
    Write-Host 'Ad Prompt Studio is already open.'
    exit
}

try {
    if (-not (Read-LocalJson "$engineUrl/api/version")) {
        $engineProcess = Start-Process -FilePath $ollamaExe -ArgumentList 'serve' -PassThru -WindowStyle Hidden `
            -RedirectStandardOutput (Join-Path $PSScriptRoot 'ollama-out.log') `
            -RedirectStandardError (Join-Path $PSScriptRoot 'ollama-error.log')
    }
    $modelName = if ($env:AD_PROMPT_MODEL) { $env:AD_PROMPT_MODEL } else { 'qwen3:4b' }
    $tags = $null
    for ($attempt=0; $attempt -lt 20 -and -not $tags; $attempt++) {
        $tags = Read-LocalJson "$engineUrl/api/tags"
        if (-not $tags) { Start-Sleep -Milliseconds 500 }
    }
    if (-not $tags) { throw 'Ollama did not start. Check ollama-error.log.' }
    if ($modelName -notin $tags.models.name) {
        throw "Model $modelName is missing from the project models folder."
    }
    & (Join-Path $PSScriptRoot 'desktop.ps1') -Check:$Check
}
finally {
    if ($engineProcess -and -not $engineProcess.HasExited) {
        Stop-Process -Id $engineProcess.Id -ErrorAction SilentlyContinue
    }
    $launchLock.ReleaseMutex()
    $launchLock.Dispose()
}
