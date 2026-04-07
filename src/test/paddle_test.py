import os
import time
from src.settings import STATIC_PATH
from src.recognition_core.ai import UsePaddle

if __name__ == '__main__':
    up = UsePaddle()
    result = up.reco(os.path.join(STATIC_PATH, 'OrdCode.png'))
    print(result)
    time.sleep(5)
    result2 = up.reco(os.path.join(STATIC_PATH, 'OrdCode.png'))
    print(result2)
