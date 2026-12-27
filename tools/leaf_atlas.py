# Draws the plant sheet used by every tree, bush and grass tuft. python leaf_atlas.py <out.webp>
# Cells (512 px): leaves | needles / grass | meadow flowers
import sys, math, random
from PIL import Image, ImageDraw, ImageFilter
R = random.Random(11); S = 1024; cells = []
def lerp(a, b, t): return tuple(int(x + (y - x) * t) for x, y in zip(a, b))
def leaf(d, x, y, a, L, w, c):
    p = [(0, 0), (.25, .75), (.5, 1), (.78, .6), (1, 0), (.78, -.6), (.5, -1), (.25, -.75)]; ca, sa = math.cos(a), math.sin(a)
    q = [(x + (u * L) * ca - (v * w) * sa, y + (u * L) * sa + (v * w) * ca) for u, v in p]; d.polygon(q, fill=c + (255,)); half = [q[0], q[1], q[2], q[3], q[4]]; d.polygon(half, fill=lerp(c, (255, 255, 210), .13) + (255,)); d.line([q[0], q[4]], fill=lerp(c, (20, 30, 10), .35) + (255,), width=3)
def new(): im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
im, d = new() # broad leaves on twigs, dark underneath, light on top
for layer in range(3):
    for t in range(15):
        a = R.random() * math.tau; r1 = R.uniform(.24, .41) * S; x = y = S / 2; n = 9; bx, by = x, y
        for k in range(n):
            f = (k + 1) / n; nx = S / 2 + math.cos(a + math.sin(f * 2 + t) * .3) * r1 * f; ny = S / 2 + math.sin(a + math.sin(f * 2 + t) * .3) * r1 * f; d.line([(bx, by), (nx, ny)], fill=(70, 58, 36, 255), width=5)
            if f > .06:
                for s in (-1, 1):
                    c = lerp((58, 84, 34), (150, 176, 78), min(1, layer * .33 + R.random() * .42)); leaf(d, nx, ny, a + s * R.uniform(.5, 1.25), R.uniform(66, 104), R.uniform(17, 27), c)
            bx, by = nx, ny
        leaf(d, bx, by, a, 90, 24, (140, 168, 74))
cells.append(im)
im, d = new() # a flat conifer spray, stem at the bottom centre
def spray(x, y, a, L, dep):
    n = int(L / 11); bx, by = x, y
    for k in range(n):
        f = k / n; nx, ny = x + math.cos(a) * L * f, y + math.sin(a) * L * f; d.line([(bx, by), (nx, ny)], fill=(84, 62, 40, 255), width=max(3, int(9 * (1 - f) * (1 if dep else .6)))); ln = (52 if dep else 40) * (1 - f * .45)
        for s in (-1, 1):
            for q in range(2): c = lerp((38, 66, 40), (112, 146, 84), R.random() ** 1.3); b = a + s * R.uniform(.55, 1.05); d.line([(nx, ny), (nx + math.cos(b) * ln, ny + math.sin(b) * ln)], fill=c + (255,), width=5)
        if dep and k % 5 == 3 and f < .93:
            for s in (-1, 1): spray(nx, ny, a + s * R.uniform(.72, .95), (S * .43) * (1 - f) ** .75 * R.uniform(.8, 1.05), 0)
        bx, by = nx, ny
spray(S / 2, S - 6, -math.pi / 2, S * .95, 1); cells.append(im)
def tuft(flowers):
    im, d = new()
    for k in range(120 if not flowers else 90):
        f = k / 120; x = S / 2 + R.gauss(0, S * .19); h = R.uniform(.38, .93) * S * (1 - abs(x - S / 2) / S * .9); lean = (x - S / 2) * .5 + R.gauss(0, 70); w = R.uniform(5, 10); c0 = lerp((60, 78, 34), (92, 106, 50), R.random()); c1 = lerp((128, 148, 72), (186, 184, 104), R.random()); pts = [(x + lean * t * t, S - h * t) for t in [i / 8 for i in range(9)]]
        for i in range(8): (x0, y0), (x1, y1) = pts[i], pts[i + 1]; w0, w1 = w * (1 - i / 8), w * (1 - (i + 1) / 8); d.polygon([(x0 - w0, y0), (x0 + w0, y0), (x1 + w1, y1), (x1 - w1, y1)], fill=lerp(c0, c1, i / 7) + (255,))
        if flowers and k % 5 == 0:
            X, Y = pts[-1]; X = min(S - 40, max(40, X)); Y = max(40, Y); c = R.choice([(232, 196, 62), (240, 238, 228), (198, 92, 128), (124, 108, 200)])
            for j in range(6): a = j * 1.047; d.ellipse([X + math.cos(a) * 12 - 10, Y + math.sin(a) * 12 - 10, X + math.cos(a) * 12 + 10, Y + math.sin(a) * 12 + 10], fill=c + (255,))
            d.ellipse([X - 7, Y - 7, X + 7, Y + 7], fill=(206, 146, 40, 255))
    return im
cells += [tuft(False), tuft(True)]
out = Image.new('RGBA', (1024, 1024))
for i, c in enumerate(cells): # spread the plant colours under the transparent part, so edges never turn black
    a = c.getchannel('A'); base = c.convert('RGB'); fill = Image.new('RGB', c.size, [(96, 122, 54), (70, 100, 58), (110, 124, 60), (116, 126, 66)][i]); fill.paste(base, mask=a); rgb = fill.resize((512, 512), Image.LANCZOS); al = a.resize((512, 512), Image.LANCZOS); rgb.putalpha(al); out.paste(rgb, ((i % 2) * 512, (i // 2) * 512))
out.save(sys.argv[1], quality=88, exact=True, method=6); bg = Image.new('RGB', (1024, 1024), (150, 180, 215)); bg.paste(out, mask=out.getchannel('A')); bg.save(sys.argv[2])
