param([switch]$Compare, [ValidatePattern('^run-[0-9]+$')][string]$RunName='run-02')
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$run = Join-Path $PSScriptRoot $RunName
$tag = if ($RunName -eq 'run-04') { 'ad-prompt-studio:qlora-v3' } elseif ($RunName -eq 'run-03') { 'ad-prompt-studio:qlora-v2' } else { 'ad-prompt-studio:qlora-v1' }
if ($RunName -eq 'run-05') { $tag = 'ad-prompt-studio:qlora-v4' }
$py = 'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1130-87-0_26.1130.87.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe'
if (-not (Test-Path -LiteralPath $py)) { $py = (Get-Command python.exe).Source }
$node = 'C:/Program Files/nodejs/node.exe'
if (-not (Test-Path -LiteralPath $node)) { $node = (Get-Command node.exe).Source }
$ollama = Join-Path $env:LOCALAPPDATA 'Programs\Ollama\ollama.exe'
if (-not (Test-Path -LiteralPath $ollama)) { $ollama = (Get-Command ollama.exe).Source }
$adapter = Join-Path $run 'ad-prompt-lora.gguf'
& $py (Join-Path $PSScriptRoot 'export-adapter.py') (Join-Path $run 'adapter') $adapter
if ($LASTEXITCODE -ne 0) { throw 'Adapter export failed' }
$stage=$run
if ($RunName -in 'run-04','run-05') {
    $stage=(New-Item -ItemType Directory -Path (Join-Path 'D:\Ad-Prompt-Studio-Cache' ('export-'+[guid]::NewGuid()))).FullName
}
$modelfile = Join-Path $stage 'Modelfile'
& $py (Join-Path $PSScriptRoot 'merge.py') $run $stage
if ($LASTEXITCODE -ne 0) { throw 'Adapter merge failed' }
$env:OLLAMA_HOST = '127.0.0.1:11439'
$env:OLLAMA_MODELS = Join-Path $root 'models'
if ($RunName -eq 'run-05') {
    $env:OLLAMA_HOST='127.0.0.1:11440'
    $env:OLLAMA_MODELS='D:\Ad-Prompt-Studio-Models'
    New-Item -ItemType Directory -Force -Path $env:OLLAMA_MODELS | Out-Null
}
$url='http://'+$env:OLLAMA_HOST
$env:OLLAMA_NO_CLOUD = '1'
$owned = $null
try {
    try { Invoke-RestMethod "$url/api/version" -TimeoutSec 2 | Out-Null }
    catch {
        $owned = Start-Process -FilePath $ollama -ArgumentList 'serve' -PassThru -WindowStyle Hidden `
            -RedirectStandardOutput (Join-Path $run 'register-ollama-out.log') `
            -RedirectStandardError (Join-Path $run 'register-ollama-error.log')
    }
    $baseReady = $false
    for ($i=0; $i -lt 20 -and -not $baseReady; $i++) {
        try {
            $tags=Invoke-RestMethod "$url/api/tags" -TimeoutSec 2
            $baseReady = ($RunName -eq 'run-05') -or ('qwen3:4b' -in $tags.models.name)
        } catch {}
        if (-not $baseReady) { Start-Sleep -Milliseconds 500 }
    }
    if (-not $baseReady) { throw 'The matching base model is unavailable' }
    & $ollama create $tag -f $modelfile *> (Join-Path $run 'register.log')
    if ($LASTEXITCODE -ne 0) { Get-Content -LiteralPath (Join-Path $run 'register.log') -Tail 12; throw 'Ollama registration failed' }
    & $ollama list
    if ($RunName -in 'run-03','run-04','run-05') {
        $tempExport = Join-Path $stage 'merged.gguf'
        $hash = (Get-FileHash -LiteralPath $tempExport -Algorithm SHA256).Hash
        $installed = Join-Path $env:OLLAMA_MODELS ('blobs/sha256-' + $hash.ToLowerInvariant())
        if ((Test-Path -LiteralPath $installed) -and ((Get-FileHash -LiteralPath $installed).Hash -eq $hash)) {
            Remove-Item -LiteralPath $tempExport
            Write-Host 'Verified the installed copy and cleared the temporary GGUF.'
        }
    }
    if ($Compare) {
        if ($RunName -eq 'run-05') {
            $env:AD_PROMPT_MODEL=$tag
            & $node (Join-Path $PSScriptRoot 'check-original.mjs')
        } elseif ($RunName -eq 'run-04') {
            $env:AD_PROMPT_MODEL=$tag
            & $node (Join-Path $PSScriptRoot 'check-craft.mjs')
        } elseif ($RunName -eq 'run-03') {
            $env:AD_PROMPT_MODEL=$tag
            & $node (Join-Path $PSScriptRoot 'check-director.mjs')
        } else {
            & $node (Join-Path $PSScriptRoot 'compare.mjs') $tag (Join-Path $run 'comparison.json')
        }
        if ($LASTEXITCODE -ne 0) { throw 'Model comparison needs attention' }
    }
} finally {
    if ($owned -and -not $owned.HasExited) { Stop-Process -Id $owned.Id -ErrorAction SilentlyContinue }
}
