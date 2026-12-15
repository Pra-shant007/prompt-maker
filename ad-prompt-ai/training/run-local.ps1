param([int]$Epochs = 2, [int]$MaxTokens = 1200)
$ErrorActionPreference = 'Stop'
$py = 'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1130-87-0_26.1130.87.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe'
if (-not (Test-Path -LiteralPath $py)) { $py = (Get-Command python.exe).Source }
$t = $PSScriptRoot
$deps = Join-Path $t 'deps'
$wheels = Join-Path $t 'wheels'
$ready = Join-Path $t 'deps-ready.txt'
if (-not (Test-Path -LiteralPath $ready)) {
    $torch = Join-Path $t 'torch-2.7.1+cu126-cp312-cp312-win_amd64.whl'
    if (-not (Test-Path -LiteralPath $torch)) { $torch = Join-Path 'D:\Ad-Prompt-Studio-Cache' (Split-Path $torch -Leaf) }
    if (-not (Test-Path -LiteralPath (Join-Path $deps 'torch/__init__.py'))) {
        & $py -m pip --disable-pip-version-check install --no-index --no-deps --target $deps $torch *> (Join-Path $t 'offline-torch.log')
        if ($LASTEXITCODE -ne 0) { Get-Content -LiteralPath (Join-Path $t 'offline-torch.log') -Tail 15; throw 'Could not unpack PyTorch' }
    }
    if (-not (Get-ChildItem -LiteralPath $wheels -Filter 'mpmath-1.3.0-*.whl')) {
        Push-Location $t
        try {
            & $py -c "import runpy; runpy.run_path('fetch-wheels.py')['stage']('mpmath','1.3.0')" *> (Join-Path $t 'mpmath-stage.log')
            if ($LASTEXITCODE -ne 0) { Get-Content -LiteralPath (Join-Path $t 'mpmath-stage.log') -Tail 12; throw 'Could not stage compatible mpmath' }
        } finally { Pop-Location }
    }
    for ($j=0; $j -lt 170; $j++) {
        $pack = @(Get-ChildItem -LiteralPath $wheels -Filter '*.whl' | Where-Object Name -notmatch '^mpmath-1.4' | Select-Object -ExpandProperty FullName)
        if ($pack.Count -ge 29) { break }
        Start-Sleep -Seconds 2
    }
    if ($pack.Count -lt 29) { Get-Content -LiteralPath (Join-Path $t 'wheel-stage.log') -Tail 15; throw 'Some required wheels are missing' }
    & $py -m pip --disable-pip-version-check install --no-index --no-deps --target $deps @pack *> (Join-Path $t 'offline-ml.log')
    if ($LASTEXITCODE -ne 0) { Get-Content -LiteralPath (Join-Path $t 'offline-ml.log') -Tail 15; throw 'Could not install training libraries' }
    $env:PYTHONPATH = $deps
    & $py -c "import torch,peft,bitsandbytes,gguf; assert torch.cuda.is_available(); print(torch.__version__,torch.cuda.get_device_name(0))"
    if ($LASTEXITCODE -ne 0) { throw 'Training runtime check failed' }
    Set-Content -LiteralPath $ready -Value 'CUDA training runtime verified' -Encoding ascii
}
$output = Join-Path $t ('run-' + (Get-Date -Format 'yyyyMMddHHmmss'))
New-Item -ItemType Directory -Path $output -ErrorAction Stop | Out-Null
$log = Join-Path $output 'train.log'
Write-Host "Training log at $log"
& $py -u (Join-Path $t 'train.py') --epochs $Epochs --max-tokens $MaxTokens --output $output *> $log
if ($LASTEXITCODE -ne 0) { Get-Content -LiteralPath $log -Tail 26; throw 'Local training run needs attention' }
Get-Content -LiteralPath (Join-Path $output 'metrics.json')
