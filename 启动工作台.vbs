' 设计学文献综述工作台 - 一键启动
' 双击此文件即可启动，浏览器自动打开
' 要停止服务，请双击 "停止服务.vbs"
Option Explicit

Dim objShell, objFSO, strScriptDir, strStreamlitDir, strCmd, i
Dim objHTTP, bReady

Set objShell = CreateObject("WScript.Shell")
Set objFSO = CreateObject("Scripting.FileSystemObject")

' 获取脚本所在目录
strScriptDir = objFSO.GetParentFolderName(WScript.ScriptFullName)

' 确保 Streamlit 配置文件存在
strStreamlitDir = objShell.ExpandEnvironmentStrings("%USERPROFILE%") & "\.streamlit"
If Not objFSO.FolderExists(strStreamlitDir) Then
    objFSO.CreateFolder(strStreamlitDir)
End If
If Not objFSO.FileExists(strStreamlitDir & "\credentials.toml") Then
    Dim objFile
    Set objFile = objFSO.CreateTextFile(strStreamlitDir & "\credentials.toml", True)
    objFile.WriteLine "[general]"
    objFile.WriteLine "email = " & Chr(34) & Chr(34)
    objFile.Close
End If
If Not objFSO.FileExists(strStreamlitDir & "\config.toml") Then
    Dim objFile2
    Set objFile2 = objFSO.CreateTextFile(strStreamlitDir & "\config.toml", True)
    objFile2.WriteLine "[browser]"
    objFile2.WriteLine "gatherUsageStats = false"
    objFile2.Close
End If

' 检查服务是否已在运行
On Error Resume Next
Set objHTTP = CreateObject("MSXML2.ServerXMLHTTP")
objHTTP.SetTimeouts 3000, 3000, 3000, 3000
objHTTP.Open "GET", "http://localhost:8501", False
objHTTP.Send
If Err.Number = 0 Then
    objShell.Run "http://localhost:8501"
    WScript.Quit 0
End If
On Error Goto 0

' 在后台启动 Streamlit 服务
strCmd = "cmd /c cd /d " & Chr(34) & strScriptDir & Chr(34) & " && streamlit run streamlit_app.py"
objShell.Run strCmd, 0, False

' 等待服务就绪，最多等 30 秒
bReady = False
For i = 1 To 30
    WScript.Sleep 1000
    On Error Resume Next
    Set objHTTP = CreateObject("MSXML2.ServerXMLHTTP")
    objHTTP.SetTimeouts 2000, 2000, 2000, 2000
    objHTTP.Open "GET", "http://localhost:8501", False
    objHTTP.Send
    If Err.Number = 0 Then
        bReady = True
        Exit For
    End If
    On Error Goto 0
Next

If bReady Then
    objShell.Run "http://localhost:8501"
Else
    MsgBox "服务启动超时，请检查：" & vbCrLf & vbCrLf & _
           "1. Python 是否已安装" & vbCrLf & _
           "2. 依赖是否已安装（运行 安装依赖.bat）" & vbCrLf & _
           "3. 端口 8501 是否被占用" & vbCrLf & vbCrLf & _
           "如需查看详细错误，请运行 启动文献综述工作台.bat", _
           vbCritical, "启动失败 - 设计学文献综述工作台"
End If
