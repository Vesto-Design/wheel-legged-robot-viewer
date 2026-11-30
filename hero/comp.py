import sys, os
from PIL import Image, ImageDraw, ImageFilter
D = os.path.dirname(os.path.abspath(__file__))
W, H = 1920, 300
CX, CY, RH = int(W * 0.78), 182, 206
NAVY, INDIGO = (18, 14, 87), (61, 47, 229)

bg = Image.new('RGB', (W, H), NAVY)
glow = Image.new('L', (W, H), 0)
ImageDraw.Draw(glow).ellipse((CX - 330, CY - 210, CX + 330, CY + 230), fill=150)
glow = glow.filter(ImageFilter.GaussianBlur(120))
bg = Image.composite(Image.new('RGB', (W, H), INDIGO), bg, glow)
# faint left glow for balance
g2 = Image.new('L', (W, H), 0)
ImageDraw.Draw(g2).ellipse((-300, -200, 500, 500), fill=60)
bg = Image.composite(Image.new('RGB', (W, H), INDIGO), bg, g2.filter(ImageFilter.GaussianBlur(160)))
# floor shadow
sh = Image.new('L', (W, H), 0)
ImageDraw.Draw(sh).ellipse((CX - 150, CY + RH // 2 - 14, CX + 150, CY + RH // 2 + 14), fill=140)
bg = Image.composite(Image.new('RGB', (W, H), (8, 6, 40)), bg, sh.filter(ImageFilter.GaussianBlur(10)))

def robot(name):
    fs = [Image.open(os.path.join(D, 'fr', name, f)).convert('RGBA') for f in sorted(os.listdir(os.path.join(D, 'fr', name)))]
    box = None
    for f in fs:
        b = f.getchannel('A').getbbox()
        box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    bw, bh = box[2] - box[0], box[3] - box[1]
    s = min(RH / bh, 320 / bw)
    out = []
    for f in fs:
        c = f.crop(box).resize((round(bw * s), round(bh * s)), Image.LANCZOS)
        fr = bg.copy()
        fr.paste(c, (CX - c.width // 2, CY + RH // 2 - c.height), c)
        out.append(fr)
    return out

seqs = [robot(n) for n in ('wl', 'rover', 'inpipe')]
frames = []
XF = 4
for i, s in enumerate(seqs):
    nxt = seqs[(i + 1) % 3][0]
    frames += s[:-1]
    for k in range(1, XF + 1):
        frames.append(Image.blend(s[-1], nxt, k / (XF + 1)))
q = int(sys.argv[1]) if len(sys.argv) > 1 else 70
frames[0].save(os.path.join(D, 'hero.webp'), save_all=True, append_images=frames[1:], duration=75, loop=0, quality=q, method=6)
frames[0].save(os.path.join(D, 'hero_still.jpg'), quality=85)
frames[45].save(os.path.join(D, 'hero_mid.jpg'), quality=85)
print(len(frames), os.path.getsize(os.path.join(D, 'hero.webp')))
