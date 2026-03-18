import os

DEBUG = False
BATH_PATH = os.path.dirname(os.path.abspath(__file__))
STATIC_PATH = os.path.join(BATH_PATH, "static")
MODEL_PATH = os.path.join(BATH_PATH, "models")
HTML_PATH = os.path.join(BATH_PATH, "html_server")
if __name__ == '__main__':
    print(BATH_PATH)
