import os
import time

from server.webview_server import start_webview, start_webserver

os.environ['PADDLE_DISABLE_ONEDNN'] = '1'
os.environ['CUDA_VISIBLE_DEVICES'] = '-1'  # 强制使用CPU，避免GPU/oneDNN冲突


def run():
    try:
        start_webserver()
    except Exception as e:
        raise e
    time.sleep(1)
    start_webview()


if __name__ == '__main__':
    run()
