"""desfoque simples sem scipy"""
import numpy as np; from PIL import Image,ImageFilter
def borra(a,r): return np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype('u1')).filter(ImageFilter.GaussianBlur(r)),'f4')/255
