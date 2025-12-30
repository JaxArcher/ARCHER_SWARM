
Set WshShell = WScript.CreateObject("WScript.Shell")
Set Shortcut = WshShell.CreateShortcut("C:\Users\colby\Desktop\ARCHER Assistant.lnk")
Shortcut.TargetPath = "D:\ARCHER_SWARM\launch_archer.bat"
Shortcut.WorkingDirectory = "D:\ARCHER_SWARM"
Shortcut.Description = "Launch ARCHER AI Assistant"
Shortcut.IconLocation = "D:\ARCHER_SWARM/assets/archer_icon.ico"
Shortcut.Save
