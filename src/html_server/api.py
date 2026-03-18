import os
import webview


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
