import sys, numpy as np
from PIL import Image
from scipy import ndimage
# つかいかた: python tools_plush_grid_cut.py <グリッドの フォルダ> <でる フォルダ> [せっとう じ（P や Q）]
# グリッドは <フォルダ>/<X>_grid1〜3.png（うさぎ・ひよこ・ぞう・ねこ／ぶた・ぺんぎん・こあら・ぱんだ／うし・きつね・ライオン・ユニコーン）
src_dir, out_dir = sys.argv[1], sys.argv[2]
PRE = sys.argv[3] if len(sys.argv) > 3 else 'P'
groups = [['rabbit','chick','elephant','cat'],['pig','penguin','koala','panda'],['cow','fox','lion','unicorn']]
for gi, names in enumerate(groups, 1):
    im = Image.open(f'{src_dir}/{PRE}_grid{gi}.png').convert('RGB')
    a = np.asarray(im).astype(np.int16)
    r,g,b = a[...,0],a[...,1],a[...,2]
    bg = (g > 140) & (g > r + 50) & (g > b + 50)
    fg = ndimage.binary_closing(~bg, iterations=3)
    lab, n = ndimage.label(fg)
    sizes = ndimage.sum(fg, lab, range(1, n+1))
    big = [i+1 for i in np.argsort(sizes)[::-1][:4]]
    H, W = fg.shape
    cents = [ndimage.center_of_mass(fg, lab, L) for L in big]
    owner = {L:k for k,L in enumerate(big)}
    for L in range(1, n+1):
        if L in owner or sizes[L-1] < 20: continue
        cy, cx = ndimage.center_of_mass(fg, lab, L)
        owner[L] = min(range(4), key=lambda k:(cents[k][0]-cy)**2+(cents[k][1]-cx)**2)
    boxes = []
    for k in range(4):
        m_ = np.isin(lab, [L for L,o in owner.items() if o==k])
        ys, xs = np.where(m_)
        boxes.append((ys.min(), ys.max(), xs.min(), xs.max(), cents[k][0], cents[k][1]))
    for y0,y1,x0,x1,cy,cx in boxes:
        q = (0 if cy < H/2 else 2) + (0 if cx < W/2 else 1)
        # also include small pieces (antenna tips) inside an expanded box
        m = 12
        y0,y1,x0,x1 = max(0,y0-m),min(H,y1+m),max(0,x0-m),min(W,x1+m)
        crop = im.crop((x0,y0,x1,y1))
        side = int(max(crop.size)*1.12)
        canvas = Image.new('RGB',(side,side),(0,255,0))
        canvas.paste(crop,((side-crop.size[0])//2,(side-crop.size[1])//2))
        canvas = canvas.resize((1024,1024), Image.LANCZOS)
        canvas.save(f'{out_dir}/{PRE}_{names[q]}.png')
        print(gi, names[q], (x1-x0, y1-y0), int(sizes[L-1]) if False else '')
