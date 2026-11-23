import sys, glob
from PIL import Image
src, prefix, per = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 4
fs = sorted(glob.glob(src))
for i in range(0, len(fs), per):
    ims = [Image.open(f) for f in fs[i:i + per]]
    w = ims[0].width; h = ims[0].height; cols = 2
    rows = (len(ims) + 1) // 2
    o = Image.new('RGB', (w * cols + 10, h * rows + 10 * (rows - 1)), '#888')
    for j, im in enumerate(ims): o.paste(im, ((j % 2) * (w + 10), (j // 2) * (h + 10)))
    o.save(f'{prefix}_{i // per}.png')
