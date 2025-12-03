@echo off
echo Adding "Open with Jimmi Bot" to Notepad context menu...

:: Add registry key for all file types
REG ADD "HKEY_CLASSES_ROOT\*\shell\Open with Jimmi Bot" /v "" /t REG_SZ /d "Open with Jimmi Bot" /f
REG ADD "HKEY_CLASSES_ROOT\*\shell\Open with Jimmi Bot" /v "Icon" /t REG_SZ /d "imageres.dll,102" /f
REG ADD "HKEY_CLASSES_ROOT\*\shell\Open with Jimmi Bot\command" /v "" /t REG_SZ /d "cmd.exe /c ""cd /d "%%1" && start cmd.exe /k "python -m jimmi_bot.cli""""" /f

echo.
echo "Open with Jimmi Bot" has been added to the context menu.
echo Right-click on any file and select "Open with Jimmi Bot" to launch the bot in that file's directory.
pause
