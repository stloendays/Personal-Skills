@echo off
rem ASCII-only launcher: cmd.exe misreads UTF-8 Chinese in batch files, so the menu lives in menu.ps1.
chcp 65001 >nul
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0menu.ps1" "%~1"
