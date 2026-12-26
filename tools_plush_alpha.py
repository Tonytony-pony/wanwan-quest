import numpy as np, sys
from PIL import Image, ImageFilter
from scipy import ndimage
sys.path.insert(0,'.')
import tools_make_dog_png as t

# ギラギラした あかを おちつかせる（ユーザーが えらんだ C：すこし オレンジよりの しゅいろ）
RED_SHIFT = (7, 0.72, 0.95)   # 色相 +7°、彩度 ×0.72、明るさ ×0.95
def soften_red(rgba, shift=RED_SHIFT):
    dh, ms, mv = shift
    a = np.asarray(rgba)
    hsv = np.asarray(Image.fromarray(a[..., :3]).convert('HSV')).astype(float)
    h, s, v = hsv[..., 0]*360/255, hsv[..., 1]/255, hsv[..., 2]/255
    red = ((h < 20) | (h > 340)) & (s > 0.55) & (v > 0.35)
    w = np.clip((s - 0.45)/0.2, 0, 1) * red
    h2 = (h + dh*w) % 360; s2 = s*(1 - w + w*ms); v2 = v*(1 - w + w*mv)
    hsv2 = np.stack([h2*255/360, s2*255, v2*255], -1).clip(0, 255).astype('uint8')
    rgb2 = np.asarray(Image.fromarray(hsv2, 'HSV').convert('RGB'))
    return Image.fromarray(np.dstack([rgb2, a[..., 3]]), 'RGBA')
# つかいかた: python tools_plush_alpha.py [せっとう じ（P や Q）]  P だけ あかを おちつかせる
PRE = sys.argv[1] if len(sys.argv) > 1 else 'P'
for n in 'rabbit chick elephant cat pig penguin koala panda cow fox lion unicorn'.split():
    src='イラストぬいぐるみ色違い/%s_%s.png'%(PRE,n)
    im=Image.open(src).convert('RGB'); a=np.asarray(im).astype(np.int16)
    r,g,b=a[...,0],a[...,1],a[...,2]
    bg=(g>120)&(g>r+40)&(g>b+40)
    fg=~bg
    lab,k=ndimage.label(fg); sz=ndimage.sum(fg,lab,range(1,k+1))
    keep=np.isin(lab,[i+1 for i,s in enumerate(sz) if s>=60])
    keep=ndimage.binary_fill_holes(keep) & ~(bg & ~ndimage.binary_erosion(keep,iterations=2)) if False else keep
    alpha=Image.fromarray((keep*255).astype('uint8')).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    rgba=im.convert('RGBA'); t.despill(rgba); rgba=soften_red(rgba) if PRE == 'P' else rgba
    t.finish(rgba, alpha, 'plush_%s_%s.png'%(PRE,n), t.PLUSH_H, 'center', src, PRE+' みどりマスク', pad=False)
