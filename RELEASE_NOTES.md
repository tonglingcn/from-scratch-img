# From scratch Image Processor v3.0.1 - 发布说明

## 平台支持

### Linux (Deepin/Ubuntu/Debian)
- ✅ DEB 安装包：`from-scratch-img_3.0.1_amd64.deb`
- ✅ 源码包：`From_Scratch_图片批处理工具_v3.0.1_源码.zip`

### Windows
- ✅ 安装程序：`FromScratchImageProcessor_v3.0.1_Windows_x64_Setup.exe`（需在 Windows 上编译）
- ✅ 压缩包：`FromScratchImageProcessor_v3.0.1_Windows_x64.zip`（需在 Windows 上编译）

## 文件说明

### Linux 平台

| 文件名 | 大小 | 说明 |
|--------|------|------|
| `from-scratch-img_3.0.1_amd64.deb` | 29 MB | DEB 安装包，包含所有依赖 |
| `From_Scratch_图片批处理工具_v3.0.1_源码.zip` | 2.0 MB | 源码包，包含所有源代码和文档 |

### Windows 平台

| 文件名 | 大小 | 说明 |
|--------|------|------|
| `FromScratchImageProcessor_v3.0.1_Windows_x64_Setup.exe` | ~30 MB | 安装程序（需编译） |
| `FromScratchImageProcessor_v3.0.1_Windows_x64.zip` | ~30 MB | 压缩包（需编译） |

## Windows 版本编译说明

由于当前环境是 Linux，无法直接编译 Windows 版本。需要在 Windows 系统上编译：

### 编译步骤

1. **克隆代码**
   ```bash
   git clone https://gitee.com/yngeek/heic.git
   cd heic
   ```

2. **运行打包脚本**
   ```bash
   build_windows.bat
   ```

3. **生成文件**
   - `dist\FromScratchImageProcessor.exe` - 主程序
   - 可选：使用 NSIS 创建安装程序

详细说明请参考 [Windows 打包指南](WINDOWS_BUILD.md)

## 功能特性

### 核心功能

1. **格式转换**
   - HEIC/HEIF → JPG/PNG/WebP
   - 支持 JPG/PNG/WebP 互转
   - 自定义输出质量

2. **图片压缩**
   - 5 种预设级别（邮件、文档、网页、高质量、超轻量）
   - 智能压缩算法
   - 批量处理

3. **尺寸调整**
   - 4 种调整模式（宽度、高度、百分比、预设）
   - 10 种预设尺寸（4K、2K、FHD、HD、证件照等）
   - 保持宽高比选项

4. **元数据清理**
   - 清理 EXIF 信息
   - 可选择保留拍摄日期
   - 保护隐私

5. **批量重命名**
   - 自定义前缀
   - 自动序号
   - 支持多种输出格式

6. **水印添加**
   - 文字水印（自定义内容、大小、颜色、位置、透明度）
   - 图片水印（自定义图片、大小、位置、透明度）
   - 独立控制文字和图片水印参数

### 高级特性

- ✅ 多功能组合处理
- ✅ 自动修复损坏的 PNG 文件
- ✅ 拖拽文件支持
- ✅ 多线程并发处理（1-8 线程）
- ✅ 实时进度显示
- ✅ 现代化深色主题界面
- ✅ 配置持久化
- ✅ 详细日志记录

## 系统要求

### Linux
- Deepin 20/23/25
- Ubuntu 20.04/22.04/24.04
- Debian 11/12
- 其他基于 Debian 的发行版
- 4GB RAM
- 100MB 可用磁盘空间

### Windows
- Windows 10/11 (64-bit)
- 4GB RAM
- 100MB 可用磁盘空间

## 安装说明

### Linux (DEB 包)
```bash
sudo dpkg -i from-scratch-img_3.0.1_amd64.deb
```

### Windows
双击运行 `FromScratchImageProcessor_v3.0.1_Windows_x64_Setup.exe`

## 许可证

- **开源版本**：GPLv3
- **商业使用**：需要购买商业许可证

详细信息请参考 [商业许可证](COMMERCIAL_LICENSE.md)

## 更新日志

### v3.0.1 (2026-01-13)

**新增功能**：
- ✅ 图片水印文件检测和修复功能
  - 自动检测图片文件是否可以正常打开
  - 如果可以打开，重新保存图片以清理可能的元数据问题
  - 支持 PNG 和 JPG 格式
- ✅ 自动修复机制
  - 当所有打开方法都失败时，自动尝试修复图片文件
  - 修复后的文件会保存到用户的桌面（~/Desktop/xxx_fixed.ext）
  - 提供详细的修复说明
- ✅ UI 层面的验证功能
  - 选择图片时立即验证
  - 检查图片尺寸（警告尺寸过小的图片）
  - 检查图片格式（JPG 格式提示不支持透明背景）
  - 验证图片是否可以正常打开
- ✅ 用户友好的提示
  - JPG 格式提示：JPG 格式不支持透明背景，水印会有白色背景。建议使用 PNG 格式以获得最佳效果。
  - 图片损坏提示：水印图片的 ICC 配置文件损坏，系统将尝试自动修复此问题。

**改进**：
- ✅ 增强水印图片的兼容性和稳定性
- ✅ 提供更友好的错误信息和修复建议

### v3.0.0 (2026-01-08)

**新增功能**：
- ✅ 支持多种输入格式（HEIC/HEIF/JPG/PNG/WebP）
- ✅ 图片压缩功能
- ✅ 尺寸调整功能
- ✅ 元数据清理功能
- ✅ 批量重命名功能
- ✅ 水印添加功能
- ✅ 多功能组合处理
- ✅ 自动修复损坏的 PNG 文件
- ✅ 现代化深色主题界面

**改进**：
- ✅ 更新软件名称为 "From scratch Image Processor"
- ✅ 优化处理流程（压缩→尺寸→元数据→水印→重命名）
- ✅ 改进错误处理和日志记录
- ✅ 添加 Windows 平台支持

**修复**：
- ✅ 修复 PNG 文件兼容性问题
- ✅ 修复参数传递错误
- ✅ 修复 DEB 包依赖字段位置
- ✅ 修复版权信息不一致

## 联系方式

- **作者**：kookboy
- **邮箱**：gfbbs@126.com
- **项目地址**：https://gitee.com/yngeek/heic
- **许可证**：GPLv3

## 致谢

感谢以下开源项目：

- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter)
- [tkinterdnd2](https://github.com/pmgagne/tkinterdnd2)
- [Pillow](https://github.com/python-pillow/Pillow)
- [Pillow-HEIF](https://github.com/bigcat88/pillow_heif)
- [PyInstaller](https://github.com/pyinstaller/pyinstaller)
- [NSIS](https://nsis.sourceforge.io/)

---

**发布日期**：2026年1月13日
**版本**：v3.0.1
**平台**：Linux (Deepin/Ubuntu/Debian), Windows 10/11