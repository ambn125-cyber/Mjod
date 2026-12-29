@echo off
rem Puts resolve_mcp_bridge.lua (github.com/saadk408/davinci-resolve-lua-mcp, MIT) in DaVinci Resolve's scripts folder. Nothing is deleted.
setlocal
set "SCR=%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Scripts\Utility"
if not exist "%~dp0resolve_mcp_bridge.lua" (
  echo Please extract the zip first, then run fix.bat again.
  pause & exit /b 1
)
if not exist "%SCR%" mkdir "%SCR%"
if not exist "%USERPROFILE%\.davinci-resolve-lua-mcp" mkdir "%USERPROFILE%\.davinci-resolve-lua-mcp"
copy /Y "%~dp0resolve_mcp_bridge.lua" "%SCR%\resolve_mcp_bridge.lua" || goto fail
echo.
dir /b "%SCR%"
echo.
echo DONE. Close DaVinci Resolve and open it again.
pause & exit /b 0
:fail
echo SOMETHING FAILED. Take a photo of this window.
pause & exit /b 1
