# 原圖 vs 分割疊圖 左右並排放大
import sys, subprocess
from PIL import Image, ImageDraw, ImageFont
orig, ov, out, x0, y0, x1, y1, sc = sys.argv[1], sys.argv[2], sys.argv[3], *map(int, sys.argv[4:8]), float(sys.argv[8])
def z(p):
    im = Image.open(p).convert('RGB').crop((x0, y0, x1, y1)); im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    d = ImageDraw.Draw(im, 'RGBA'); f = ImageFont.truetype('arial.ttf', 12)
    for x in range((x0 // 50 + 1) * 50, x1, 50):
        X = (x - x0) * sc; d.line([(X, 0), (X, im.height)], fill=(0, 0, 0, 50))
        for y in range((y0 // 50 + 1) * 50, y1, 50): d.text((X + 2, (y - y0) * sc + 1), f'{x},{y}', fill=(0, 0, 0, 255), font=f)
    for y in range((y0 // 50 + 1) * 50, y1, 50):
        Y = (y - y0) * sc; d.line([(0, Y), (im.width, Y)], fill=(0, 0, 0, 50))
    return im
a, b = z(orig), z(ov)
W = Image.new('RGB', (a.width * 2 + 10, a.height), (255, 255, 255)); W.paste(a, (0, 0)); W.paste(b, (a.width + 10, 0)); W.save(out)
