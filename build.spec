# -*- mode: python ; coding: utf-8 -*-

"""
PyInstaller 打包配置文件
用于将 HEIC 转换器打包为独立可执行文件
支持 Linux 和 Windows 平台
"""

import os
import sys

block_cipher = None

# 检测操作系统
is_windows = sys.platform.startswith('win')

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('icons', 'icons'),  # 包含图标目录
    ],
    hiddenimports=[
        'customtkinter',
        'PIL',
        'PIL._tkinter_finder',
        'pillow_heif',
        'pillow_heif.heif',
        'tkinterdnd2',
        'tkinterdnd2.tkdnd',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib',
        'numpy',
        'scipy',
        'pandas',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# Windows 图标
if is_windows:
    # 尝试找到 .ico 文件
    icon_path = None
    for icon_file in ['icons/icon.ico', 'icons/256x256.png']:
        if os.path.exists(icon_file):
            icon_path = icon_file
            break
else:
    # Linux 图标
    icon_path = 'icons/256x256.png' if os.path.exists('icons/256x256.png') else None

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='FromScratchImageProcessor' if is_windows else 'heic-converter',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # 不显示控制台窗口
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=icon_path,
)