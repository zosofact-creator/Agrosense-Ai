Option Explicit

Dim WshShell, fso, attempts, isHealthy, cmd

Set WshShell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")

Dim projectDir, pythonwPath
' The folder this file sits in, so the project can live anywhere.
projectDir = fso.GetParentFolderName(WScript.ScriptFullName)
WshShell.CurrentDirectory = projectDir

pythonwPath = "C:\Python314\pythonw.exe"
If Not fso.FileExists(pythonwPath) Then
    pythonwPath = "pythonw.exe"
End If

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

If Not isHealthy Then
    cmd = """" & pythonwPath & """ """ & projectDir & "\server.py"""
    WshShell.Run cmd, 0, False
    
    For attempts = 1 To 10
        WScript.Sleep 500
        If CheckHealth() Then
            isHealthy = True
            Exit For
        End If
    Next
End If

WshShell.Run "http://localhost:8080/pages/dashboard.html", 1, False

Set WshShell = Nothing
Set fso = Nothing
