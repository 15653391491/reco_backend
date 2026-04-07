import os

from src.recognition_core.ai.use_yolo import UseYOLO
from src.settings import STATIC_PATH

if __name__ == '__main__':
    uy = UseYOLO()
    result = uy.detect(os.path.join(STATIC_PATH, 'yolo.png'))
    print(result)