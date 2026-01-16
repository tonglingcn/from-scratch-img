@echo off
REM From scratch Image Processor Windows 打包脚本
REM 用于在 Windows 系统上自动打包应用

echo ==========================================
echo   From scratch Image Processor 打包脚本
echo ==========================================

REM 检查 Python 是否安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: 未找到 Python，请先安装 Python 3.10+
    pause
    exit /b 1
)

echo [1/5] Python 版本:
python --version

REM 检查虚拟环境
if not exist "venv" (
    echo [2/5] 创建虚拟环境...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo 错误: 创建虚拟环境失败
        pause
        exit /b 1
    )
) else (
    echo [2/5] 激活虚拟环境...
)

REM 激活虚拟环境
call venv\Scripts\activate.bat

REM 检查依赖
echo [3/5] 检查依赖...
pip show pyinstaller >nul 2>&1
if %errorlevel% neq 0 (
    echo 安装依赖...
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo 错误: 依赖安装失败
        pause
        exit /b 1
    )
)

REM 检查 PyInstaller
pip show pyinstaller >nul 2>&1
if %errorlevel% neq 0 (
    echo 安装 PyInstaller...
    pip install pyinstaller
    if %errorlevel% neq 0 (
        echo 错误: PyInstaller 安装失败
        pause
        exit /b 1
    )
)

REM 清理旧的构建文件
echo [4/5] 清理旧的构建文件...
if exist "build" rmdir /s /q build
if exist "dist" rmdir /s /q dist

REM 打包应用
echo [5/5] 打包应用...
pyinstaller build.spec --clean
if %errorlevel% neq 0 (
    echo 错误: 打包失败
    pause
    exit /b 1
)

echo.
echo ==========================================
echo   打包完成！
echo ==========================================
echo.
echo 可执行文件位置: dist\FromScratchImageProcessor.exe
echo.
echo 测试运行:
echo   cd dist
echo   FromScratchImageProcessor.exe
echo.

REM 询问是否创建安装包
set /p create_installer="是否创建安装程序？(y/n): "
if /i "%create_installer%"=="y" (
    echo.
    echo 创建安装程序...
    if exist "makensis.exe" (
        makensis installer.nsi
        echo.
        echo 安装程序已创建: FromScratchImageProcessor_${APP_VERSION}_Setup.exe
    ) else (
        echo 错误: 未找到 makensis.exe
        echo 请从 https://nsis.sourceforge.io/ 下载并安装 NSIS
    )
)

echo.
pause