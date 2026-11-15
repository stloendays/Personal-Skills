@echo off
setlocal
set "PS=%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"
if not "%~1"=="" (
  "%PS%" -NoProfile -STA -ExecutionPolicy Bypass -File "%~dp0baidu_token.ps1" %*
  exit /b
)
"%PS%" -NoProfile -STA -ExecutionPolicy Bypass -File "%~dp0baidu_token_menu.ps1"
