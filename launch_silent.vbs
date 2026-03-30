' Launches the AI Desktop Assistant silently (no console window)
Set WshShell = CreateObject("WScript.Shell")
ProjectDir = "d:\PROJECTS\working-major project\AI Powered Desktop Assisstant\AI Powered Desktop Assisstant-01"
WshShell.CurrentDirectory = ProjectDir
' 0 = hidden window, False = don't wait for it to finish
WshShell.Run "cmd /c """ & ProjectDir & "\launch.bat""", 0, False
