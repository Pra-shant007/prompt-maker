param([switch]$Check)
Add-Type -AssemblyName PresentationFramework

[xml]$layout = @'
<Window xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation"
        xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"
        Title="Ad Prompt Studio" Width="1080" Height="760" MinWidth="800" MinHeight="590"
        WindowStartupLocation="CenterScreen" Background="#101715" Foreground="#EDF3EE"
        FontFamily="Segoe UI" FontSize="14">
  <Window.Resources>
    <Style TargetType="TextBox">
      <Setter Property="Background" Value="#1B2621"/><Setter Property="Foreground" Value="#EDF3EE"/>
      <Setter Property="BorderBrush" Value="#405549"/><Setter Property="Padding" Value="8"/>
      <Setter Property="TextWrapping" Value="Wrap"/><Setter Property="VerticalScrollBarVisibility" Value="Auto"/>
    </Style>
    <Style TargetType="Button">
      <Setter Property="Padding" Value="11,6"/><Setter Property="Margin" Value="0,0,7,0"/>
      <Setter Property="Foreground" Value="#19231C"/><Setter Property="Background" Value="#D5E2D7"/>
    </Style>
  </Window.Resources>
  <DockPanel Margin="22">
    <StackPanel DockPanel.Dock="Top" Margin="0,0,0,14">
      <TextBlock Text="Ad Prompt Studio" FontSize="31" FontWeight="SemiBold"/>
      <TextBlock x:Name="ModelLabel" Foreground="#AFC3B5"/>
    </StackPanel>
    <TextBlock x:Name="Status" DockPanel.Dock="Bottom" Margin="0,12,0,0"
               Foreground="#B7CBBF" TextWrapping="Wrap" Text="Enter a product brief to begin."/>
    <Grid>
      <Grid.ColumnDefinitions><ColumnDefinition Width="4*"/><ColumnDefinition Width="16"/><ColumnDefinition Width="6*"/></Grid.ColumnDefinitions>
      <DockPanel Grid.Column="0" LastChildFill="True">
        <StackPanel DockPanel.Dock="Top">
          <TextBlock Text="Product brief" FontWeight="SemiBold" Margin="0,0,0,5"/>
          <TextBox x:Name="Brief" AcceptsReturn="True" Height="88" MaxLength="3000" AutomationProperties.Name="Product brief"/>
          <StackPanel x:Name="Personal" Visibility="Collapsed" Margin="0,8,0,0">
            <TextBlock Text="My direction  ·  optional, remembered locally" FontWeight="SemiBold"/>
            <TextBox x:Name="StyleBrief" AcceptsReturn="True" Height="55" MaxLength="600" AutomationProperties.Name="My direction" ToolTip="Mood, occasion, palette, must-have details and things to avoid. Clear the field to reset on the next generation."/>
          </StackPanel>
          <WrapPanel Margin="0,8,0,8" VerticalAlignment="Center">
            <ComboBox x:Name="Format" Width="182" SelectedIndex="0" AutomationProperties.Name="Ad format">
              <ComboBoxItem Content="Reel (9:16)"/><ComboBoxItem Content="Landscape video (16:9)"/><ComboBoxItem Content="Still image"/>
            </ComboBox>
            <StackPanel x:Name="DurationGroup" Orientation="Horizontal">
              <TextBlock Text="Seconds" VerticalAlignment="Center" Margin="9,0,5,0"/>
              <TextBox x:Name="Duration" Text="15" Width="44" MaxLength="2" Padding="5,2" AutomationProperties.Name="Duration in seconds"/>
            </StackPanel>
          </WrapPanel>
          <Button x:Name="Generate" Content="Generate 3 concepts" Background="#C5EAA8" HorizontalAlignment="Left" Margin="0,0,0,14"/>
          <TextBlock Text="Concepts" FontWeight="SemiBold" Margin="0,0,0,6"/>
        </StackPanel>
        <WrapPanel DockPanel.Dock="Bottom" Margin="0,8,0,0">
          <Button x:Name="Develop" Content="Develop selected story" Background="#C5EAA8"/>
          <Button x:Name="ApproveConcepts" Content="Approve concept set"/>
        </WrapPanel>
        <TabControl x:Name="Concepts">
          <TabItem Header="Concept 1"><TextBox x:Name="Concept1" IsReadOnly="True" BorderThickness="0"/></TabItem>
          <TabItem Header="Concept 2"><TextBox x:Name="Concept2" IsReadOnly="True" BorderThickness="0"/></TabItem>
          <TabItem Header="Concept 3"><TextBox x:Name="Concept3" IsReadOnly="True" BorderThickness="0"/></TabItem>
        </TabControl>
      </DockPanel>
      <DockPanel Grid.Column="2" LastChildFill="True">
        <TextBlock Text="Production prompt" FontWeight="SemiBold" DockPanel.Dock="Top" Margin="0,0,0,5"/>
        <StackPanel DockPanel.Dock="Bottom" Margin="0,8,0,0">
          <WrapPanel Margin="0,0,0,10">
            <Button x:Name="Copy" Content="Copy"/>
            <Button x:Name="SaveText" Content="Save as text…"/>
            <Button x:Name="ApprovePrompt" Content="Save approved example"/>
          </WrapPanel>
          <TextBlock Text="Creative feedback" Margin="0,0,0,5"/>
          <TextBox x:Name="Feedback" AcceptsReturn="True" Height="70" MaxLength="1800" AutomationProperties.Name="Creative feedback"/>
          <Button x:Name="Revise" Content="Revise prompt" Background="#C5EAA8" HorizontalAlignment="Left" Margin="0,8,0,0"/>
        </StackPanel>
        <TextBox x:Name="Prompt" AcceptsReturn="True" AutomationProperties.Name="Production prompt"/>
      </DockPanel>
    </Grid>
  </DockPanel>
