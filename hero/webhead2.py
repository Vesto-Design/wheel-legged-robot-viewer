import sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
DIM = float(sys.argv[1]) if len(sys.argv) > 1 else 0.55
src = Image.open('viewer-repo/webinar/img/hero.jpg').convert('RGB')
W, H = 2400, 375
bgc = src.getpixel((20, 20))
crop = src.crop((300, 230, 1700, 1200))           # rover plus reflection
s = H * float(sys.argv[2]) / crop.height
crop = crop.resize((round(crop.width * s), round(crop.height * s)), Image.LANCZOS)
crop = ImageEnhance.Brightness(crop).enhance(DIM)
bg = Image.new('RGB', (W, H), tuple(int(c * DIM) for c in bgc))
m = Image.new('L', crop.size, 0)
ImageDraw.Draw(m).rectangle((60, 30, crop.width - 60, crop.height - 30), fill=255)
m = m.filter(ImageFilter.GaussianBlur(40))
x, y = (W - crop.width) // 2, H - crop.height + int(sys.argv[4])
bg.paste(crop, (x, y), m)
bg.save(sys.argv[3], quality=86, optimize=True)
bg.resize((1200, 188)).save('hero/look.jpg', quality=85)
print(bgc, crop.size)
