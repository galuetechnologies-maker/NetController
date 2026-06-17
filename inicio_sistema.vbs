Set WshShell = CreateObject("WScript.Shell")
' Le damos 10 segundos a la PC para que conecte la red
WScript.Sleep 10000 
' Ejecutamos el agente normal (py) pero de forma 100% invisible (el 0 final)
WshShell.Run "cmd /c py C:\NetController\agente_cliente.py", 0, False