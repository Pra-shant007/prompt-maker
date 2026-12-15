$ErrorActionPreference='Stop'
$dir='D:\Ad-Prompt-Studio-V5\training-01'
$stateFile=Join-Path $PSScriptRoot 'training-01-status.json'
$resultsFile=Join-Path $dir 'results.json'
while ($true) {
    $status=Get-Content -Raw -LiteralPath $stateFile | ConvertFrom-Json
    $supervisor=Get-Content -LiteralPath (Join-Path $dir 'supervisor.pid')
    $proc=Get-Process -Id ([int]$supervisor) -ErrorAction SilentlyContinue
    Clear-Host
    Write-Host 'AD PROMPT STUDIO   /   V5 training' -ForegroundColor Cyan
    Write-Host 'Qwen3 4B   |   47,185,920 trainable parameters   |   rank 64'
    Write-Host 'V4 remains the active desktop version.'
    Write-Host
    if(Test-Path -LiteralPath $resultsFile) {
        $r=Get-Content -Raw -LiteralPath $resultsFile | ConvertFrom-Json
        Write-Host 'Completed. Saved for review.' -ForegroundColor Green
        $r.validation | Select-Object stage, @{n='Loss';e={[math]::Round($_.loss,4)}}, correct_pairs, pairs | Format-Table
        Write-Host ('Selected checkpoint   '+$r.selected_path)
        Write-Host ('Final test loss   '+[math]::Round($r.test.loss,4))
        Write-Host ('Preferred shot wins   '+$r.test.correct_pairs+' / '+$r.test.pairs)
        Write-Host 'These checks do not measure creative quality.'
        break
    }
    if(-not $proc -or $proc.ProcessName -notin @('pwsh','powershell')) {
        Write-Host 'The job is inactive. Last messages appear below.' -ForegroundColor Yellow
        Get-Content -LiteralPath (Join-Path $dir 'training.log') -Tail 8
        break
    }
    Write-Host ('State   '+$status.state+'   '+$status.phase+'   '+$status.reason)
    if ($status.total) {
        Write-Host ('Completed   '+$status.completed+' / '+$status.total+' in this phase')
        Write-Host ('Peak PyTorch allocation   '+$status.peak_GiB+' GiB')
    }
    Write-Host ('Last update   '+$status.updated)
    Write-Host
    Write-Host '127 examples x 2 epochs, then 18 preference pairs.'
    Write-Host 'Updates appear in batches. Closing this window leaves training alone.'
    Start-Sleep -Seconds 5
}
Read-Host 'Press Enter to close' | Out-Null
