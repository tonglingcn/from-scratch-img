# 构建说明

## 本地构建 Debian 包

### 前置要求

```bash
sudo apt-get update
sudo apt-get install -y build-essential debhelper devscripts dpkg-dev python3 python3-pip
```

### 快速构建

```bash
# 使用构建脚本
./build.sh
```

### 手动构建

```bash
# 构建二进制包（不构建源码包）
dpkg-buildpackage -us -uc -b

# 构建源码包和二进制包
dpkg-buildpackage -us -uc

# 清理构建文件
fakeroot debian/rules clean
```

### 安装构建的包

```bash
# 安装
sudo dpkg -i ../from-scratch-img_3.0.1_amd64.deb

# 如果有依赖问题
sudo apt-get install -f
```

## GitHub Actions 自动构建

项目配置了 GitHub Actions 工作流，会在以下情况自动构建：

- 推送到 `main` 或 `master` 分支
- 推送标签（如 `v3.0.1`）
- 创建 Pull Request

构建产物会自动上传到 Actions Artifacts。

## Debian 打包文件结构

```
debian/
├── changelog        # 变更日志（必需）
├── control          # 包元数据（必需）
├── rules            # 构建规则（必需）
├── compat           # debhelper 兼容级别（必需）
├── copyright        # 版权信息（必需）
├── watch            # 上游版本监控（可选）
├── source/
│   └── format       # 源码包格式（必需）
├── postinst         # 安装后脚本
├── prerm            # 卸载前脚本
└── from-scratch-img.install  # 安装清单
```

## 常见问题

### 错误：dpkg-source: error: cannot open file debian/changelog

**解决方法**：确保 `debian/changelog` 文件存在且格式正确。

### 错误：缺少依赖

**解决方法**：
```bash
sudo apt-get build-dep .
```

### 错误：无法识别的包格式

**解决方法**：检查 `debian/source/format` 文件，确保为 `3.0 (native)`。

## 本地测试

```bash
# 安装到临时目录
DESTDIR=/tmp/test-install dpkg-deb -x from-scratch-img_3.0.1_amd64.deb /tmp/test-install

# 检查安装的文件
find /tmp/test-install
```
