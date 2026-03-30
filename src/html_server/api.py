"""
pywebView与python端的通信接口
"""
import os
import threading

import webview
from multiprocessing import shared_memory
from http.server import HTTPServer, SimpleHTTPRequestHandler

from src.settings import STATIC_PATH


class RequestHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        super().end_headers()


def start_local_server():
    server = HTTPServer(("localhost", 8080), RequestHandler)
    server.serve_forever()


class Api:

    def saveFile(self, data: list, filename: str):
        """接收前端传来的 Uint8Array 数据，保存为文件"""
        # 弹出保存对话框
        window = webview.active_window()
        save_path = window.create_file_dialog(
            webview.SAVE_DIALOG,
            directory=os.path.expanduser("~"),  # 默认保存到用户目录
            save_filename=filename,
            file_types=("ZIP Files (*.zip)", "All Files (*.*)")
        )
        print(f"save_path ->{save_path}")
        if save_path:
            # 若返回的是元组，取第一个元素；若已是字符串，直接使用
            save_path = save_path[0] if isinstance(save_path, tuple) else save_path
            # 将数据写入文件
            with open(save_path, "wb") as f:
                f.write(bytes(data))
            return True
        return False

    def test(self, message):
        print(message)
        return "hello"

    def send_img(self, image_data):
        if isinstance(image_data, list):
            image_bytes = bytes(image_data)
        else:
            image_bytes = image_data
        img_path = os.path.join(STATIC_PATH, "receive_img.png")
        with open(img_path, "wb") as f:
            f.write(image_bytes)
        return {
            "status": "success",
            "img_path": img_path,
        }


if __name__ == '__main__':
    threading.Thread(target=start_local_server, daemon=True).start()
    api = Api()
    webview.create_window(
        "传图测试",
        url="http://localhost:8080/index.html",
        js_api=api,
        width=900,
        height=700
    )
    webview.start(debug=True)
