# 🚀 快速上传到 GitHub

## 当前状态

✅ Git 仓库已初始化
✅ 所有文件已提交到本地仓库
✅ 63 个文件，10,377 行代码

## 下一步：添加远程仓库并推送

### 步骤 1: 在 GitHub 上创建仓库

1. 访问：https://github.com/new
2. 填写仓库信息：
   - **仓库名称**：建议使用 `heic-converter` 或 `from-scratch-img`
   - **描述**：From scratch 图片批处理工具 v3.0.1 - 支持 HEIC 转换、压缩、尺寸调整、元数据清理、重命名和水印添加
   - **可见性**：Public（公开）或 Private（私有）
   - **不要勾选**：Initialize this repository with a README, Add .gitignore, Choose a license

3. 点击 **Create repository**

### 步骤 2: 添加远程仓库并推送

复制 GitHub 提供的仓库 URL，然后运行：

```bash
cd /home/deepin/Desktop/heic-master/heic-master

# 添加远程仓库（替换为你的仓库地址）
git remote add origin https://github.com/你的用户名/仓库名.git

# 推送到 GitHub
git push -u origin main
```

**示例**（如果你的 GitHub 用户名是 `username`，仓库名是 `heic-converter`）：

```bash
git remote add origin https://github.com/username/heic-converter.git
git push -u origin main
```

### 步骤 3: 认证

如果使用 HTTPS 方式，GitHub 会要求认证：

1. **输入用户名**：你的 GitHub 用户名
2. **输入密码**：使用 **Personal Access Token**，不是 GitHub 密码

**如何创建 Personal Access Token**：
1. 访问：https://github.com/settings/tokens
2. 点击 **Generate new token** → **Generate new token (classic)**
3. 填写名称（如：`heic-converter`）
4. 选择权限：勾选 `repo` (完整仓库访问权限)
5. 点击 **Generate token**
6. 复制生成的 token（只显示一次！）

推送时：
```
Username: your_github_username
Password: ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

## 验证

推送成功后，访问你的 GitHub 仓库页面，你应该看到：

- ✅ 63 个文件已上传
- ✅ 源代码在 `src/` 目录
- ✅ Debian 打包文件在 `debian/` 目录
- ✅ GitHub Actions 工作流在 `.github/workflows/`
- ✅ README.md 作为仓库首页

## GitHub Actions 自动构建

推送完成后，GitHub Actions 会自动开始构建：

1. 访问仓库的 **Actions** 标签页
2. 查看构建进度
3. 构建完成后，可以在 **Artifacts** 中下载 `.deb` 包

## 推送后建议的操作

1. **设置仓库图标**：在 Settings → General → Avatar
2. **添加 Topics**：如 `heic`, `image-converter`, `python`, `tkinter`, `deepin`
3. **创建 Release**：点击 Releases → Draft a new release → 标签 `v3.0.1`
4. **启用 Issues**：允许用户报告问题和提出建议
5. **添加仓库描述和网站链接**

## 常见问题

### Q: 推送时提示 "Authentication failed"

A: 使用 Personal Access Token 而非 GitHub 密码。详见上方说明。

### Q: 推送时提示 "remote: Permission denied"

A: 检查仓库是否为私有且你有访问权限。

### Q: GitHub Actions 构建失败

A: 查看 Actions 日志，通常是由于缺少 Debian 打包文件（现已修复）。

### Q: 想推送到不同的分支

A:
```bash
git push -u origin 分支名
```

## 一键推送脚本

你也可以使用自动脚本：

```bash
cd /home/deepin/Desktop/heic-master/heic-master
./push_to_github.sh
```

---

**准备就绪！请在 GitHub 上创建仓库后告诉我仓库 URL，我将帮你完成最后的推送步骤。**
