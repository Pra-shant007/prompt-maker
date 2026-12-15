param([string]$Python='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1130-87-0_26.1130.87.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe')
$ErrorActionPreference='Stop'
$dest='D:Ad-Prompt-Studio-V5'
$dir=Join-Path $dest 'training-01'
New-Item -ItemType Directory -Force -Path $dir | Out-Null
$lock=[IO.File]::Open((Join-Path $dir 'worker.lock'),'OpenOrCreate','ReadWrite','None')
try {
    $PID | Set-Content -LiteralPath (Join-Path $dir 'supervisor.pid')
    $log=Join-Path $dir 'training.log'
    while (-not (Test-Path -LiteralPath (Join-Path $dir 'results.json'))) {
        if (Test-Path -LiteralPath (Join-Path $PSScriptRoot 'STOP')) { break }
        & $Python -B -u (Join-Path $PSScriptRoot 'fit.py') $dest *>> $log
        $rc=$LASTEXITCODE
        if ($rc -eq 0) {break}
        if ($rc -ne 75) {throw "Training stopped with exit $rc. See $log"}
        Start-Sleep -Seconds 45
    }
} finally { $lock.Dispose() }
