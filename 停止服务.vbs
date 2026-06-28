' 设计学文献综述工作台 — 停止后台服务
' 双击此文件即可停止所有 Streamlit 后台服务
Option Explicit

Dim objShell, objWMI, colProcesses, objProcess, strResult
Dim iKillCount

strResult = ""
iKillCount = 0

Set objShell = CreateObject("WScript.Shell")

' 方法1：通过 taskkill 停止 streamlit 相关进程
On Error Resume Next
objShell.Run "cmd /c taskkill /F /IM streamlit.exe >nul 2>&1", 0, True
If Err.Number = 0 Then iKillCount = 1
On Error Goto 0

' 方法2：通过 wmic 查找并停止占用 8501 端口的进程（备用）
On Error Resume Next
Set objWMI = GetObject("winmgmts:\\.\root\cimv2")
Set colProcesses = objWMI.ExecQuery("SELECT * FROM Win32_Process WHERE CommandLine LIKE '%streamlit%'")
For Each objProcess in colProcesses
    objProcess.Terminate
    iKillCount = iKillCount + 1
Next
On Error Goto 0

If iKillCount > 0 Then
    MsgBox "服务已停止。", vbInformation, "设计学文献综述工作台"
Else
    MsgBox "未检测到正在运行的服务。", vbInformation, "设计学文献综述工作台"
End If
