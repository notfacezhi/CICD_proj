# 自动部署学习 Demo

这个项目演示两种不用 Docker 的自动部署方案。

## 📊 两种方案对比

| | 方案2：GitHub Actions | 方案3：Webhook |
|---|---|---|
| **谁主动连接** | GitHub → 你的服务器 | GitHub → 你的服务器 |
| **触发方式** | GitHub Actions 内置触发 | GitHub 发送 HTTP 请求 |
| **需要部署服务** | ❌ 不需要 | ✅ 需要 Webhook 服务器 |
| **日志位置** | GitHub 网页界面 | 服务器终端 |
| **配置位置** | GitHub 仓库配置 | 服务器代码 + GitHub 设置 |
| **适用场景** | 快速上手，GitHub 用户 | 自建 Git 服务器，更灵活 |

---

## 🎯 核心区别一句话

- **方案2**：配置完就不管了，GitHub 帮你跑
- **方案3**：你自己写代码监听，完全可控

---

## 📁 文件说明

```
demo-cd/
├── index.html              # 静态网页（要部署的内容）
├── .github/
│   └── workflows/
│       └── deploy.yml      # 方案2：GitHub Actions 配置
├── webhook-server.py       # 方案3：Webhook 服务器
└── README.md               # 本文件
```

---

## 🚀 方案2：GitHub Actions（推荐新手）

### 步骤

**1. 创建 GitHub 仓库**
```bash
cd D:/application/code/CICD_proj/demo-cd
git init
git add .
git commit -m "init"
git branch -M main
git remote add origin https://github.com/你的用户名/demo-cd.git
git push -u origin main
```

**2. 配置 GitHub Secrets**

在 GitHub 仓库设置中添加 Secrets：
- `Settings` → `Secrets and variables` → `Actions` → `New repository secret`
- 添加以下密钥：
  - `SERVER_HOST` = 你的服务器 IP
  - `SERVER_USER` = 服务器用户名（如 root）
  - `SSH_PRIVATE_KEY` = SSH 私钥内容

**3. 生成 SSH 密钥**（如果你没有）
```bash
# 在本地执行
ssh-keygen -t rsa -b 4096 -C "github-actions"
# 回车回车...生成 id_rsa 和 id_rsa.pub

# 把 id_rsa.pub 内容复制到服务器的 ~/.ssh/authorized_keys
# 把 id_rsa 内容复制到 GitHub Secrets 的 SSH_PRIVATE_KEY
```

**4. 服务器准备**
```bash
# SSH 登录服务器
mkdir -p /var/www/demo-cd
cd /var/www/demo-cd
git clone https://github.com/你的用户名/demo-cd.git .
mkdir -p /var/www/html
```

**5. 测试**
```bash
# 修改 index.html，然后
git add . && git commit -m "test" && git push

# 去 GitHub 仓库的 Actions 标签页看部署日志
```

---

## 🚀 方案3：Webhook（适合进阶）

### 步骤

**1. 服务器安装 Python**
```bash
# 服务器上执行
python3 --version  # 确保有 Python 3
```

**2. 上传并运行 webhook 服务器**
```bash
# 在服务器上
cd /var/www/demo-cd
# 把 webhook-server.py 上传到这里
python3 webhook-server.py &

# 或者用 nohup 后台运行
nohup python3 webhook-server.py > webhook.log 2>&1 &
```

**3. 配置 GitHub Webhook**
- 打开仓库 `Settings` → `Webhooks` → `Add webhook`
- Payload URL: `http://你的服务器IP:5000/webhook`
- Secret: 填写你设置的密钥
- 选择 `Just the push event`

**4. 测试**
```bash
# 修改 index.html，push
git add . && git commit -m "test" && git push

# 在服务器上看日志
tail -f webhook.log
```

---

## 💡 如何选择？

| 你的情况 | 推荐方案 |
|---|---|
| 新手，想快速上手 | 方案2 |
| 已经在用 GitHub | 方案2 |
| 想在 GitHub 界面看日志 | 方案2 |
| 用 Gitea/GitLab 等自建 Git | 方案3 |
| 想完全控制部署逻辑 | 方案3 |
| 不想在 GitHub 存服务器密钥 | 方案3 |

---

## 🔧 两种方案能不能同时用？

可以！它们互不影响，可以：
- GitHub Actions 部署到测试服务器
- Webhook 部署到生产服务器

---

## 📝 练习任务

1. ✅ 把代码推到 GitHub
2. ✅ 配置方案2，实现自动部署
3. ✅ 修改 index.html，push，验证自动生效
4. ⬜（可选）配置方案3，对比体验
5. ⬜（进阶）添加部署前测试（npm test）
