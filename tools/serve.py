#!/usr/bin/env python3
"""本地静态服务器：在项目根目录启动游戏预览（python tools/serve.py [port]）。"""
import http.server
import os
import socketserver
import sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)


class Handler(http.server.SimpleHTTPRequestHandler):
    """禁用缓存，方便反复预览。"""

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


class Server(socketserver.ThreadingTCPServer):
    """多线程，避免浏览器并发请求阻塞。"""

    allow_reuse_address = True
    daemon_threads = True


with Server(("127.0.0.1", PORT), Handler) as httpd:
    print(f"http://127.0.0.1:{PORT}/", flush=True)
    httpd.serve_forever()
