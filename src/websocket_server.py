import asyncio
import logging
from typing import Callable, Optional
import websockets
from websockets.exceptions import ConnectionClosedOK
from websockets.server import WebSocketServerProtocol

MAX_MESSAGE_SIZE = 15 * 1024 * 1024  # 5,242,880 字节
# 配置日志（替代print，更规范）
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# 定义回调函数类型（类型别名，提升代码可读性）
MessageHandler = Callable[[str], str]


class DefaultMessageHandler:
    """
    默认消息处理策略（策略模式）
    职责：提供默认的消息处理逻辑，原样返回并标注“已收到”
    """

    @staticmethod
    def handle(message: str) -> str:
        """默认回调：原样返回消息，附加“已收到”说明"""
        logger.info(f"默认处理器 - 收到消息（长度: {len(message)}）")
        return f"已收到: {message}"


class GenericWebSocketServer:
    """
    通用WebSocket服务器（结合策略模式+依赖注入）
    核心：将消息处理逻辑解耦为可替换的策略，支持注入自定义回调
    """

    def __init__(
            self,
            host: str = "0.0.0.0",
            port: int = 8765,
            message_handler: Optional[MessageHandler] = None
    ):
        """
        初始化服务器
        :param host: 监听地址
        :param port: 监听端口
        :param message_handler: 自定义消息处理回调，None则使用默认
        """
        self.host = host
        self.port = port
        self.server: Optional[websockets.Server] = None
        # 依赖注入：注入消息处理策略（默认使用DefaultMessageHandler）
        self.message_handler = message_handler or DefaultMessageHandler.handle

    def set_message_handler(self, handler: MessageHandler) -> None:
        """
        运行时动态替换消息处理回调（策略模式核心：动态切换策略）
        :param handler: 新的消息处理回调函数
        """
        if not callable(handler):
            raise ValueError("消息处理器必须是可调用的函数/方法")
        self.message_handler = handler
        logger.info("消息处理策略已动态更新")

    async def _handle_client_connection(self, websocket: WebSocketServerProtocol):
        """内部方法：处理单个客户端连接（封装细节）"""
        client_id = id(websocket)
        logger.info(f"客户端[{client_id}] 已连接")

        try:
            async for message in websocket:
                logger.info(f"客户端[{client_id}] 发送消息: {message[:50]}..." if len(
                    message) > 50 else f"客户端[{client_id}] 发送消息: {message}")
                # 执行注入的消息处理策略
                response = self.message_handler(message)
                # 返回响应
                await websocket.send(response)
                logger.info(f"客户端[{client_id}] 响应消息: {response[:50]}..." if len(
                    response) > 50 else f"客户端[{client_id}] 响应消息: {response}")

        except ConnectionClosedOK:
            logger.info(f"客户端[{client_id}] 正常断开连接")
        except Exception as e:
            logger.error(f"客户端[{client_id}] 连接异常: {str(e)}", exc_info=True)
        finally:
            logger.info(f"客户端[{client_id}] 连接结束")

    async def start(self) -> None:
        """启动WebSocket服务器"""
        self.server = await websockets.serve(
            self._handle_client_connection,
            self.host,
            self.port,
            max_size=MAX_MESSAGE_SIZE
        )
        logger.info(f"WebSocket服务器已启动 → {self.host}:{self.port}")
        await self.server.wait_closed()

    def stop(self) -> None:
        """停止服务器"""
        if self.server:
            logger.info("正在关闭WebSocket服务器...")
            self.server.close()
            asyncio.create_task(self.server.wait_closed())
            logger.info("WebSocket服务器已关闭")


# 工厂函数（简单工厂模式）：快速创建服务器实例
def create_websocket_server(
        host: str = "0.0.0.0",
        port: int = 8765,
        message_handler: Optional[MessageHandler] = None
) -> GenericWebSocketServer:
    """
    简单工厂模式：封装服务器实例的创建逻辑
    :return: 配置好的WebSocket服务器实例
    """
    return GenericWebSocketServer(host=host, port=port, message_handler=message_handler)


# 快捷启动函数（对外暴露的统一入口）
def start_websocket_server(
        host: str = "0.0.0.0",
        port: int = 8765,
        message_handler: Optional[MessageHandler] = None
) -> None:
    """
    启动WebSocket服务器（支持传入自定义消息处理回调）
    :param host: 监听地址
    :param port: 监听端口
    :param message_handler: 自定义消息处理回调
    """
    server = create_websocket_server(host, port, message_handler)
    try:
        asyncio.run(server.start())
    except KeyboardInterrupt:
        logger.warning("收到中断信号（Ctrl+C），准备停止服务器...")
        server.stop()


# -------------------------- 调用示例 --------------------------
if __name__ == "__main__":
    # 示例1：使用默认回调（原样返回+已收到）
    # start_websocket_server(host="0.0.0.0", port=8765)

    # 示例2：自定义回调函数（替换默认策略）
    def custom_handler(message: str) -> str:
        """自定义消息处理策略：转大写并附加处理时间"""
        import datetime
        current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return f"[{current_time}] 自定义处理结果（大写）: {message.upper()}"


    # 启动服务器并注入自定义回调
    start_websocket_server(
        host="0.0.0.0",
        port=8765,
        message_handler=custom_handler
    )

    # 示例3：运行时动态切换回调（如需在代码中动态修改）
    # server = create_websocket_server()
    # server.set_message_handler(custom_handler)
    # asyncio.run(server.start())
