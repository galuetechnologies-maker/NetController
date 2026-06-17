Set WshShell = CreateObject("WScript.Shell")
WshShell.Run "pythonw.exe C:\NetController\agente_cliente.py", 0, False
Set WshShell = Nothing