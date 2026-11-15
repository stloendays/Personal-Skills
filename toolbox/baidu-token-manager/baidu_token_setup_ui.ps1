Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

function New-BaiduCredentialForm {
    $form = New-Object System.Windows.Forms.Form
    $form.Text = '百度网盘：填写应用密钥'
    $form.ClientSize = New-Object System.Drawing.Size(710, 320)
    $form.StartPosition = 'CenterScreen'
    $form.FormBorderStyle = 'FixedDialog'
    $form.MaximizeBox = $false
    $form.Font = New-Object System.Drawing.Font('Microsoft YaHei UI', 10)
    $hint = New-Object System.Windows.Forms.Label
    $hint.Location = New-Object System.Drawing.Point(18, 16)
    $hint.Size = New-Object System.Drawing.Size(674, 65)
    $hint.Text = "网页已打开：登录后进入控制台，打开你的网盘应用。`r`n分别复制 AppKey、SecretKey，再点击下方对应的粘贴按钮。`r`n请使用应用密钥，不是 AppID，也不是已有的 access_token。"
    $form.Controls.Add($hint)
    $open = New-Object System.Windows.Forms.Button
    $open.Text = '打开百度应用管理网页'
    $open.Location = New-Object System.Drawing.Point(18, 86)
    $open.Size = New-Object System.Drawing.Size(220, 32)
    $open.Add_Click({ Start-Process 'https://pan.baidu.com/union/home' })
    $form.Controls.Add($open)
    $row = 132
    foreach ($field in @('AppKey', 'SecretKey')) {
        $label = New-Object System.Windows.Forms.Label
        $label.Text = $field
        $label.Location = New-Object System.Drawing.Point(18, ($row + 5))
        $label.Size = New-Object System.Drawing.Size(90, 28)
        $form.Controls.Add($label)
        $box = New-Object System.Windows.Forms.TextBox
        $box.Name = $field
        $box.Location = New-Object System.Drawing.Point(110, $row)
        $box.Size = New-Object System.Drawing.Size(343, 28)
        $box.UseSystemPasswordChar = $true
        $form.Controls.Add($box)
        $paste = New-Object System.Windows.Forms.Button
        $paste.Text = '从剪贴板粘贴'
        $paste.Tag = $field
        $paste.Location = New-Object System.Drawing.Point(465, ($row - 1))
        $paste.Size = New-Object System.Drawing.Size(132, 32)
        $paste.Add_Click({
            param($sender, $eventArgs)
            $owner = $sender.FindForm()
            try {
                $value = [System.Windows.Forms.Clipboard]::GetText().Trim()
                if ($value -notmatch '^[A-Za-z0-9_-]{8,}$') {
                    [void][System.Windows.Forms.MessageBox]::Show($owner, '请在百度网页上只复制对应的密钥值。', '请重新复制')
                    return
                }
                $owner.Controls[[string]$sender.Tag].Text = $value
                $owner.Controls['Feedback'].Text = ([string]$sender.Tag + ' 已粘贴（内容隐藏）')
            } catch {
                [void][System.Windows.Forms.MessageBox]::Show($owner, '暂时无法读取剪贴板，请重试，或直接在输入框粘贴。', '剪贴板忙')
            }
        })
        $form.Controls.Add($paste)
        $row += 45
    }
    $copy = New-Object System.Windows.Forms.Button
    $copy.Text = '复制 AppKey'
    $copy.Location = New-Object System.Drawing.Point(601, 131)
    $copy.Size = New-Object System.Drawing.Size(100, 32)
    $copy.Add_Click({
        param($sender, $eventArgs)
        $owner = $sender.FindForm()
        $value = $owner.Controls['AppKey'].Text.Trim()
        if (-not $value) { return }
        try {
            [System.Windows.Forms.Clipboard]::SetText($value)
            $owner.Controls['Feedback'].Text = 'AppKey 已复制到剪贴板'
        } catch { $owner.Controls['Feedback'].Text = '剪贴板忙，请重新点击复制' }
    })
    $form.Controls.Add($copy)
    $feedback = New-Object System.Windows.Forms.Label
    $feedback.Name = 'Feedback'
    $feedback.Text = '密钥隐藏显示；确认后会清除剪贴板中与这两个密钥相同的内容。'
    $feedback.Location = New-Object System.Drawing.Point(18, 230)
    $feedback.Size = New-Object System.Drawing.Size(674, 30)
    $form.Controls.Add($feedback)
    $ok = New-Object System.Windows.Forms.Button
    $ok.Text = '确认并开始授权'
    $ok.Location = New-Object System.Drawing.Point(390, 272)
    $ok.Size = New-Object System.Drawing.Size(160, 34)
    $ok.Add_Click({
        param($sender, $eventArgs)
        $owner = $sender.FindForm()
        $app = $owner.Controls['AppKey'].Text.Trim()
        $secret = $owner.Controls['SecretKey'].Text.Trim()
        if ($app -notmatch '^[A-Za-z0-9_-]{8,}$' -or $secret -notmatch '^[A-Za-z0-9_-]{8,}$' -or $app -eq $secret) {
            [void][System.Windows.Forms.MessageBox]::Show($owner, '请填写有效且不同的 AppKey 和 SecretKey。', '检查应用密钥')
            return
        }
        $owner.Tag = @{ AppKey = $app; SecretKey = $secret }
        try {
            $clip = [System.Windows.Forms.Clipboard]::GetText().Trim()
            if ($clip -eq $app -or $clip -eq $secret) { [System.Windows.Forms.Clipboard]::Clear() }
        } catch { }
        $owner.DialogResult = [System.Windows.Forms.DialogResult]::OK
        $owner.Close()
    })
    $form.Controls.Add($ok)
    $cancel = New-Object System.Windows.Forms.Button
    $cancel.Text = '取消'
    $cancel.Location = New-Object System.Drawing.Point(565, 272)
    $cancel.Size = New-Object System.Drawing.Size(125, 34)
    $cancel.DialogResult = [System.Windows.Forms.DialogResult]::Cancel
    $form.Controls.Add($cancel)
    $form.AcceptButton = $ok
    $form.CancelButton = $cancel
    return $form
}

function Read-BaiduAppCredentials {
    try { Start-Process 'https://pan.baidu.com/union/home' } catch {
        Write-Host '请手动打开：https://pan.baidu.com/union/home' -ForegroundColor Yellow
    }
    $form = New-BaiduCredentialForm
    try {
        if ($form.ShowDialog() -ne [System.Windows.Forms.DialogResult]::OK) { return $null }
        return $form.Tag
    } finally {
        $form.Controls['AppKey'].Clear()
        $form.Controls['SecretKey'].Clear()
        $form.Tag = $null
        $form.Dispose()
    }
}
