from src.tools import image_to_base64
import os
from src.settings import STATIC_PATH

img_path = os.path.join(STATIC_PATH, "img.png")
text_path = os.path.join(STATIC_PATH, "text.txt")
result = image_to_base64(image_path=img_path, output_txt_path=text_path)

print(result)
