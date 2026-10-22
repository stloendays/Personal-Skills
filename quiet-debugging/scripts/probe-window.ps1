param(
  [Parameter(Mandatory)][string]$Exe,
  [string]$Arguments = "",
  [string]$WorkDir = (Get-Location).Path,
  [string]$ProcessName = "*",
  [int]$TimeoutSec = 600
)
# 启动一个命令，每 100 ms 记录目标进程所有可见顶层窗口：是否在屏幕上、是否占着前台、鼠标是否被裁剪。状态变化时才打印。
Add-Type @"
using System; using System.Collections.Generic; using System.Runtime.InteropServices;
public struct QRect { public int L, T, R, B; }
public static class QWin {
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc f, IntPtr l);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out QRect r);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern int GetWindowLong(IntPtr h, int i);
  [DllImport("user32.dll")] public static extern bool GetClipCursor(out QRect r);
  [DllImport("user32.dll")] public static extern int GetSystemMetrics(int i);
  public static List<IntPtr> Visible(HashSet<uint> pids) {
    var o = new List<IntPtr>();
    EnumWindows((h, l) => { uint p; GetWindowThreadProcessId(h, out p); if (pids.Contains(p) && IsWindowVisible(h)) o.Add(h); return true; }, IntPtr.Zero);
    return o;
  }
}
"@
# 虚拟桌面（所有显示器）的范围，单位与 GetWindowRect 一致
$vx = [QWin]::GetSystemMetrics(76); $vy = [QWin]::GetSystemMetrics(77)
$vw = [QWin]::GetSystemMetrics(78); $vh = [QWin]::GetSystemMetrics(79)
$fgBefore = [QWin]::GetForegroundWindow()
$t0 = Get-Date
$p = Start-Process -FilePath $Exe -ArgumentList $Arguments -WorkingDirectory $WorkDir -PassThru -WindowStyle Hidden
$launcherName = $p.ProcessName
$onMs = 0; $fgMs = 0; $clipMs = 0; $last = ""; $quiet = 0
while ($quiet -lt 10 -and ((Get-Date) - $t0).TotalSeconds -lt $TimeoutSec) {
  Start-Sleep -Milliseconds 100
  $pids = New-Object 'System.Collections.Generic.HashSet[uint32]'
  if (-not $p.HasExited) { [void]$pids.Add([uint32]$p.Id) }
  # 启动器可能再拉起真正的程序（如 Godot 的 _console.exe）：按进程名一起跟踪，只算本次启动之后出现的
  Get-Process | Where-Object { $_.Name -like $ProcessName -and $_.StartTime -ge $t0.AddSeconds(-1) } |
    ForEach-Object { [void]$pids.Add([uint32]$_.Id) }
  if ($pids.Count -eq 0) { $quiet++; continue }
  $quiet = 0
  $fg = [QWin]::GetForegroundWindow()
  $c = New-Object QRect; [void][QWin]::GetClipCursor([ref]$c)
  $clipped = -not ($c.L -le $vx -and $c.T -le $vy -and $c.R -ge ($vx + $vw - 1) -and $c.B -ge ($vy + $vh - 1))
  if ($clipped) { $clipMs += 100 }
  $parts = @()
  foreach ($h in [QWin]::Visible($pids)) {
    $r = New-Object QRect; [void][QWin]::GetWindowRect($h, [ref]$r)
    if ($r.R - $r.L -lt 50) { continue }
    if ($r.R -gt $vx -and $r.B -gt $vy -and $r.L -lt ($vx + $vw) -and $r.T -lt ($vy + $vh)) { $onMs += 100 }
    if ($fg -eq $h) { $fgMs += 100 }
    $na = (([QWin]::GetWindowLong($h, -20)) -band 0x8000000) -ne 0
    $parts += "({0},{1},{2},{3}) noactivate={4} fg={5}" -f $r.L, $r.T, $r.R, $r.B, $na, ($fg -eq $h)
  }
  $line = ($parts -join " | ") + " clip=($($c.L),$($c.T),$($c.R),$($c.B))"
  if ($line -ne $last) { "{0,6:N1}s {1}" -f ((Get-Date) - $t0).TotalSeconds, $line; $last = $line }
}
"total={0:N1}s on_screen={1}ms foreground={2}ms cursor_clipped={3}ms foreground_restored={4}" -f `
  ((Get-Date) - $t0).TotalSeconds, $onMs, $fgMs, $clipMs, ([QWin]::GetForegroundWindow() -eq $fgBefore)
