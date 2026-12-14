Option Explicit

Dim WshShell, fso, attempts, isHealthy, cmd, runRes

Set WshShell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")

Dim projectDir, pythonwPath
projectDir = "c:\Users\bichu\Downloads\agrosense-ai"
WshShell.CurrentDirectory = projectDir

pythonwPath = "C:\Python314\pythonw.exe"

Function CheckHealth()
    CheckHealth = False
    On Error Resume Next
    Dim http
    Set http = CreateObject("MSXML2.ServerXMLHTTP.6.0")
    http.Open "GET", "http://127.0.0.1:8080/api/health", False
    http.setTimeouts 800, 800, 800, 800
    http.Send ""
    If Err.Number = 0 Then
        If http.Status = 200 Then
            CheckHealth = True
        End If
    End If
    Set http = Nothing
    Err.Clear
    On Error GoTo 0
End Function

isHealthy = CheckHealth()
WScript.Echo "Initial isHealthy: " & isHealthy

If Not isHealthy Then
    cmd = """" & pythonwPath & """ """ & projectDir & "\server.py"""
    WScript.Echo "Running cmd: " & cmd
    runRes = WshShell.Run(cmd, 0, False)
    WScript.Echo "Run return code: " & runRes
    
    For attempts = 1 To 10
        WScript.Sleep 500
        WScript.Echo "Poll attempt " & attempts & "..."
        If CheckHealth() Then
            WScript.Echo "Server became healthy on attempt " & attempts & "!"
            isHealthy = True
            Exit For
        End If
    Next
End If

WScript.Echo "Final isHealthy: " & isHealthy
