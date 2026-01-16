; From scratch Image Processor NSIS 安装脚本
; 用于创建 Windows 安装程序

!define APP_NAME "From scratch Image Processor"
!define APP_VERSION "3.0.0"
!define APP_PUBLISHER "kookboy"
!define APP_URL "https://gitee.com/yngeek/heic"

; 安装程序配置
Name "${APP_NAME} v${APP_VERSION}"
OutFile "FromScratchImageProcessor_${APP_VERSION}_Setup.exe"
InstallDir "$PROGRAMFILES\${APP_NAME}"
RequestExecutionLevel admin
Icon "icons\icon.ico"
UninstallIcon "icons\icon.ico"

; 页面设置
Page license
Page directory
Page instfiles
Page finish

UninstPage uninstConfirm
UninstPage instfiles

; 许可协议
LicenseData "LICENSE"

; 安装程序语言
!insertmacro MUI_LANGUAGE "SimpChinese"

; 安装部分
Section "Main" SecMain
    SectionIn RO
    
    ; 设置输出目录
    SetOutPath $INSTDIR
    
    ; 复制主程序文件
    File /r "dist\*"
    
    ; 创建桌面快捷方式
    CreateShortCut "$DESKTOP\${APP_NAME}.lnk" \
        "$INSTDIR\FromScratchImageProcessor.exe" \
        "" \
        "" \
        "" \
        "$INSTDIR\icons\icon.ico"
    
    ; 创建开始菜单快捷方式
    CreateDirectory "$SMPROGRAMS\${APP_NAME}"
    CreateShortCut "$SMPROGRAMS\${APP_NAME}\${APP_NAME}.lnk" \
        "$INSTDIR\FromScratchImageProcessor.exe" \
        "" \
        "" \
        "" \
        "$INSTDIR\icons\icon.ico"
    CreateShortCut "$SMPROGRAMS\${APP_NAME}\卸载.lnk" \
        "$INSTDIR\Uninstall.exe"
    
    ; 写入卸载信息
    WriteUninstaller "$INSTDIR\Uninstall.exe"
    
    ; 注册表项（用于添加/删除程序）
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" \
        "DisplayName" "${APP_NAME}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" \
        "DisplayVersion" "${APP_VERSION}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" \
        "Publisher" "${APP_PUBLISHER}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" \
        "UninstallString" "$INSTDIR\Uninstall.exe"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" \
        "URLInfoAbout" "${APP_URL}"
    WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" \
        "NoModify" 1
    WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" \
        "NoRepair" 1
SectionEnd

; 卸载部分
Section "Uninstall"
    ; 删除文件
    Delete $DESKTOP\${APP_NAME}.lnk
    RMDir /r "$SMPROGRAMS\${APP_NAME}"
    RMDir /r "$INSTDIR"
    
    ; 删除注册表项
    DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}"
SectionEnd