Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

$form = New-Object System.Windows.Forms.Form
$form.Text = 'Rew2DSP native DSP simulator'
$form.Width = 1100
$form.Height = 760
$form.StartPosition = 'Manual'
$form.Location = New-Object System.Drawing.Point(10, 10)
$form.FormBorderStyle = 'FixedSingle'
$form.MaximizeBox = $false

$output = "$env:USERPROFILE\Desktop\native-values.json"
$focusLog = "$env:USERPROFILE\Desktop\native-focus.log"
$channelLog = "$env:USERPROFILE\Desktop\active-channel.txt"
$fields = @{}

function Write-Channel([int]$channel) {
    [System.IO.File]::AppendAllText(
        $channelLog,
        "$(Get-Date -Format o) channel=$channel`r`n",
        (New-Object System.Text.UTF8Encoding($false))
    )
}

function Write-Values {
    $rows = @()
    for ($band = 1; $band -le 10; $band++) {
        $rows += [pscustomobject]@{
            band = $band
            freq = $fields["freq$band"].Text
            q = $fields["q$band"].Text
            gain = $fields["gain$band"].Text
        }
    }
    $json = $rows | ConvertTo-Json -Depth 4
    [System.IO.File]::WriteAllText($output, $json, (New-Object System.Text.UTF8Encoding($false)))
}

$tab = 0
for ($band = 1; $band -le 10; $band++) {
    $y = 20 + (($band - 1) * 58)
    $label = New-Object System.Windows.Forms.Label
    $label.Text = "$band"
    $label.Location = New-Object System.Drawing.Point(12, ($y + 4))
    $label.Width = 28
    $form.Controls.Add($label)

    foreach ($column in @(
        @{ key = 'freq'; x = 50; width = 210 },
        @{ key = 'q'; x = 285; width = 190 },
        @{ key = 'gain'; x = 500; width = 190 }
    )) {
        $box = New-Object System.Windows.Forms.TextBox
        $box.Name = "$($column.key)$band"
        $box.Location = New-Object System.Drawing.Point($column.x, $y)
        $box.Width = $column.width
        $box.Font = New-Object System.Drawing.Font('Consolas', 12)
        $box.TabIndex = $tab
        $box.Add_GotFocus({
            $this.Clear()
            [System.IO.File]::AppendAllText($focusLog, "$(Get-Date -Format o) focus $($this.Name)`r`n", (New-Object System.Text.UTF8Encoding($false)))
        })
        $box.Add_TextChanged({
            [System.IO.File]::AppendAllText($focusLog, "$(Get-Date -Format o) text $($this.Name)=$($this.Text)`r`n", (New-Object System.Text.UTF8Encoding($false)))
            Write-Values
        })
        $form.Controls.Add($box)
        $fields[$box.Name] = $box
        $tab++
    }
}

$channelLabel = New-Object System.Windows.Forms.Label
$channelLabel.Text = 'DSP CHANNELS'
$channelLabel.Location = New-Object System.Drawing.Point(720, 18)
$channelLabel.Width = 180
$channelLabel.Font = New-Object System.Drawing.Font('Segoe UI', 10, [System.Drawing.FontStyle]::Bold)
$form.Controls.Add($channelLabel)

$channelPanel = New-Object System.Windows.Forms.FlowLayoutPanel
$channelPanel.Location = New-Object System.Drawing.Point(720, 45)
$channelPanel.Size = New-Object System.Drawing.Size(170, 330)
$channelPanel.FlowDirection = 'TopDown'
$channelPanel.WrapContents = $false
$form.Controls.Add($channelPanel)

for ($channel = 1; $channel -le 6; $channel++) {
    $button = New-Object System.Windows.Forms.Button
    $button.Name = "CH$channel"
    $button.Text = "CH $channel"
    $button.Width = 160
    $button.Height = 38
    $button.Margin = New-Object System.Windows.Forms.Padding(3)
    $button.TabIndex = 100 + $channel
    $button.Add_Click({
        $number = [int]($this.Name.Substring(2))
        Write-Channel $number
        foreach ($box in $fields.Values) { $box.Text = '' }
        Write-Values
    })
    $channelPanel.Controls.Add($button)
}

$save = New-Object System.Windows.Forms.Button
$save.Text = 'Save JSON now'
$save.Location = New-Object System.Drawing.Point(50, 620)
$save.Width = 160
$save.Height = 40
$save.Add_Click({ Write-Values })
$form.Controls.Add($save)

$clear = New-Object System.Windows.Forms.Button
$clear.Text = 'Clear'
$clear.Location = New-Object System.Drawing.Point(230, 620)
$clear.Width = 120
$clear.Height = 40
$clear.Add_Click({
    foreach ($box in $fields.Values) { $box.Text = '' }
    Write-Values
})
$form.Controls.Add($clear)

$timer = New-Object System.Windows.Forms.Timer
$timer.Interval = 1000
$timer.Add_Tick({ Write-Values })
$timer.Start()

if (Test-Path $channelLog) { Remove-Item $channelLog -Force }
Write-Channel 1
Write-Values
[void]$form.ShowDialog()
