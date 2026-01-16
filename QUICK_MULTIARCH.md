# 🚀 多架构编译快速参考

## ✅ 已完成的修改

- ✅ `debian/control`: `Architecture: amd64` → `any`
- ✅ `debian/rules`: 简化构建配置
- ✅ 删除 `debian/compat`
- ✅ 添加 3 个 GitHub Actions 工作流
- ✅ 添加测试脚本和文档

## 📦 支持的架构

| 架构 | 平台 |
|------|------|
| amd64 | Intel/AMD 64位 |
| arm64 | Raspberry Pi 4, Apple Silicon |
| armhf | Raspberry Pi 3/2/Zero |

## 🚀 推送并构建

```bash
cd /home/deepin/Desktop/heic-master/heic-master

git push origin main
```

推送后 GitHub Actions 会自动构建所有架构。

## 📖 文档

- `MULTI_ARCH_SUMMARY.md` - 总结文档
- `MULTI_ARCH_BUILD.md` - 详细指南
- `test_multiarch.sh` - 测试脚本

## 🔗 GitHub Actions

访问：https://github.com/tonglingcn/from-scratch-img/actions
