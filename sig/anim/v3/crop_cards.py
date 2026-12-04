# Crop each stock card photo down to the card (boxes measured by hand off the photos; cards shot flat on wood).
import os
from PIL import Image, ImageDraw
P = os.path.expanduser('~/claude/highendfire/images/products/')
CARDS = {'charizard-vmax': ('charizard-vmax-swsh261-promo-1.jpg', (214, 454, 817, 1298)),
         'charizard-vstar': ('charizard-vstar-swsh262-promo-1.jpg', (171, 459, 790, 1335)),
         'gengar-mimikyu': ('gengar-mimikyu-gx-53-team-up-1.jpg', (187, 427, 838, 1319)),
         'mew-ex-jp': ('mew-ex-024-shiny-collection-jp-1.jpg', (198, 374, 854, 1298))}
for name, (f, (x0, y0, x1, y1)) in CARDS.items():
    im = Image.open(P+f).convert('RGB'); w, h = x1-x0, y1-y0; ix, iy = int(w*0.035), int(h*0.03)
    c = im.crop((x0+ix, y0+iy, x1-ix, y1-iy)).resize((300, 420), Image.LANCZOS).convert('RGBA')
    m = Image.new('L', c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 299, 419), radius=16, fill=255); c.putalpha(m)
    c.save(name+'.png')
