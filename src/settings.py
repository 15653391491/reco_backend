import os

DEBUG = False
BASE_PATH = os.path.dirname(os.path.abspath(__file__))
PROJECT_PATH = os.path.dirname(BASE_PATH)
STATIC_PATH = os.path.join(BASE_PATH, "static")
MODEL_PATH = os.path.join(BASE_PATH, "models")
HTML_PATH = os.path.join(BASE_PATH, "html_server")
if __name__ == '__main__':
    print(PROJECT_PATH)
