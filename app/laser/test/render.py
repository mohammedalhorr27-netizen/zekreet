# Draws the beam paths the host test wrote (/tmp/zk_frame_*.csv, /tmp/zk_cal_40.csv) as the galvo sees them:
# green = laser on, grey = laser off (jumps). Output: /tmp/zk_frames.png
from PIL import Image, ImageDraw
import glob, os
files = sorted(glob.glob('/tmp/zk_frame_*.csv')) + ['/tmp/zk_cal_40.csv']
S = 380
img = Image.new('RGB', (S * len(files), S + 24), 'black')
d = ImageDraw.Draw(img)
for k, f in enumerate(files):
    pts = [tuple(map(int, l.split(','))) for l in open(f) if l.strip()]
    ox = k * S
    sc = lambda u, v: (ox + 10 + u * (S - 20) / 4095, 10 + (4095 - v) * (S - 20) / 4095)
    d.rectangle([ox + 10, 10, ox + S - 10, S - 10], outline=(60, 60, 60))
    for i in range(1, len(pts)):
        a, b = pts[i - 1], pts[i]
        on = b[2] and a[2]
        d.line([sc(a[0], a[1]), sc(b[0], b[1])], fill=(40, 255, 80) if on else (70, 70, 70), width=2 if on else 1)
    d.text((ox + 12, S + 4), os.path.basename(f).replace('zk_', '').replace('.csv', ''), fill='white')
img.save('/tmp/zk_frames.png')
print('drew', len(files), 'frames to /tmp/zk_frames.png')
