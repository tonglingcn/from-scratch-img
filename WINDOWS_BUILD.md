# Windows 版本打包指南

## 前提条件

1. **Windows 系统**（Windows 10/11）
2. **Python 3.10+**（推荐 3.12）
3. **Git**（用于克隆代码）

## 打包步骤

### 1. 克隆代码

```bash
git clone https://gitee.com/yngeek/heic.git
cd heic
```

### 2. 创建虚拟环境

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
pip install pyinstaller
```

### 4. 打包应用

```bash
pyinstaller build.spec --clean
```

打包完成后，可执行文件位于 `dist\FromScratchImageProcessor.exe`

### 5. 测试运行

```bash
cd dist
FromScratchImageProcessor.exe
```

## 打包配置说明

### build.spec 配置

- **可执行文件名**：`FromScratchImageProcessor.exe`
- **图标**：`icons/icon.ico`（已包含多种尺寸）
- **控制台**：隐藏（`console=False`）
- **单文件模式**：所有依赖打包到一个 exe 文件中
- **UPX 压缩**：启用（减小文件体积）

### 包含的依赖

- customtkinter（GUI 框架）
- Pillow + Pillow-HEIF（图像处理）
- tkinterdnd2（拖拽支持）
- 其他 Python 标准库

## 打包后的文件

### 主程序
- `dist\FromScratchImageProcessor.exe` - 主可执行文件

### 可选：创建安装包

使用 NSIS 或 Inno Setup 创建安装程序：

#### 使用 NSIS 创建安装程序

1. 创建 `installer.nsi` 文件：

```nsis
!define APP_NAME "From scratch Image Processor"
!define APP_VERSION "3.0.0"
!define APP_PUBLISHER "kookboy"

Name "${APP_NAME} v${APP_VERSION}"
OutFile "FromScratchImageProcessor_${APP_VERSION}_Setup.exe"
InstallDir "$PROGRAMFILES\${APP_NAME}"
RequestExecutionLevel admin

Section "Main"
    SetOutPath $INSTDIR
    File /r "dist\*"
    WriteUninstaller "$INSTDIR\Uninstall.exe"
SectionEnd

Section "Uninstall"
    Delete $INSTDIR\Uninstall.exe
    RMDir /r "$INSTDIR"
SectionEnd
```

2. 编译安装程序：

```bash
makensis installer.nsi
```

## Windows 系统要求

### 最低要求
- Windows 10 (64-bit)
- 4GB RAM
- 100MB 可用磁盘空间

### 推荐配置
- Windows 11 (64-bit)
- 8GB RAM
- SSD 硬盘

## 已知问题

1. **Windows Defender 可能误报**
   - 打包后的 exe 可能被 Windows Defender 误报为病毒
   - 解决方案：添加到白名单或使用代码签名

2. **杀毒软件拦截**
   - 某些杀毒软件可能拦截未签名的 exe 文件
   - 解决方案：添加到白名单或申请代码签名证书

## 代码签名（可选）

如果需要避免 Windows Defender 误报，可以申请代码签名证书：

1. 购买代码签名证书（如 DigiCert, Sectigo 等）
2. 使用 signtool 签名工具：
   
```bash
signtool sign /f certificate.pfx /p password dist\FromScratchImageProcessor.exe
```

## 发布清单

### 发布文件

1. **FromScratchImageProcessor_v3.0.0_Windows_x64.zip**
   - 包含：`FromScratchImageProcessor.exe`
   - 大小：约 30-40 MB
   - 说明：独立可执行文件，无需安装

2. **FromScratchImageProcessor_v3.0.0_Windows_x64_Setup.exe**（可选）
   - 包含：安装程序
   - 大小：约 30-40 MB
   - 说明：带安装向导的安装包

### 发布说明

```
From scratch Image Processor v3.0.0 for Windows

系统要求：
- Windows 10/11 (64-bit)
- 4GB RAM
- 100MB 可用磁盘空间

安装方法：
1. 解压 FromScratchImageProcessor_v3.0.0_Windows_x64.zip
2. 双击 FromScratchImageProcessor.exe 运行
3. 或运行安装程序 FromScratchImageProcessor_v3.0.0_Windows_x64_Setup.exe

功能特性：
- 批量转换 HEIC/HEIF 为 JPG/PNG/WebP
- 智能压缩，支持多种预设级别
- 多种模式调整图片尺寸
- 清理 EXIF 元数据，保护隐私
- 批量重命名，支持自定义模式
- 添加文字或图片水印
- 现代化深色主题界面
- 支持拖拽文件

注意事项：
- 首次运行可能被 Windows Defender 误报，请添加到白名单
- 建议使用 SSD 硬盘以提高性能
- 处理大量文件时建议关闭其他程序

版权信息：
Copyright (c) 2026 kookboy (From scratch)
许可证：GPLv3
```

## 故障排除

### 打包失败

**问题**：`ModuleNotFoundError: No module named 'xxx'`

**解决**：
```bash
pip install -r requirements.txt
```

**问题**：`RecursionError`

**解决**：在 build.spec 中添加更多排除项

### 运行失败

**问题**：`无法定位程序输入点 xxx.dll`

**解决**：确保所有依赖都正确安装

**问题**：程序闪退

**解决**：在 build.spec 中设置 `console=True` 查看错误信息

## 联系方式

- 作者：kookboy
- 邮箱：gfbbs@126.com
- 项目地址：https://gitee.com/yngeek/heic