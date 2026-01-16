# 多架构编译指南

## 📋 概述

本项目已配置支持多架构编译，可生成适用于以下架构的 Debian 包：

- **amd64** - 64位 x86_64（Intel/AMD 处理器）
- **i386** - 32位 x86（旧版处理器）
- **arm64** - 64位 ARM（Raspberry Pi 4, Apple Silicon 等）
- **armhf** - 32位 ARM（Raspberry Pi 3 及以下）

---

## 🔧 已修改的文件

### 1. `debian/control`
- ✅ 将 `Architecture: amd64` 改为 `Architecture: any`
- ✅ 添加 `${python3:Depends}` 自动依赖
- ✅ 更新到 `debhelper-compat (= 13)`
- ✅ 添加 VCS 信息

### 2. `debian/rules`
- ✅ 添加 pybuild 支持
- ✅ 添加硬编码安全选项
- ✅ 修复 pip3 安装命令

### 3. GitHub Actions 工作流

已创建三个不同的工作流：

| 工作流文件 | 说明 | 推荐度 |
|-----------|------|--------|
| `build-recommended.yml` | **推荐**：原生+Docker 混合构建 | ⭐⭐⭐⭐⭐ |
| `build-multiarch.yml` | 完全使用 Docker 多架构构建 | ⭐⭐⭐⭐ |
| `build-deb-simple.yml` | 简化版多架构构建 | ⭐⭐⭐ |

---

## 🚀 使用方法

### 方法 1：使用推荐工作流（推荐）

直接推送代码到 GitHub，`build-recommended.yml` 会自动触发：

```bash
git add .
git commit -m "启用多架构编译"
git push origin main
```

### 方法 2：手动触发

访问 GitHub 仓库的 **Actions** 页面，选择：
- `Build Debian Package (Recommended - All Arch)`
- 点击 `Run workflow` 按钮

### 方法 3：本地构建

#### 构建当前架构
```bash
dpkg-buildpackage -us -uc -b
```

#### 构建 amd64 包
```bash
dpkg-buildpackage -us -uc -b -aamd64
```

#### 构建 arm64 包（需要交叉编译工具链）
```bash
sudo dpkg --add-architecture arm64
sudo apt-get update
sudo apt-get install crossbuild-essential-arm64
dpkg-buildpackage -us -uc -b -aarm64
```

---

## 📦 构建产物

构建完成后，会生成以下文件：

```
../*.deb                    # 二进制包
../*.buildinfo            # 构建信息
../*.changes              # 变更记录
```

文件命名示例：
```
from-scratch-img_3.0.1_amd64.deb
from-scratch-img_3.0.1_arm64.deb
from-scratch-img_3.0.1_armhf.deb
```

---

## 🔍 验证包信息

### 查看包信息
```bash
dpkg -I from-scratch-img_3.0.1_amd64.deb
```

### 查看包内容
```bash
dpkg -c from-scratch-img_3.0.1_amd64.deb
```

### 检查架构
```bash
dpkg --field from-scratch-img_3.0.1_amd64.deb Architecture
```

---

## 🐳 Docker 交叉编译

### 构建 ARM64 包
```bash
docker run --rm \
  --platform linux/arm64 \
  -v $(pwd):/build \
  -w /build \
  -e DEBIAN_FRONTEND=noninteractive \
  arm64v8/debian:bullseye \
  bash -c "
    apt-get update && \
    apt-get install -y build-essential debhelper-compat devscripts dpkg-dev python3 python3-pip && \
    dpkg-buildpackage -us -uc -b
  "
```

### 构建 ARMHF 包
```bash
docker run --rm \
  --platform linux/arm/v7 \
  -v $(pwd):/build \
  -w /build \
  -e DEBIAN_FRONTEND=noninteractive \
  arm32v7/debian:bullseye \
  bash -c "
    apt-get update && \
    apt-get install -y build-essential debhelper-compat devscripts dpkg-dev python3 python3-pip && \
    dpkg-buildpackage -us -uc -b
  "
```

---

## 📊 工作流对比

### build-recommended.yml（推荐）
**优点**：
- 原生构建最快、最可靠
- Docker 交叉编译支持 ARM
- 自动合并所有架构包
- 详细的构建摘要

**构建时间**：约 5-10 分钟

### build-multiarch.yml（Docker）
**优点**：
- 完全使用 Docker，环境一致
- 支持所有架构
- 不依赖宿主机环境

**构建时间**：约 10-15 分钟

### build-deb-simple.yml（简化）
**优点**：
- 配置简单
- 易于理解

**缺点**：
- 交叉编译可能失败
- 降级到源码包

---

## ⚠️ 注意事项

1. **Python 依赖**：本包是纯 Python 应用，理论上可在任何有 Python3 的架构上运行

2. **GUI 依赖**：
   - `python3-tk`：Tkinter GUI 支持
   - `libglib2.0-0`：GLib 库
   - `libsm6`, `libxrender1`, `libxext6`：X11 图形库

3. **交叉编译限制**：
   - 某些架构的交叉编译可能不稳定
   - 如失败，会自动降级到源码包构建

4. **签名**：
   - 当前配置使用 `-us -uc`，不签名
   - 正式发布前应使用 `-sa -kKEYID` 签名

---

## 🎯 下一步

1. ✅ 修改已保存
2. 🚀 推送到 GitHub 触发构建
3. ⏳ 等待 GitHub Actions 完成
4. 📦 下载对应架构的 .deb 包
5. 🧪 测试安装

---

## 📖 相关资源

- [Debian Policy Manual](https://www.debian.org/doc/debian-policy/)
- [Debian Multiarch HOWTO](https://wiki.debian.org/Multiarch/HOWTO)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)
