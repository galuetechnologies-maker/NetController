Dim WshShell
Set WshShell = CreateObject("WScript.Shell")
WshShell.Run "cmd /c start /b pythonw.exe C:\NetController\guardian.pyw", 0, False
Set WshShell = Nothing