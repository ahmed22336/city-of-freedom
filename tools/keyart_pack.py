"""python keyart_pack.py <render dir> <out dir> [scene ...]   Adds glow round the bright parts and saves the two layers as small webp files."""
import sys
from PIL import Image, ImageFilter, ImageChops, ImageEnhance
D, O = sys.argv[1:3]
def glow(c, lo, amt):
    b = c.point(lambda v: max(0, v-lo)*255//(255-lo)); t = Image.new('RGB', c.size)
    for r, k in ((6, .5), (22, .4), (70, .35)): t = ImageChops.add(t, b.filter(ImageFilter.GaussianBlur(r)).point(lambda v, k=k: int(v*k)))
    return t.point(lambda v: int(v*amt))
for s in sys.argv[3:] or ['strip', 'chase', 'roof', 'crew']:
    amt = .55 if s in ('strip', 'roof') else .85; lo = 215; b = Image.open(f'{D}/{s}_bg.png').convert('RGB'); f = Image.open(f'{D}/{s}_fg.png').convert('RGBA'); a = f.getchannel('A'); fc = Image.composite(f.convert('RGB'), Image.new('RGB', f.size), a.point(lambda v: 255 if v else 0))
    gb = ImageChops.add(glow(b, lo, amt), glow(fc, 225, amt*.9)); bb = ImageEnhance.Contrast(ImageChops.screen(b, gb)).enhance(1.05).resize((1760, 990), Image.LANCZOS); ff = ImageChops.screen(fc, glow(fc, 225, amt*.6)); ff = ImageEnhance.Contrast(ff).enhance(1.05); ff.putalpha(a); ff = ff.resize((1760, 990), Image.LANCZOS)
    bb.save(f'{O}/{s}_bg.webp', quality=80, method=6); ff.save(f'{O}/{s}_fg.webp', quality=82, alpha_quality=85, method=6)
