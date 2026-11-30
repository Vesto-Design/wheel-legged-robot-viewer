import sys, os
from PIL import Image, ImageDraw, ImageFilter
D = os.path.dirname(os.path.abspath(__file__))
W, H = 1920, 300
CX, CY, RH = W // 2, 168, 220
OP = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5   # robot opacity
STEP, HOLD, XF = 90, 900, 6                             # ms per frame, pause, crossfade frames
NAVY, INDIGO = (18, 14, 87), (61, 47, 229)
bg = Image.new('RGB', (W, H), NAVY)
glow = Image.new('L', (W, H), 0)
ImageDraw.Draw(glow).ellipse((CX - 420, CY - 220, CX + 420, CY + 240), fill=120)
bg = Image.composite(Image.new('RGB', (W, H), INDIGO), bg, glow.filter(ImageFilter.GaussianBlur(140)))
sh = Image.new('L', (W, H), 0)
ImageDraw.Draw(sh).ellipse((CX - 150, CY + RH // 2 - 12, CX + 150, CY + RH // 2 + 12), fill=int(140 * OP))
bg = Image.composite(Image.new('RGB', (W, H), (8, 6, 40)), bg, sh.filter(ImageFilter.GaussianBlur(10)))
def robot(name):
    p = os.path.join(D, 'fr2', name)
    fs = [Image.open(os.path.join(p, f)).convert('RGBA') for f in sorted(os.listdir(p))]
    box = None
    for f in fs:
        b = f.getchannel('A').getbbox()
        box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    bw, bh = box[2] - box[0], box[3] - box[1]
    s = min(RH / bh, 340 / bw)
    out = []
    for f in fs:
        c = f.crop(box).resize((round(bw * s), round(bh * s)), Image.LANCZOS)
        a = c.getchannel('A').point(lambda v: int(v * OP)); c.putalpha(a)
        fr = bg.copy(); fr.paste(c, (CX - c.width // 2, CY + RH // 2 - c.height), c)
        out.append(fr)
    return out
seqs = [robot(n) for n in ('wl', 'rover', 'inpipe')]
frames, dur = [], []
for i, s in enumerate(seqs):
    nxt = seqs[(i + 1) % 3][0]
    frames += s; dur += [HOLD] + [STEP] * (len(s) - 2) + [HOLD // 2]
    for k in range(1, XF + 1):
        frames.append(Image.blend(s[-1], nxt, k / (XF + 1))); dur.append(STEP)
frames[0].save(os.path.join(D, 'hero_still.jpg'), quality=85)
frames[20].save(os.path.join(D, 'hero_mid.jpg'), quality=85)
step = max(1, len(frames) // 12)
sample = Image.new('RGB', (W, H * len(frames[::step])))
for i, f in enumerate(frames[::step]): sample.paste(f, (0, i * H))
pal = sample.quantize(colors=140, method=Image.Quantize.MEDIANCUT)
g = [f.resize((1440, 225), Image.LANCZOS).quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
g[0].save(os.path.join(D, 'hero.gif'), save_all=True, append_images=g[1:], duration=dur, loop=0, optimize=False, disposal=1)
print(len(frames), sum(dur) / 1000, 's', os.path.getsize(os.path.join(D, 'hero.gif')))
