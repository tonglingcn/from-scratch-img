# 🔐 推送到 tonglingcn 账号 - 身份验证指南

## 当前状态

✅ Git 仓库已初始化
✅ 远程仓库已配置：`https://github.com/tonglingcn/from-scratch-img.git`
✅ 所有文件已提交
⚠️  **需要身份验证才能推送**

## 📋 前置检查

### 1. 确认 GitHub 仓库存在

在推送之前，你需要在 GitHub 上先创建仓库：

1. 访问：https://github.com/new
2. 仓库名称：`from-scratch-img`
3. 可见性：Public 或 Private
4. **不要勾选**：
   - ❌ Initialize this repository with a README
   - ❌ Add .gitignore
   - ❌ Choose a license
5. 点击 **Create repository**

## 🔑 身份验证方式

### 方式 1: 使用 Personal Access Token（推荐）

#### 创建 Personal Access Token

1. 访问：https://github.com/settings/tokens
2. 点击 **Generate new token** → **Generate new token (classic)**
3. 填写信息：
   - **Name**: `from-scratch-img-push`（或任意名称）
   - **Expiration**: 选择过期时间（建议：90 days 或 No expiration）
   - **Select scopes**: 勾选 `repo`（完整仓库访问权限）
4. 点击 **Generate token**
5. **重要**：复制生成的 token（格式：`ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`）

#### 推送时使用 Token

```bash
cd /home/deepin/Desktop/heic-master/heic-master
git push -u origin main
```

当提示输入认证信息时：

```
Username: tonglingcn
Password: ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx  # 粘贴你的 token
```

**注意**：密码处输入的是 Personal Access Token，不是 GitHub 密码！

### 方式 2: 使用 Git Credential Helper

保存凭据，避免每次都输入：

```bash
# 配置凭据助手
git config --global credential.helper store

# 推送（会提示输入用户名和 token）
git push -u origin main

# 凭据将保存在 ~/.git-credentials
```

### 方式 3: 使用 SSH 密钥（长期推荐）

#### 生成 SSH 密钥

```bash
# 生成新的 SSH 密钥
ssh-keygen -t ed25519 -C "tonglingcn@github.com"

# 查看公钥
cat ~/.ssh/id_ed25519.pub
```

#### 添加 SSH 密钥到 GitHub

1. 复制公钥内容
2. 访问：https://github.com/settings/keys
3. 点击 **New SSH key**
4. 填写：
   - **Title**: `from-scratch-img` 或你的电脑名称
   - **Key**: 粘贴公钥内容
5. 点击 **Add SSH key**

#### 更改远程仓库为 SSH

```bash
# 更改远程仓库 URL
git remote set-url origin git@github.com:tonglingcn/from-scratch-img.git

# 现在可以免密推送
git push -u origin main
```

## 🚀 执行推送

### 推荐命令（使用 HTTPS + Token）

```bash
cd /home/deepin/Desktop/heic-master/heic-master
git push -u origin main
```

### 输入示例

```
Username for 'https://github.com': tonglingcn
Password for 'https://tonglingcn@github.com': ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

## ✅ 推送成功后的验证

推送成功后，你应该看到类似输出：

```
Enumerating objects: 67, done.
Counting objects: 100% (67/67), done.
Delta compression using up to 4 threads.
Compressing objects: 100% (63/63), done.
Writing objects: 100% (67/67), XXX KiB | XXX KiB/s, done.
Total 67 (delta 8), reused 0 (delta 0)
To https://github.com/tonglingcn/from-scratch-img.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
```

然后访问：https://github.com/tonglingcn/from-scratch-img

你应该能看到：
- ✅ 63 个文件
- ✅ 完整的源代码
- ✅ README.md 作为首页
- ✅ Debian 打包配置
- ✅ GitHub Actions 工作流

## ⚠️ 常见错误及解决

### 错误 1: Authentication failed

**原因**：使用了错误的密码或 token

**解决**：
1. 检查 Personal Access Token 是否正确
2. 确保 Token 有 `repo` 权限
3. 如果 Token 过期，重新生成

### 错误 2: repository not found

**原因**：GitHub 上还没有创建 `from-scratch-img` 仓库

**解决**：
1. 先在 GitHub 上创建仓库
2. 确保仓库名称完全一致（区分大小写）
3. 确保仓库属于 `tonglingcn` 账号

### 错误 3: permission denied

**原因**：没有仓库的写入权限

**解决**：
1. 检查仓库是否为私有且你有访问权限
2. 确认你以正确的用户身份登录
3. 如果是协作者，确保已接受邀请

### 错误 4: remote already exists

**原因**：远程仓库已配置

**解决**：
```bash
# 查看当前远程仓库
git remote -v

# 如果需要修改
git remote set-url origin https://github.com/tonglingcn/from-scratch-img.git
```

## 🔄 后续推送

首次推送成功后，后续推送只需：

```bash
git add .
git commit -m "你的提交信息"
git push
```

## 📊 推送后的 GitHub Actions

推送成功后：

1. 访问仓库：https://github.com/tonglingcn/from-scratch-img
2. 点击 **Actions** 标签页
3. 查看 "Build Debian Package" 工作流
4. 等待构建完成（约 5-10 分钟）
5. 在 Artifacts 中下载 `.deb` 包

---

## 🎯 快速检查清单

在执行推送前，请确认：

- [ ] 已在 GitHub 上创建 `from-scratch-img` 仓库
- [ ] 仓库属于 `tonglingcn` 账号
- [ ] 已创建 Personal Access Token（使用 HTTPS）或配置 SSH 密钥
- [ ] Token 有 `repo` 权限
- [ ] 远程仓库 URL 正确：`https://github.com/tonglingcn/from-scratch-img.git`

---

**准备好了吗？执行以下命令开始推送：**

```bash
cd /home/deepin/Desktop/heic-master/heic-master
git push -u origin main
```

输入：
- 用户名：`tonglingcn`
- 密码：你的 Personal Access Token
