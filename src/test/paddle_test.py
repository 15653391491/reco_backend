from recognition_core.detect import UsePaddle
import os
from src.settings import STATIC_PATH

ocr = UsePaddle()
if __name__ == '__main__':
    img_path = os.path.join(STATIC_PATH, 'ItemInd-2.png')
    result = ocr.reco(img_input=img_path)
    print(result)
