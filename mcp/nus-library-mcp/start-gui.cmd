@echo off
setlocal
title NUS Library Paper Desk

if not defined NUS_MCP_DATA_DIR set "NUS_MCP_DATA_DIR=D:\NUS-Library-MCP"
if not defined NUS_MCP_PROFILE_DIR set "NUS_MCP_PROFILE_DIR=D:\NUS-Library-MCP\profile"
if not defined NUS_MCP_DOWNLOAD_DIR set "NUS_MCP_DOWNLOAD_DIR=D:\NUS-Library-MCP\downloads"
if not defined PLAYWRIGHT_BROWSERS_PATH set "PLAYWRIGHT_BROWSERS_PATH=D:\NUS-Library-MCP\playwright-browsers"
if not defined NUS_GUI_PORT set "NUS_GUI_PORT=43127"

if defined NUS_MCP_NODE set "NODE_EXE=%NUS_MCP_NODE%"
if defined NODE_EXE goto run

where node >nul 2>nul
if not errorlevel 1 set "NODE_EXE=node"
if defined NODE_EXE goto run

set "NODE_EXE=C:\Users\ASUS\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe"

:run
if not exist "%~dp0dist\gui.js" (
  echo GUI has not been built. Run pnpm run build first. 1>&2
  pause
  exit /b 1
)

echo NUS Library Paper Desk is starting...
echo Keep this window open while using the GUI. Press Ctrl+C to stop.
echo URL: http://127.0.0.1:%NUS_GUI_PORT%
"%NODE_EXE%" "%~dp0dist\gui.js"