</Window>
'@

$window = [Windows.Markup.XamlReader]::Load([System.Xml.XmlNodeReader]::new($layout))
$ui = @{}
foreach ($name in @('ModelLabel','Status','Brief','Format','DurationGroup','Duration','Generate','Concepts','Concept1','Concept2','Concept3','Develop','ApproveConcepts','Prompt','Feedback','Copy','SaveText','ApprovePrompt','Revise')) {
    $ui[$name] = $window.FindName($name)
}
$ui.ModelLabel.Text = 'On this PC  /  ' + $(if ($env:AD_PROMPT_MODEL) { $env:AD_PROMPT_MODEL } else { 'qwen3:4b' })
$v4 = $env:AD_PROMPT_MODEL -eq 'ad-prompt-studio:qlora-v4'
$stylePath = Join-Path $PSScriptRoot 'my-direction.txt'
$styleField = $window.FindName('StyleBrief')
if ($v4) {
    $window.FindName('Personal').Visibility='Visible'
    if (Test-Path -LiteralPath $stylePath) {
        $styleField.Text = ([string](Get-Content -LiteralPath $stylePath -Raw -Encoding UTF8)).Trim()
    }
}
$historyPath = Join-Path $PSScriptRoot 'recent-ideas.json'
$historyCount=9
if ($v4) {
    $historyPath=Join-Path $PSScriptRoot 'original-history.json'
    $historyCount=30
}
$state = @{ Job = $null; Ideas = $null; Example = $null; History = @() }
if (Test-Path -LiteralPath $historyPath) {
    try { $state.History = @((Get-Content -LiteralPath $historyPath -Raw -Encoding UTF8 | ConvertFrom-Json)) | Select-Object -Last $historyCount; $state.History=@($state.History) } catch {}
}
$timer = [Windows.Threading.DispatcherTimer]::new()
$timer.Interval = [TimeSpan]::FromMilliseconds(120)

function Sync-Buttons {
    $free = $null -eq $state.Job
    $ui.Generate.IsEnabled = $free
    foreach ($button in @($ui.Develop,$ui.ApproveConcepts)) { $button.IsEnabled = $free -and ($null -ne $state.Ideas) }
    foreach ($button in @($ui.Copy,$ui.SaveText,$ui.ApprovePrompt,$ui.Revise)) { $button.IsEnabled = $free -and ($null -ne $state.Example) }
}

function Start-Model($action, $request) {
    $settings = [Diagnostics.ProcessStartInfo]::new()
    $settings.FileName = $env:AD_PROMPT_NODE
    $settings.Arguments = '"' + (Join-Path $PSScriptRoot 'model.mjs') + '"'
    $settings.UseShellExecute = $false
    $settings.CreateNoWindow = $true
    $settings.RedirectStandardInput = $true
    $settings.RedirectStandardOutput = $true
    $settings.RedirectStandardError = $true
    $settings.StandardOutputEncoding = [Text.Encoding]::UTF8
    $settings.StandardErrorEncoding = [Text.Encoding]::UTF8
    $child = [Diagnostics.Process]::Start($settings)
    $output = $child.StandardOutput.ReadToEndAsync()
    $errors = $child.StandardError.ReadToEndAsync()
    $bytes = [Text.Encoding]::UTF8.GetBytes((@{action=$action;data=$request} | ConvertTo-Json -Depth 12 -Compress))
    $child.StandardInput.BaseStream.Write($bytes, 0, $bytes.Length)
    $child.StandardInput.Close()
    return @{ Process = $child; Output = $output; Error = $errors; Action = $action; Request = $request }
}

