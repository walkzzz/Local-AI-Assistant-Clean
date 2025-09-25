Dim objShell, objFSO, strScriptDir, strBatFile

' 获取脚本所在目录
Set objFSO = CreateObject("Scripting.FileSystemObject")
strScriptDir = objFSO.GetParentFolderName(WScript.ScriptFullName)
strBatFile = strScriptDir & "\autostart_windows.bat"

' 静默执行批处理文件（不显示命令行窗口）
Set objShell = CreateObject("WScript.Shell")
objShell.Run """" & strBatFile & """", 0, False

' 显示启动通知（可选）
objShell.Popup "🚀 Local AI Assistant 正在后台启动...", 3, "AI Assistant", 64