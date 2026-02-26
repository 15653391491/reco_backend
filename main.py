from src.websocket_server import start_websocket_server


def message_handler(message: str):
    print(message)
    return "1111"


def run():
    start_websocket_server("0.0.0.0", 1213, message_handler)


if __name__ == '__main__':
    run()
