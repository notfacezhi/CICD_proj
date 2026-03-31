#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
方案3：GitHub Webhook 自动部署服务器
============================================================

工作流程：
  你 push 到 GitHub → GitHub 发送 Webhook → 你的服务器接收 → 执行部署脚本

优点：
  - 不依赖 GitHub Actions（Gitea/GitLab 等也能用）
  - 部署逻辑完全在自己服务器上控制
  - 可以做更复杂的判断（比如只部署特定文件）

缺点：
  - 需要服务器上一直运行一个 webhook 服务
  - 需要配置端口/防火墙
  - 日志在服务器上，不如 GitHub 界面直观

使用方法：
  1. 在服务器上运行这个脚本：python3 webhook-server.py
  2. 用 nohup 或 systemd 让它后台运行
  3. 在 GitHub 仓库设置 Webhook：http://你的服务器IP:5000/webhook
  4. 设置 Secret 密钥验证

============================================================
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import subprocess
import hmac
import hashlib
import json
import os

# 配置：请在 GitHub Webhook 设置中填写相同的 Secret
WEBHOOK_SECRET = "your-secret-key-here"  # 修改成你自己的密钥

# 配置：项目路径
PROJECT_PATH = "/var/www/demo-cd"
WEB_PATH = "/var/www/html"


class WebhookHandler(BaseHTTPRequestHandler):
    def _verify_signature(self, payload, signature):
        """验证 GitHub Webhook 签名"""
        if WEBHOOK_SECRET == "your-secret-key-here":
            print("⚠️  警告：请修改 WEBHOOK_SECRET 为你自己的密钥！")
            return True  # 开发测试时跳过验证

        mac = hmac.new(WEBHOOK_SECRET.encode(), payload, hashlib.sha256)
        expected = f"sha256={mac.hexdigest()}"
        return hmac.compare_digest(expected, signature)

    def do_POST(self):
        if self.path == '/webhook':
            # 读取请求数据
            content_length = int(self.headers.get('Content-Length', 0))
            payload = self.rfile.read(content_length)

            # 验证签名
            signature = self.headers.get('X-Hub-Signature-256', '')
            if not self._verify_signature(payload, signature):
                self.send_response(403)
                self.end_headers()
                self.wfile.write(b'Forbidden: Invalid signature')
                return

            # 解析数据
            data = json.loads(payload)
            branch = data.get('ref', '').split('/')[-1]

            print("\n" + "="*50)
            print(f"📦 收到 Webhook！分支：{branch}")
            print(f"👤 推送者：{data.get('pusher', {}).get('name', 'unknown')}")
            print("="*50)

            # 只部署 main 分支
            if branch == 'main':
                self._deploy()
            else:
                print(f"⏭️  跳过分支 {branch}")

            # 返回成功
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'OK')
        else:
            self.send_response(404)
            self.end_headers()

    def _deploy(self):
        """执行部署"""
        try:
            print("→ 进入项目目录...")
            os.chdir(PROJECT_PATH)

            print("→ 拉取最新代码...")
            result = subprocess.run(
                ['git', 'pull', 'origin', 'main'],
                capture_output=True,
                text=True
            )
            print(result.stdout)

            print("→ 部署文件...")
            result = subprocess.run(
                ['cp', 'index.html', f'{WEB_PATH}/'],
                capture_output=True,
                text=True
            )

            print("✅ 部署完成！")

        except Exception as e:
            print(f"❌ 部署失败：{e}")

    def log_message(self, format, *args):
        """自定义日志格式"""
        print(f"[{self.log_date_time_string()}] {format % args}")


def run_server(port=5000):
    server_address = ('', port)
    httpd = HTTPServer(server_address, WebhookHandler)
    print(f"""
    ╔════════════════════════════════════════╗
    ║   Webhook 服务器已启动                  ║
    ╠════════════════════════════════════════╣
    ║  监听端口：{port}                         ║
    ║  Webhook URL：                          ║
    ║  http://你的服务器IP:{port}/webhook      ║
    ╚════════════════════════════════════════╝
    """)
    httpd.serve_forever()


if __name__ == '__main__':
    run_server()
