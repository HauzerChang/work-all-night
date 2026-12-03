# 產生加座標格的放大裁切圖,供描部件多邊形用
import sys
from PIL import Image, ImageDraw, ImageFont
src, out, x0, y0, x1, y1 = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7])
sc = float(sys.argv[7]) if len(sys.argv) > 7 else 1.0
im = Image.open(src).convert('RGBA')
bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
c = bg.crop((x0, y0, x1, y1)).resize((int((x1 - x0) * sc), int((y1 - y0) * sc)), Image.LANCZOS)
d = ImageDraw.Draw(c, 'RGBA'); f = ImageFont.truetype('arial.ttf', 13)
for x in range((x0 // 25 + 1) * 25, x1, 25):
    X = (x - x0) * sc; d.line([(X, 0), (X, c.size[1])], fill=(255, 0, 0, 110) if x % 100 == 0 else (0, 0, 255, 45), width=1)
for y in range((y0 // 25 + 1) * 25, y1, 25):
    Y = (y - y0) * sc; d.line([(0, Y), (c.size[0], Y)], fill=(255, 0, 0, 110) if y % 100 == 0 else (0, 0, 255, 45), width=1)
for x in range((x0 // 50 + 1) * 50, x1, 50):
    for y in range((y0 // 50 + 1) * 50, y1, 50):
        d.text(((x - x0) * sc + 2, (y - y0) * sc + 1), f'{x},{y}', fill=(200, 0, 0, 255), font=f)
c.convert('RGB').save(out)
