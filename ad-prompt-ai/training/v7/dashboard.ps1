param([switch]$Check)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName PresentationFramework
[System.Windows.Media.RenderOptions]::ProcessRenderMode='SoftwareOnly'
$dir='D:\Ad-Prompt-Studio-V7\ring-71'
$source=$PSScriptRoot
$window=[Windows.Markup.XamlReader]::Parse(@'
<Window xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation" Title="Ring Studio   /   Training monitor" Width="924" Height="680" MinWidth="670" MinHeight="490" Background="#10151D" Foreground="#F3F5FA" FontFamily="Segoe UI" WindowStartupLocation="CenterScreen">
<Viewbox Stretch="Uniform"><Canvas Width="900" Height="630"><TextBlock Canvas.Left="30" Canvas.Top="20" FontSize="15" Foreground="#6BEAC2" FontWeight="SemiBold"  Text="RING STUDIO    /    V7.1"/><TextBlock Canvas.Left="29" Canvas.Top="41" FontSize="30" Foreground="#F4F7FB" FontWeight="SemiBold"  Text="Training monitor"/><TextBlock Canvas.Left="480" Canvas.Top="22" FontSize="18" Foreground="#6BEAC2" FontWeight="SemiBold" Width="387" TextAlignment="Right" Name="status"/><TextBlock Canvas.Left="484" Canvas.Top="52" FontSize="13" Foreground="#A5B5CA" FontWeight="Normal" Width="383" TextAlignment="Right" Name="stamp"/><Border Canvas.Left="30" Canvas.Top="96" Width="840" Height="168" CornerRadius="12" Background="#1A2230"/><TextBlock Canvas.Left="52" Canvas.Top="113" FontSize="16" Foreground="#A5B5CA" FontWeight="Normal"  Text="Overall training"/><TextBlock Canvas.Left="50" Canvas.Top="134" FontSize="39" Foreground="#F4F7FB" FontWeight="SemiBold"  Name="overall"/><TextBlock Canvas.Left="265" Canvas.Top="122" FontSize="19" Foreground="#F4F7FB" FontWeight="SemiBold"  Name="epoch"/><TextBlock Canvas.Left="265" Canvas.Top="154" FontSize="14" Foreground="#A5B5CA" FontWeight="Normal"  Name="rows"/><TextBlock Canvas.Left="578" Canvas.Top="117" FontSize="14" Foreground="#A5B5CA" FontWeight="Normal" Width="266" TextAlignment="Right" Text="Estimated time left"/><TextBlock Canvas.Left="530" Canvas.Top="141" FontSize="23" Foreground="#6BEAC2" FontWeight="SemiBold" Width="314" TextAlignment="Right" Name="eta"/><Border Canvas.Left="53" Canvas.Top="201" Width="189" Height="10" CornerRadius="12" Background="#303E52"/><Border Name="part0" Canvas.Left="53" Canvas.Top="201" Height="10" CornerRadius="5" Background="#6BEAC2"/><TextBlock Canvas.Left="53" Canvas.Top="220" FontSize="13" Foreground="#A5B5CA" FontWeight="Normal"  Name="ep0"/><Border Canvas.Left="254" Canvas.Top="201" Width="189" Height="10" CornerRadius="12" Background="#303E52"/><Border Name="part1" Canvas.Left="254" Canvas.Top="201" Height="10" CornerRadius="5" Background="#6BEAC2"/><TextBlock Canvas.Left="254" Canvas.Top="220" FontSize="13" Foreground="#A5B5CA" FontWeight="Normal"  Name="ep1"/><Border Canvas.Left="455" Canvas.Top="201" Width="189" Height="10" CornerRadius="12" Background="#303E52"/><Border Name="part2" Canvas.Left="455" Canvas.Top="201" Height="10" CornerRadius="5" Background="#6BEAC2"/><TextBlock Canvas.Left="455" Canvas.Top="220" FontSize="13" Foreground="#A5B5CA" FontWeight="Normal"  Name="ep2"/><Border Canvas.Left="656" Canvas.Top="201" Width="189" Height="10" CornerRadius="12" Background="#303E52"/><Border Name="part3" Canvas.Left="656" Canvas.Top="201" Height="10" CornerRadius="5" Background="#6BEAC2"/><TextBlock Canvas.Left="656" Canvas.Top="220" FontSize="13" Foreground="#A5B5CA" FontWeight="Normal"  Name="ep3"/><Border Canvas.Left="30" Canvas.Top="282" Width="523" Height="242" CornerRadius="12" Background="#1A2230"/><Border Canvas.Left="570" Canvas.Top="282" Width="300" Height="242" CornerRadius="12" Background="#1A2230"/><TextBlock Canvas.Left="51" Canvas.Top="299" FontSize="18" Foreground="#F4F7FB" FontWeight="SemiBold"  Text="Training loss"/><TextBlock Canvas.Left="305" Canvas.Top="298" FontSize="18" Foreground="#6BEAC2" FontWeight="SemiBold" Width="222" TextAlignment="Right" Name="loss"/><TextBlock Canvas.Left="52" Canvas.Top="328" FontSize="13" Foreground="#A5B5CA" FontWeight="Normal"  Text="Average within each epoch"/><Line X1="104" X2="529" Y1="365" Y2="365" Stroke="#374252"/><TextBlock Canvas.Left="51" Canvas.Top="356" FontSize="12" Foreground="#A5B5CA" FontWeight="Normal"  Name="axis0"/><Line X1="104" X2="529" Y1="417" Y2="417" Stroke="#374252"/><TextBlock Canvas.Left="51" Canvas.Top="408" FontSize="12" Foreground="#A5B5CA" FontWeight="Normal"  Name="axis1"/><Line X1="104" X2="529" Y1="469" Y2="469" Stroke="#374252"/><TextBlock Canvas.Left="51" Canvas.Top="460" FontSize="12" Foreground="#A5B5CA" FontWeight="Normal"  Name="axis2"/><Polyline Name="curve" Stroke="#6BEAC2" StrokeThickness="2.5" StrokeLineJoin="Round"/><TextBlock Canvas.Left="104" Canvas.Top="481" FontSize="12" Foreground="#A5B5CA" FontWeight="Normal"  Text="Start"/><TextBlock Canvas.Left="291" Canvas.Top="481" FontSize="12" Foreground="#A5B5CA" FontWeight="Normal" Width="238" TextAlignment="Right" Name="step"/><TextBlock Canvas.Left="591" Canvas.Top="299" FontSize="18" Foreground="#F4F7FB" FontWeight="SemiBold"  Text="GPU"/><TextBlock Canvas.Left="698" Canvas.Top="298" FontSize="18" Foreground="#95ACFF" FontWeight="SemiBold" Width="150" TextAlignment="Right" Name="util"/><TextBlock Canvas.Left="591" Canvas.Top="342" FontSize="14" Foreground="#A5B5CA" FontWeight="Normal"  Text="VRAM"/><TextBlock Canvas.Left="692" Canvas.Top="342" FontSize="14" Foreground="#F4F7FB" FontWeight="SemiBold" Width="154" TextAlignment="Right" Name="memory"/><TextBlock Canvas.Left="591" Canvas.Top="374" FontSize="14" Foreground="#A5B5CA" FontWeight="Normal"  Text="Temperature"/><TextBlock Canvas.Left="692" Canvas.Top="374" FontSize="14" Foreground="#F4F7FB" FontWeight="SemiBold" Width="154" TextAlignment="Right" Name="temp"/><TextBlock Canvas.Left="591" Canvas.Top="406" FontSize="14" Foreground="#A5B5CA" FontWeight="Normal"  Text="Best epoch"/><TextBlock Canvas.Left="692" Canvas.Top="406" FontSize="14" Foreground="#F4F7FB" FontWeight="SemiBold" Width="154" TextAlignment="Right" Name="best"/><TextBlock Canvas.Left="591" Canvas.Top="438" FontSize="14" Foreground="#A5B5CA" FontWeight="Normal"  Text="Validation loss"/><TextBlock Canvas.Left="692" Canvas.Top="438" FontSize="14" Foreground="#F4F7FB" FontWeight="SemiBold" Width="154" TextAlignment="Right" Name="val"/><TextBlock Canvas.Left="591" Canvas.Top="470" FontSize="14" Foreground="#A5B5CA" FontWeight="Normal"  Text="Saved at"/><TextBlock Canvas.Left="692" Canvas.Top="470" FontSize="14" Foreground="#F4F7FB" FontWeight="SemiBold" Width="154" TextAlignment="Right" Name="ck"/><TextBlock Canvas.Left="31" Canvas.Top="545" FontSize="15" Foreground="#F4F7FB" FontWeight="Normal"  Name="foot"/><TextBlock Canvas.Left="31" Canvas.Top="585" FontSize="13" Foreground="#A5B5CA" FontWeight="Normal"  Text="Refreshes every 5 seconds    /    Closing this window leaves training running."/><Button Name="folder" Canvas.Left="691" Canvas.Top="570" Width="178" Height="38" FontSize="14" BorderThickness="0" Cursor="Hand" Background="#A8ECD9" Foreground="#112128" Content="Open checkpoints"/></Canvas></Viewbox></Window>
'@)
function Show-Value($name,$value){$window.FindName($name).Text=[string]$value}
$read={
    param($dir,$source)
    $ErrorActionPreference='Stop'
    $file=Join-Path $dir 'metrics.json'
    $m=Get-Content -LiteralPath $file -Raw | ConvertFrom-Json
    $age=((Get-Date)-(Get-Item -LiteralPath $file).LastWriteTime).TotalSeconds
    $log=Get-Content -LiteralPath (Join-Path $source 'ring-71.log')
    $values=@{}
    $times=@()
    $saved=0
    foreach($line in $log){
        if($line -like 'Resuming*'){$times=@();continue}
        if($line -match 'full checkpoint saved (\d+)'){$saved=[int]$Matches[1]}
        if($line -match '^([0-9.]+) s epoch \d+ rows \d+ /360 step (\d+) loss ([0-9.]+)'){
            $values[[int]$Matches[2]]=[double]$Matches[3]
            $times+=[double]$Matches[1]
        }
    }
    $samples=@($values.Keys | Where-Object {$_ -le $m.step} | Sort-Object | ForEach-Object {$values[$_]})
    $speed=0
    $n=[Math]::Min(10,$times.Count-1)
    if($n -gt 0){$speed=($times[-1]-$times[-1-$n])/$n}
    $live='Unknown'
    try{
        $procs=Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction Stop
        if($procs | Where-Object {$_.CommandLine -match 'fit_v71\.py.+ring-71'}){$live='Active'}
        elseif($procs | Where-Object {!$_.CommandLine}){$live='Unknown'}
        else{$live='Stopped'}
    }catch{}
    $gpu=@()
    try{
        $line=& nvidia-smi.exe --query-gpu=utilization.gpu,memory.used,memory.total,temperature.gpu --format=csv,noheader,nounits 2>$null | Select-Object -First 1
        if($line){$gpu=$line -split ',\s*'}
    }catch{}
    $reviews=0
    $results=Join-Path $dir 'review\results.json'
    if(Test-Path -LiteralPath $results){
        try{$reviews=@(Get-Content -LiteralPath $results -Raw | ConvertFrom-Json | ForEach-Object {$_}).Count}catch{}
    }
    [pscustomobject]@{m=$m;age=$age;live=$live;gpu=$gpu;series=$samples;speed=$speed;ck=$saved;reviews=$reviews}
}
function Draw-Training($data){
    $m=$data.m
    $done=$m.status -eq 'trained'
    $phase='TRAINING'
    $color='#6BEAC2'
    $foot='Ring 450    /    198.2M trainable parameters    /    ETA uses recent speed and excludes evaluation.'
    $eta='Calculating...'
    if($done){$phase='TRAINING COMPLETE';$eta='Finished';$foot="Test loss $([math]::Round($m.test_loss,4))    /    Prompt checks recorded   $($data.reviews) of 3"}
    elseif($m.status -eq 'no improvement'){$phase='NO IMPROVEMENT';$eta='Stopped'}
    elseif($data.live -eq 'Stopped'){$phase='PROCESS STOPPED';$eta='Paused';$color='#FFBA7E';$foot='Showing the last saved progress. The training process is not running.'}
    elseif($data.age -gt 300 -or $data.live -eq 'Unknown'){$phase='CHECKING ACTIVITY';$eta='Waiting';$color='#FFBA7E';$foot='Last recorded progress shown. The trainer has not been confirmed active.'}
    elseif($m.rows -eq $m.train){$phase='EVALUATING';$eta='Checking loss'}
    elseif($data.speed -gt 0){
        $mins=[math]::Ceiling($data.speed*(360-$m.step)/60)
        $eta='~ '+[math]::Floor($mins/60)+'h '+($mins%60)+'m'
    }
    Show-Value status $phase
    $window.FindName('status').Foreground=$color
    Show-Value stamp ("Checked "+(Get-Date -Format 'HH:mm:ss')+"    /    Last write "+[int]$data.age+"s ago")
    $pct=if($done){100}else{[math]::Round(100*$m.step/360,1)}
    Show-Value overall "$pct%"
    $window.Title="Ring Studio   /   V7.1   /   $pct%   /   $phase   /   "+(Get-Date -Format 'HH:mm:ss')
    Show-Value epoch "Epoch $($m.epoch) of 4"
    Show-Value rows "$($m.rows) / $($m.train) examples"
    Show-Value eta $eta
    for($i=0;$i -lt 4;$i++){
        $fraction=[math]::Max(0.0,[math]::Min(1.0,($m.step-90*$i)/90.0))
        $window.FindName("part$i").Width=189*$fraction
        Show-Value "ep$i" ("Epoch "+($i+1)+"     "+[math]::Round(100*$fraction)+"%")
    }
    $y=$data.series
    if($y.Count){
        Show-Value loss ('{0:F4}' -f $y[-1])
        $max=[math]::Ceiling(($y | Measure-Object -Maximum).Maximum*10)/10
        $pts=New-Object Windows.Media.PointCollection
        for($i=0;$i -lt $y.Count;$i++){
            $pts.Add([Windows.Point]::new((104+425*$i/[math]::Max(1,($y.Count-1))),(469-104*$y[$i]/$max)))
        }
        $window.FindName('curve').Points=$pts
        for($i=0;$i -lt 3;$i++){Show-Value "axis$i" ('{0:F2}' -f ($max*(2-$i)/2))}
    }
    Show-Value step "Step $($m.step) / 360"
    $g=$data.gpu
    if($g.Count -eq 4){
        Show-Value util "$($g[0])%"
        Show-Value memory ('{0:F1} / {1:F1} GiB' -f ([double]$g[1]/1024),([double]$g[2]/1024))
        Show-Value temp "$($g[3]) C"
    }else{foreach($field in 'util','memory','temp'){Show-Value $field '--'}}
    Show-Value best $m.best
    if($m.best){Show-Value val ('{0:F4}' -f $m.epochs[$m.best-1].validation)}
    Show-Value ck "Step $($data.ck)"
    Show-Value foot $foot
}
$window.FindName('folder').Add_Click({Start-Process explorer.exe -ArgumentList $dir})
if($Check){
    $snapshot=& $read $dir $source
    Draw-Training $snapshot
    foreach($field in 'status','overall','epoch','rows','eta','util','memory','loss','val','ck'){Write-Output ($field+' '+$window.FindName($field).Text)}
    exit
}
Show-Value status 'READING TRAINING DATA'
$timer=New-Object Windows.Threading.DispatcherTimer
$timer.Interval=[TimeSpan]::FromMilliseconds(400)
$script:next=Get-Date
$script:pending=$null
$timer.Add_Tick({
    if($script:pending){
        if(!$script:pending.IsCompleted){return}
        try{
            $payload=$script:worker.EndInvoke($script:pending)
            if(!$payload.Count){throw 'Missing status'}
            Draw-Training $payload[0]
        }catch{Show-Value status 'WAITING FOR DATA'; Show-Value foot 'Cannot refresh metrics. Retrying automatically.'}
        finally{$script:worker.Dispose();$script:pending=$null;$script:next=(Get-Date).AddSeconds(5)}
    }
    if((Get-Date) -ge $script:next){
        $script:worker=[powershell]::Create()
        [void]$script:worker.AddScript($read.ToString()).AddArgument($dir).AddArgument($source)
        $script:pending=$script:worker.BeginInvoke()
    }
})
$timer.Start()
[void]$window.ShowDialog()
$timer.Stop()
if($script:worker){$script:worker.Dispose()}
