Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

# Public client ID from the bundled Baidu MCP README, personal-user authorization.
$BaiduPersonalAuthorizeUrl = 'https://openapi.baidu.com/oauth/2.0/authorize?response_type=token&client_id=QHOuRXiepJBMjtk0esLhrPoNlQyYd0mF&redirect_uri=oob&scope=basic,netdisk'

function ConvertFrom-BaiduTokenText([string]$Text) {
    $value = $Text.Trim()
    $expires = ''
    if ($value -match '(?:^|[?#&])access_token=([^&#\s]+)') {
        $token = [uri]::UnescapeDataString($Matches[1])
        if ($value -match '(?:^|[?#&])expires_in=(\d{1,9})(?:[&#]|$)') {
            $expires = (Get-Date).AddSeconds([int]$Matches[1]).ToString('o')
        }
    } elseif ($value -match '^[A-Za-z0-9._~-]{16,}$') {
        $token = $value
    } else { return $null }
    if ($token -notmatch '^[A-Za-z0-9._~-]{16,}$') { return $null }
    return @{ token = $token; expires_at = $expires }
}

function Show-BaiduPersonalAuthorization {
    try { Start-Process $BaiduPersonalAuthorizeUrl } catch {
        Write-Host '浏览器未能打开，请点击窗口里的打开授权网页按钮。'
    }
    $form = New-Object System.Windows.Forms.Form
    $form.Text = '百度网盘：直接授权并导入 Token'
    $form.ClientSize = New-Object System.Drawing.Size(730, 290)
    $form.StartPosition = 'CenterScreen'
    $form.FormBorderStyle = 'FixedDialog'
    $form.MaximizeBox = $false
    $form.Font = New-Object System.Drawing.Font('Microsoft YaHei UI', 10)
    $hint = New-Object System.Windows.Forms.Label
    $hint.Location = New-Object System.Drawing.Point(18, 16)
    $hint.Size = New-Object System.Drawing.Size(690, 80)
    $hint.Text = "已打开个人授权网页：登录百度账号并确认授权。`r`n随后复制网页显示的 Access Token，或复制授权后的完整网址。`r`n回到此窗口点击从剪贴板粘贴，再点击验证并保存。`r`n这个方式不需要 AppKey、SecretKey；到期后重新打开授权页即可。"
    $form.Controls.Add($hint)
    $open = New-Object System.Windows.Forms.Button
    $open.Text = '打开授权网页'
    $open.Location = New-Object System.Drawing.Point(18, 103)
    $open.Size = New-Object System.Drawing.Size(165, 34)
    $open.Add_Click({ Start-Process $BaiduPersonalAuthorizeUrl })
    $form.Controls.Add($open)
    $box = New-Object System.Windows.Forms.TextBox
    $box.Name = 'TokenText'
    $box.UseSystemPasswordChar = $true
    $box.Location = New-Object System.Drawing.Point(18, 151)
    $box.Size = New-Object System.Drawing.Size(530, 28)
    $form.Controls.Add($box)
    $paste = New-Object System.Windows.Forms.Button
    $paste.Text = '从剪贴板粘贴'
    $paste.Location = New-Object System.Drawing.Point(563, 149)
    $paste.Size = New-Object System.Drawing.Size(145, 34)
    $paste.Add_Click({
        param($sender, $eventArgs)
        $owner = $sender.FindForm()
        try {
            $value = [System.Windows.Forms.Clipboard]::GetText().Trim()
            if ($null -eq (ConvertFrom-BaiduTokenText $value)) {
                $owner.Controls['Feedback'].Text = '没有识别到 token，请复制 token 本身或含 access_token 的完整网址。'
                return
            }
            $owner.Controls['TokenText'].Text = $value
            $owner.Controls['Feedback'].Text = '已识别并粘贴，内容隐藏。请点击验证并保存。'
        } catch { $owner.Controls['Feedback'].Text = '剪贴板忙，请重试或直接在输入框粘贴。' }
    })
    $form.Controls.Add($paste)
    $feedback = New-Object System.Windows.Forms.Label
    $feedback.Name = 'Feedback'
    $feedback.Text = '只在本机处理，不显示 token；通过百度验证后保存到当前用户环境变量。'
    $feedback.Location = New-Object System.Drawing.Point(18, 195)
    $feedback.Size = New-Object System.Drawing.Size(690, 30)
    $form.Controls.Add($feedback)
    $ok = New-Object System.Windows.Forms.Button
    $ok.Text = '验证并保存'
    $ok.Location = New-Object System.Drawing.Point(390, 239)
    $ok.Size = New-Object System.Drawing.Size(155, 34)
    $ok.Add_Click({
        param($sender, $eventArgs)
        $owner = $sender.FindForm()
        $parsed = ConvertFrom-BaiduTokenText $owner.Controls['TokenText'].Text
        if ($null -eq $parsed) { $owner.Controls['Feedback'].Text = '请先粘贴有效的 token 或授权结果网址。'; return }
        $sender.Enabled = $false
        $owner.Controls['Feedback'].Text = '正在向百度验证，请稍候……'
        $owner.Refresh()
        try {
            if (-not (Test-Token $parsed.token)) {
                $owner.Controls['Feedback'].Text = '百度验证未通过，请检查网络或重新授权后复制新的 token。'
                return
            }
            Save-PersonalToken $parsed
            try {
                $clip = [System.Windows.Forms.Clipboard]::GetText().Trim()
                if ($clip -eq $owner.Controls['TokenText'].Text.Trim() -or $clip -eq $parsed.token) {
                    [System.Windows.Forms.Clipboard]::Clear()
                }
            } catch { }
            $owner.DialogResult = [System.Windows.Forms.DialogResult]::OK
            $owner.Close()
        } catch { $owner.Controls['Feedback'].Text = '保存失败，请检查当前用户环境变量和本地存储权限。' }
        finally { $sender.Enabled = $true }
    })
    $form.Controls.Add($ok)
    $cancel = New-Object System.Windows.Forms.Button
    $cancel.Text = '取消'
    $cancel.Location = New-Object System.Drawing.Point(563, 239)
    $cancel.Size = New-Object System.Drawing.Size(145, 34)
    $cancel.DialogResult = [System.Windows.Forms.DialogResult]::Cancel
    $form.Controls.Add($cancel)
    $form.AcceptButton = $ok
    $form.CancelButton = $cancel
    try {
        if ($form.ShowDialog() -eq [System.Windows.Forms.DialogResult]::OK) {
            Write-Host 'Token 已通过百度验证并保存。完全退出并重新打开 Claude / Codex 后生效。' -ForegroundColor Green
        } else { Write-Host '已取消，未导入新的 token。' }
    } finally { $box.Clear(); $form.Dispose() }
}
