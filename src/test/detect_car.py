import os

from src.settings import MODEL_PATH, STATIC_PATH
from recognition_core.detect import ModelDetecter

model_path = os.path.join(*[MODEL_PATH, "best.pt"])
md = ModelDetecter(model_path)
car_path = os.path.join(*[STATIC_PATH, "img.png"])
result_list = md.detect(car_path)
print(result_list)