function Read-Model($job) {
    $job.Process.WaitForExit()
    try {
        if (-not $job.Output.Result) { throw ($job.Error.Result + ' Local model process returned no response.') }
        $response = $job.Output.Result | ConvertFrom-Json
        if ($response.error) { throw $response.error }
        return $response
    } finally { $job.Process.Dispose() }
}

function Invoke-Studio($message, $action, $request) {
    if ($null -ne $state.Job) { return }
    try {
        $state.Job = Start-Model $action $request
        $ui.Status.Text = $message
        Sync-Buttons
        $timer.Start()
    } catch { $ui.Status.Text = $_.Exception.Message }
}

function Show-Ideas($job, $response) {
    $state.Ideas = @{ Request = $job.Request; Options = @($response.concepts) }
    $state.Example = $null
    $ui.Prompt.Clear()
    $ui.Feedback.Clear()
    for ($i = 0; $i -lt 3; $i++) {
        $item = $state.Ideas.Options[$i]
        $ui[('Concept' + ($i+1))].Text = @(
            $item.title, '', 'SETTING', $item.setting, '', 'OPENING FRAME', $item.opening, '',
            'MAIN EVENT', $item.visualEvent, '', 'CAMERA', $item.camera, '', 'FINAL FRAME', $item.ending, '',
            'PRODUCT CONNECTION', $item.productReason
        ) -join [Environment]::NewLine
    }
    $ui.Concepts.SelectedIndex = 0
    $newIdeas = @($state.Ideas.Options | ForEach-Object { $_.title + ' - ' + $_.visualEvent })
    if ($v4) {
        $newIdeas = @($state.Ideas.Options | ForEach-Object { $_.setting + ' / ' + $_.visualEvent })
        Set-Content -LiteralPath $stylePath -Value $job.Request.style -Encoding UTF8
    }
    $state.History = @(($state.History + $newIdeas) | Select-Object -Last $historyCount)
    ConvertTo-Json -InputObject $state.History -Compress | Set-Content -LiteralPath $historyPath -Encoding UTF8
    $ui.Status.Text = 'Choose a concept and develop the selected story.'
    if ($env:AD_PROMPT_MODEL -eq 'ad-prompt-studio:qlora-v3') {
        $ui.Status.Text = if ($state.Ideas.Options[0].set) { 'V3  /  Choose a concept to develop with the studio shot plan.' } else { 'V2  /  Choose a concept to develop.' }
    }
}

$timer.Add_Tick({
    $job = $state.Job
    if (-not $job.Process.HasExited -or -not $job.Output.IsCompleted -or -not $job.Error.IsCompleted) { return }
    $timer.Stop()
    $state.Job = $null
    try {
        $response = Read-Model $job
        if ($job.Action -eq 'approve') {
            $ui.Status.Text = 'Saved to the local training examples.'
        } elseif ($job.Request.task -eq 'concepts') {
            Show-Ideas $job $response
        } else {
            $state.Example = $job.Request
            $ui.Prompt.Text = $response.prompt
            $ui.Feedback.Clear()
            $ui.Status.Text = 'Prompt ready. Edit, copy, save, or revise it.'
        }
    } catch { $ui.Status.Text = $_.Exception.Message }
    Sync-Buttons
})

