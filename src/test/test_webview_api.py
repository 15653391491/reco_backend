from http.server import HTTPServer, SimpleHTTPRequestHandler
import threading
import webview

from server.webview_server import Api


class RequestHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        super().end_headers()


def start_local_server():
    server = HTTPServer(("localhost", 8080), RequestHandler)
    server.serve_forever()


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
