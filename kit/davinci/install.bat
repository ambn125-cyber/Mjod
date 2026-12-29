@echo off
rem Copies the ad folder(s) next to this file to C:\Mjod and adds the button to DaVinci Resolve. Nothing is deleted.
setlocal
set "DST=C:\Mjod"
set "SCR=%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Scripts\Utility"
if not exist "%~dp0Mjod_Import.lua" (
  echo Please extract the zip first ^(right click - Extract All^), then run install.bat again.
  pause & exit /b 1
)
if not exist "%DST%" mkdir "%DST%"
if not exist "%SCR%" mkdir "%SCR%"
copy /Y "%~dp0Mjod_Import.lua" "%SCR%\" || goto fail
for /d %%D in ("%~dp0*") do xcopy "%%~fD" "%DST%\%%~nxD" /E /I /Y || goto fail
dir /b /ad "%DST%" > "%DST%\list.txt" || goto fail
echo.
echo DONE. In DaVinci Resolve: Workspace - Scripts - Mjod_Import
pause & exit /b 0
:fail
echo.
echo SOMETHING FAILED. Take a photo of this window.
pause & exit /b 1