$ui.Format.Add_SelectionChanged({
    $ui.DurationGroup.Visibility = if ($ui.Format.SelectedIndex -eq 2) { 'Collapsed' } else { 'Visible' }
})
$ui.Generate.Add_Click({
    $brief = $ui.Brief.Text.Trim()
    if (-not $brief) { $ui.Status.Text = 'Enter the product and campaign goal first.'; return }
    $duration = $null
    if ($ui.Format.SelectedIndex -ne 2) {
        $seconds = 0
        if (-not [int]::TryParse($ui.Duration.Text, [ref]$seconds) -or $seconds -lt 5 -or $seconds -gt 60) {
            $ui.Status.Text = 'Choose a video duration between 5 and 60 seconds.'
            return
        }
        $duration = $seconds
    }
    Invoke-Studio 'Developing three ideas locally…' 'generate' @{
        task='concepts'; brief=$brief; format=$ui.Format.SelectedItem.Content; duration=$duration; recentIdeas=$state.History; style=$styleField.Text.Trim()
    }
})
$ui.Develop.Add_Click({
    $request = $state.Ideas.Request.Clone()
    $request.task = 'expand'
    $request.selected = $state.Ideas.Options[$ui.Concepts.SelectedIndex]
    Invoke-Studio 'Writing the production prompt…' 'generate' $request
})
$ui.Revise.Add_Click({
    if (-not $ui.Feedback.Text.Trim()) { $ui.Status.Text = 'Enter creative feedback first.'; return }
    $request = $state.Example.Clone()
    $request.task = 'revise'
    $request.feedback = $ui.Feedback.Text.Trim()
    $request.previousPrompt = $ui.Prompt.Text.Replace("`r`n", "`n")
    Invoke-Studio 'Revising the prompt…' 'generate' $request
})
$ui.Copy.Add_Click({
    if ($ui.Prompt.Text) {
        try { [Windows.Clipboard]::SetText($ui.Prompt.Text); $ui.Status.Text = 'Prompt copied.' }
        catch { $ui.Prompt.Focus(); $ui.Prompt.SelectAll(); $ui.Status.Text = 'Prompt selected. Press Ctrl+C.' }
    }
})
$ui.SaveText.Add_Click({
    $dialog = [Microsoft.Win32.SaveFileDialog]::new()
    $dialog.FileName = 'production-prompt.txt'
    $dialog.Filter = 'Text file (*.txt)|*.txt'
    if ($dialog.ShowDialog($window)) {
        try { [IO.File]::WriteAllText($dialog.FileName, $ui.Prompt.Text); $ui.Status.Text = 'Prompt saved.' }
        catch { $ui.Status.Text = $_.Exception.Message }
    }
})
$ui.ApproveConcepts.Add_Click({
    $request = $state.Ideas.Request.Clone()
    $request.concepts = $state.Ideas.Options
    Invoke-Studio 'Saving reviewed concepts…' 'approve' $request
})
$ui.ApprovePrompt.Add_Click({
    $request = $state.Example.Clone()
    $request.prompt = $ui.Prompt.Text.Replace("`r`n", "`n")
    Invoke-Studio 'Saving the reviewed prompt…' 'approve' $request
})
$window.Add_Closed({
    $timer.Stop()
    if ($state.Job -and -not $state.Job.Process.HasExited) { $state.Job.Process.Kill() }
})
Sync-Buttons

if ($Check) {
    if ($ui.Concepts.Items.Count -ne 3 -or $ui.Duration.Text -ne '15' -or $ui.Develop.IsEnabled) {
        throw 'Desktop controls did not initialize.'
    }
    $sample = @{ task='concepts'; format='Still image'; brief='Product-only still ad for a ceramic coffee mug with a curved handle.' }
    if ($v4 -or $env:AD_PROMPT_MODEL -eq 'ad-prompt-studio:qlora-v3') {
        $sample.format='Reel (9:16)'
        $sample.duration=15
        $sample.brief='Product-only film for a ceramic coffee mug with a curved handle.'
        $sample.seed=224
    }
    $job = Start-Model 'generate' $sample
    $ideas = @((Read-Model $job).concepts)
    if ($ideas.Count -ne 3) { throw 'Concept smoke check failed.' }
    if ($v4 -or $env:AD_PROMPT_MODEL -eq 'ad-prompt-studio:qlora-v3') {
        if ($v4 -and ($ideas[0].set -or $window.FindName('Personal').Visibility -ne 'Visible')) {throw 'V4 setup failed.'}
        if (-not $v4 -and -not $ideas[0].set) {throw 'V3 concept generation fell back to a different model.'}
        $sample.selected=$ideas[0]
        $sample.task='expand'
        $result=Read-Model (Start-Model 'generate' $sample)
        if ((-not $v4 -and -not $result.lighting) -or $result.prompt -notmatch '12s–15s') {throw 'Video expansion failed.'}
    }
    Write-Output 'Native window controls and local model verified.'
} else {
    $window.Add_Loaded({ $ui.Brief.Focus() })
    $null = $window.ShowDialog()
}
