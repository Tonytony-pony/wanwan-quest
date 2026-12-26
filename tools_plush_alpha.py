import numpy as np, sys
from PIL import Image, ImageFilter
from scipy import ndimage
sys.path.insert(0,'.')
import tools_make_dog_png as t
for n in 'rabbit chick elephant cat pig penguin koala panda cow fox lion unicorn'.split():
    src='イラストぬいぐるみ色違い/P_%s.png'%n
    im=Image.open(src).convert('RGB'); a=np.asarray(im).astype(int)
    r,g,b=a[...,0],a[...,1],a[...,2]
    bg=(g>120)&(g>r+40)&(g>b+40)
    fg=~bg
    lab,k=ndimage.label(fg); sz=ndimage.sum(fg,lab,range(1,k+1))
    keep=np.isin(lab,[i+1 for i,s in enumerate(sz) if s>=60])
    keep=ndimage.binary_fill_holes(keep) & ~(bg & ~ndimage.binary_erosion(keep,iterations=2)) if False else keep
    alpha=Image.fromarray((keep*255).astype('uint8')).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    rgba=im.convert('RGBA'); t.despill(rgba)
    t.finish(rgba, alpha, 'plush_P_%s.png'%n, t.PLUSH_H, 'center', src, 'P独自マスク', pad=False)
