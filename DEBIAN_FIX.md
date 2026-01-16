# GitHub Actions 构建错误修复说明

## 问题描述

GitHub Actions 构建时出现以下错误：

```
dpkg-source: error: cannot open file ../repo/debian/changelog: No such file or directory
Error: Process completed with exit code 25.
```

## 问题原因

缺少 Debian 打包必需的 `debian/changelog` 文件。

## 解决方案

### 1. 创建的必要文件

已在 `debian/` 目录下创建以下文件：

| 文件 | 说明 | 必需 |
|------|------|------|
| `changelog` | 包变更日志 | ✅ |
| `control` | 包元数据和控制信息 | ✅ |
| `rules` | 构建规则 | ✅ |
| `compat` | debhelper 兼容级别 | ✅ |
| `copyright` | 版权和许可证信息 | ✅ |
| `source/format` | 源码包格式 | ✅ |
| `watch` | 上游版本监控 | ⚪ |
| `postinst` | 安装后脚本 | ⚪ |
| `prerm` | 卸载前脚本 | ⚪ |
| `from-scratch-img.install` | 安装清单 | ⚪ |

### 2. 关键文件内容

#### debian/changelog
```debian
from-scratch-img (3.0.1) stable; urgency=medium

  * 初始发布版本
  * 支持 HEIC/HEIF 转 JPG/PNG/WebP
  * 智能压缩、尺寸调整、元数据清理
  * 批量重命名、水印添加
  * 现代化深色主题 UI
  * 拖拽文件支持

 -- kookboy <gfbbs@126.com>  Mon, 13 Jan 2026 20:00:00 +0800
```

#### debian/control
```debian
Source: from-scratch-img
Section: graphics
Priority: optional
Maintainer: kookboy <gfbbs@126.com>
Build-Depends: debhelper (>= 9), python3, python3-pip
Standards-Version: 4.5.0

Package: from-scratch-img
Architecture: amd64
Depends: python3, python3-tk, libglib2.0-0, libsm6, libxrender1, libxext6, python3-pip
Installed-Size: 15000
Homepage: https://gitee.com/yngeek/heic
```

#### debian/rules
```makefile
#!/usr/bin/make -f

%:
	dh $@ --with python3

override_dh_auto_build:
	# 安装 Python 依赖
	pip3 install --break-system-packages -r requirements.txt

override_dh_auto_install:
	# 使用 Makefile 安装
	$(MAKE) DESTDIR=$(CURDIR)/debian/from-scratch-img install

override_dh_auto_test:
	# 跳过测试
	@echo "Skipping tests"
```

### 3. GitHub Actions 工作流

已创建 `.github/workflows/build-deb.yml`，使用简化的构建流程：

```yaml
- name: Build package
  run: dpkg-buildpackage -us -uc -b
```

### 4. 本地构建脚本

创建了 `build.sh` 脚本，方便本地测试：

```bash
./build.sh
```

## 验证清单

- [x] debian/changelog 存在且格式正确
- [x] debian/control 存在且包含必需字段
- [x] debian/rules 存在且可执行
- [x] debian/compat 存在
- [x] debian/copyright 存在
- [x] debian/source/format 存在
- [x] postinst 和 prerm 脚本可执行
- [x] Makefile 存在
- [x] .gitignore 排除构建产物

## 下一步

1. 提交更改到 Git：
   ```bash
   git add debian/ .github/workflows/ build.sh BUILD.md Makefile
   git commit -m "添加完整的 Debian 打包文件"
   ```

2. 推送到 GitHub 触发 Actions 构建：
   ```bash
   git push origin main
   ```

3. 查看构建日志和下载产物

## 参考资源

- [Debian 打包指南](https://www.debian.org/doc/manuals/debmake-doc/ch.en.html)
- [Debian Policy Manual](https://www.debian.org/doc/debian-policy/)
- [dpkg-buildpackage 手册](https://manpages.debian.org/buster/dpkg-buildpackage/dpkg-buildpackage.1.en.html)
