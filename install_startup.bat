@echo off
title Install CereBro Startup

echo    Installing CereBro to Windows Startup

set "STARTUP_FOLDER=%AppData%\Microsoft\Windows\Start Menu\Programs\Startup"

set "LINK_FILE=%STARTUP_FOLDER%\CereBro.lnk"
set "TARGET_BAT=%~dp0launch.bat"

powershell -Command "$WshShell = New-Object -ComObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%LINK_FILE%'); $Shortcut.TargetPath = '%TARGET_BAT%'; $Shortcut.WorkingDirectory = '%~dp0'; $Shortcut.Save()"

if exist "%LINK_FILE%" (
    echo Successfully added CereBro to run at startup!
) else (
    echo Failed to create startup shortcut.
)

echo.
echo You can remove it anytime by deleting CereBro.lnk from the Startup folder.
pause
