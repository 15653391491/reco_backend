import os

os.environ['PADDLE_DISABLE_ONEDNN'] = '1'
os.environ['CUDA_VISIBLE_DEVICES'] = '-1'  # 强制使用CPU，避免GPU/oneDNN冲突

