@echo off
setlocal EnableExtensions
title cdesktop + API-YES
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%USERPROFILE%\.claude\launcher\cdesktop-startup.ps1" %*
set "CDESKTOP_EXIT=%ERRORLEVEL%"
if not "%CDESKTOP_EXIT%"=="0" pause
exit /b %CDESKTOP_EXIT%
