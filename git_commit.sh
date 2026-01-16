#!/bin/bash
# Git 提交脚本 - From scratch Image Processor v3.0.0

echo "=========================================="
echo "  Git 提交准备脚本"
echo "=========================================="

# 1. 查看当前状态
echo ""
echo "[1/5] 查看 Git 状态..."
git status

# 2. 添加所有修改的文件
echo ""
echo "[2/5] 添加所有修改的文件..."
git add -A

# 3. 查看暂存的更改
echo ""
echo "[3/5] 查看暂存的更改..."
git status

# 4. 跳过更改摘要（文件太多）
echo ""
echo "[4/5] 跳过更改摘要（文件太多）..."

# 5. 提交更改
echo ""
echo "[5/5] 提交更改..."
git commit -m "v3.0.0: 重命名为 From scratch Image Processor，新增多功能支持

## 主要更新

### 软件名称
- 重命名为 'From scratch Image Processor'
- 更新版权信息为 '(From scratch)'
- 更新邮箱为 gfbbs@126.com

### 新增功能
- 图片压缩功能（5种预设级别）
- 尺寸调整功能（4种模式 + 10种预设）
- 元数据清理功能（保护隐私）
- 批量重命名功能（自定义前缀 + 序号）
- 水印添加功能（文字和图片，独立控制）
- 多功能组合处理

### 技术改进
- 自动修复损坏的 PNG 文件（移除有问题的 chunk）
- 新增 image_utils.py 通用工具模块
- 优化处理流程（压缩→尺寸→元数据→水印→重命名）
- 扩展输入格式支持（JPG/PNG/WebP）
- 修复参数传递错误
- 改进错误处理和日志记录

### 文档更新
- 更新 README.md（添加 Windows 版本说明）
- 更新 LICENSE（GPLv3 许可证）
- 新增 COMMERCIAL_LICENSE.md（商业许可证）
- 新增 商业报告.md（商业计划）
- 新增 RELEASE_NOTES.md（发布说明）
- 新增 WINDOWS_BUILD.md（Windows 打包指南）
- 新增 WINDOWS_USER_MANUAL.md（Windows 用户手册）
- 新增 installer.nsi（NSIS 安装脚本）
- 新增 build_windows.bat（Windows 打包脚本）
- 新增 icons/icon.ico（Windows 图标）
- 更新 debian/control.simple（中文描述，更新邮箱）
- 更新 Makefile（修复 DEB 构建问题）
- 更新 start.sh（更新应用名称）

### DEB 包
- 修复 Installed-Size 字段位置
- 更新包名为 from-scratch-img
- 更新描述为中文
- 更新维护者邮箱

### 许可证
- 开源版本：GPLv3
- 商业版本：提供商业许可证选项

## 发布文件
- from-scratch-img_3.0.0_amd64.deb (29 MB)
- From_Scratch_图片批处理工具_v3.0.0_源码.zip (31 MB)"

echo ""
echo "=========================================="
echo "  提交完成！"
echo "=========================================="
echo ""
echo "推送到远程仓库："
echo "  git push origin master"
echo ""