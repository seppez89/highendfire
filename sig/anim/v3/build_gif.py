# High End Fire signature photo v3: "you're the chase card".
# Finished look = Jonathon as a trading card in a GEM MT 10 graded slab. Animation:
# slab spins away -> sealed HEF booster pack drops in and wiggles -> top tears off with sparks ->
# four real cards from HEF stock rise out and fan like a hand -> Jonathon's card rises to the
# front as the hit (flash, light rays, holo foil) -> slab case forms round it and the grade
# label slams on (shockwave + sparks). Transparent ground: works on white and dark-mode mail.
# Run here: python3 crop_cards.py (once) then python3 build_gif.py -> hef-jonathon-pack-v3.gif
import math, os, random, colorsys
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
OUT = os.path.join(HERE, 'hef-jonathon-pack-v3.gif')
U = 3                                   # render pixels per display pixel
DW, DH = 100, 124                       # display size in the signature
W, H = DW*U, DH*U
OUTSCALE = 2/U                          # GIF stored at 2x display for retina
ORANGE = (224, 92, 42); HOT = (255, 140, 70); GOLD = (255, 200, 90); YEL = (242, 201, 76)
WHITE = (255, 255, 255); INK = (26, 26, 26)
BLACK_F = '/System/Library/Fonts/Supplemental/Arial Black.ttf'; BOLD_F = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
random.seed(11)
def font(p, s): return ImageFont.truetype(p, int(s*U))
def u(v): return int(round(v*U))

def rrect_mask(w, h, r):
    m = Image.new('L', (w*4, h*4), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w*4-1, h*4-1), radius=r*4, fill=255)
    return m.resize((w, h), Image.LANCZOS)

def ctext(d, xy, txt, f, fill, stroke=0, sfill=None, anchor='mm'):
    d.text(xy, txt, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sfill)

# ---------- assets ----------
CW, CH = u(46), u(64)                   # stock card size
STOCK = []
for n in ['charizard-vmax', 'gengar-mimikyu', 'mew-ex-jp', 'charizard-vstar']:
    c = Image.open(os.path.join(HERE, n+'.png')).convert('RGBA').resize((CW-u(2.4), CH-u(2.4)), Image.LANCZOS)
    card = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); ImageDraw.Draw(card).rounded_rectangle((0, 0, CW-1, CH-1), radius=u(3), fill=YEL+(255,))
    card.alpha_composite(c, (u(1.2), u(1.2))); card.putalpha(ImageChops.multiply(card.split()[3], rrect_mask(CW, CH, u(3))))
    STOCK.append(card)

JW, JH = u(54), u(75)                   # Jonathon's card
def make_jcard():
    c = Image.new('RGBA', (JW, JH), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, JW-1, JH-1), radius=u(3.5), fill=YEL+(255,))
    inner = Image.new('RGBA', (JW-u(5), JH-u(5)))   # fire-type panel, hot top to deep orange bottom
    for y in range(inner.height):
        t = y/inner.height; inner.paste(tuple(int(HOT[i]+(ORANGE[i]-HOT[i])*t) for i in range(3))+(255,), (0, y, inner.width, y+1))
    inner.putalpha(rrect_mask(inner.width, inner.height, u(2)))
    c.alpha_composite(inner, (u(2.5), u(2.5)))
    ctext(d, (u(4.5), u(7.4)), 'JONATHON', font(BLACK_F, 6.2), WHITE, stroke=u(0.6), sfill=INK, anchor='lm')
    ox, oy, r = JW-u(7.5), u(7.4), u(3.3)        # fire energy orb
    d.ellipse((ox-r, oy-r, ox+r, oy+r), fill=(200, 40, 25), outline=WHITE, width=max(1, u(0.5)))
    d.polygon([(ox, oy-r*0.65), (ox+r*0.45, oy+r*0.45), (ox-r*0.45, oy+r*0.45)], fill=GOLD)
    # art window: real headshot (inside its baked orange ring)
    src = Image.open(os.path.join(ROOT, 'images/jonathon-headshot-styled.png')).convert('RGBA')
    flat = Image.new('RGBA', src.size, (40, 40, 40, 255)); flat.alpha_composite(src)
    aw, ah = JW-u(9), u(38)
    sw = 290; sh = int(sw*ah/aw); art = flat.crop((35, 34, 35+sw, 34+sh)).resize((aw, ah), Image.LANCZOS)
    ax, ay = u(4.5), u(12)
    d.rectangle((ax-u(0.9), ay-u(0.9), ax+aw+u(0.9)-1, ay+ah+u(0.9)-1), fill=(235, 235, 240))
    c.alpha_composite(art, (ax, ay))
    by = ay+ah+u(2.5)                            # stage strip + "attack" line
    d.rounded_rectangle((u(5), by, JW-u(5), by+u(6)), radius=u(1.5), fill=(255, 236, 200))
    ctext(d, (JW//2, by+u(3)), 'COLLECTOR', font(BLACK_F, 4.2), ORANGE)
    ctext(d, (u(6), by+u(10.5)), 'Pulls the hits.', font(BOLD_F, 3.6), WHITE, anchor='lm')
    ctext(d, (JW-u(6), by+u(10.5)), '10', font(BLACK_F, 4.6), WHITE, anchor='rm')
    ctext(d, (JW//2, JH-u(4.6)), 'HIGH END FIRE', font(BLACK_F, 3.2), INK)
    c.putalpha(ImageChops.multiply(c.split()[3], rrect_mask(JW, JH, u(3.5))))
    return c
JCARD = make_jcard()

def hsv(h, s=0.55): return tuple(int(v*255) for v in colorsys.hsv_to_rgb(h % 1, s, 1))
def holo(img, pos, strength=1.0):
    """Rainbow foil band sweeping diagonally across a card, like tilting it under a light."""
    w, h = img.size; ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    x0 = -w*1.2+pos*w*2.8
    for i in range(14):
        o = x0+i*w*0.06; a = int(105*strength*math.sin(math.pi*(i+0.5)/14))
        d.polygon([(o, 0), (o+w*0.07, 0), (o+w*0.07-h*0.6, h), (o-h*0.6, h)], fill=hsv(i/14+pos*0.3)+(a,))
    ov = ov.filter(ImageFilter.GaussianBlur(u(1.5)))
    st = Image.new('RGBA', img.size, (0, 0, 0, 0)); x = x0+w*0.42
    ImageDraw.Draw(st).polygon([(x, 0), (x+w*0.05, 0), (x+w*0.05-h*0.6, h), (x-h*0.6, h)], fill=WHITE+(int(160*strength),))
    ov.alpha_composite(st.filter(ImageFilter.GaussianBlur(u(1))))
    ov.putalpha(ImageChops.multiply(ov.split()[3], img.split()[3]))
    o = img.copy(); o.alpha_composite(ov); return o

PW, PHh = u(60), u(88)                  # booster pack
def make_pack():
    p = Image.new('RGBA', (PW, PHh), (0, 0, 0, 0))
    body = Image.new('RGBA', (PW, PHh))
    for y in range(PHh):                 # foil: deep red -> orange -> deep red
        t = y/PHh; k = 0.5+0.5*math.cos((t-0.45)*math.pi*1.6)
        body.paste(tuple(int((120, 22, 18)[i]+((235, 100, 40)[i]-(120, 22, 18)[i])*k) for i in range(3))+(255,), (0, y, PW, y+1))
    d = ImageDraw.Draw(body)
    g = Image.new('RGBA', (PW, PHh), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((PW*0.1, PHh*0.25, PW*0.9, PHh*0.7), fill=GOLD+(110,))
    body.alpha_composite(g.filter(ImageFilter.GaussianBlur(u(7))))
    logo = Image.open(os.path.join(ROOT, 'images/logo-dark.png')).convert('RGBA')
    lw = int(PW*0.8); logo = logo.resize((lw, int(logo.height*lw/logo.width)), Image.LANCZOS)
    sh = Image.new('RGBA', logo.size, (0, 0, 0, 0)); sh.putalpha(logo.split()[3].point(lambda v: int(v*0.7)))
    body.alpha_composite(sh.filter(ImageFilter.GaussianBlur(u(0.8))), ((PW-lw)//2+u(0.6), int(PHh*0.36)+u(0.6)))
    body.alpha_composite(logo, ((PW-lw)//2, int(PHh*0.36)))
    ctext(ImageDraw.Draw(body), (PW//2, int(PHh*0.8)), 'BOOSTER', font(BLACK_F, 5), WHITE, stroke=u(0.5), sfill=(90, 15, 10))
    m = Image.new('L', (PW, PHh), 0); md = ImageDraw.Draw(m)   # crimped (zig-zag) seals top and bottom
    zz = u(2.2); top = [(0, zz)]; bot = []
    for i in range(0, PW+1, zz*2): top += [(i, zz), (i+zz, 0)]
    for i in range(0, PW+1, zz*2): bot += [(i, PHh-zz), (i+zz, PHh)]
    md.polygon(top+[(PW, zz), (PW, PHh-zz)]+bot[::-1]+[(0, PHh-zz)], fill=255)
    body.putalpha(m); p.alpha_composite(body)
    ImageDraw.Draw(p).line((0, u(9), PW, u(9)), fill=(255, 220, 180, 120), width=max(1, u(0.4)))   # tear line
    return p
PACK = make_pack()
TEAR = u(9)

SW, SH = u(70), u(110)                  # graded slab
def make_slab():
    s = Image.new('RGBA', (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    d.rounded_rectangle((0, 0, SW-1, SH-1), radius=u(4), fill=(196, 202, 211, 255), outline=(140, 147, 158, 255), width=u(1))
    d.rounded_rectangle((u(1.6), u(1.6), SW-u(1.6), SH-u(1.6)), radius=u(3), outline=(236, 239, 244, 255), width=u(0.6))
    lx0, ly0, lx1, ly1 = u(4), u(4), SW-u(4), u(23)         # label
    d.rectangle((lx0, ly0, lx1, ly1), fill=WHITE)
    d.rectangle((lx0, ly0, lx1, ly0+u(1.4)), fill=ORANGE); d.rectangle((lx0, ly1-u(1.4), lx1, ly1), fill=ORANGE)
    ctext(d, (lx0+u(2.5), ly0+u(6.5)), 'JONATHON', font(BLACK_F, 5.4), INK, anchor='lm')
    ctext(d, (lx0+u(2.5), ly0+u(12.5)), 'HIGH END FIRE', font(BOLD_F, 3.6), (110, 110, 110), anchor='lm')
    ctext(d, (lx1-u(2.5), ly0+u(5.8)), 'GEM MT', font(BLACK_F, 3.4), INK, anchor='rm')
    ctext(d, (lx1-u(2.5), ly0+u(12.3)), '10', font(BLACK_F, 8), ORANGE, anchor='rm')
    d.rounded_rectangle((u(5), u(27), SW-u(5), SH-u(4)), radius=u(2), fill=(172, 179, 190, 255))   # card well
    return s
SLAB = make_slab()
SLAB_CARD = (SW//2, u(27)+(SH-u(4)-u(27))//2)         # card centre inside the slab
def glare(img, pos):
    w, h = img.size; ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); x = -w+pos*w*2.6
    ImageDraw.Draw(ov).polygon([(x, 0), (x+w*0.18, 0), (x+w*0.18-h*0.5, h), (x-h*0.5, h)], fill=WHITE+(85,))
    ov = ov.filter(ImageFilter.GaussianBlur(u(1.2))); ov.putalpha(ImageChops.multiply(ov.split()[3], img.split()[3]))
    o = img.copy(); o.alpha_composite(ov); return o

def slabbed(card_pos=None, label_scale=1.0, glare_pos=None):
    s = SLAB.copy()
    if card_pos is not None: s.alpha_composite(card_pos, (SLAB_CARD[0]-card_pos.width//2, SLAB_CARD[1]-card_pos.height//2))
    if glare_pos is not None: s = glare(s, glare_pos)
    return s
JC_IN_SLAB = JCARD.resize((int(JW*0.96), int(JH*0.96)), Image.LANCZOS)

# ---------- drawing helpers ----------
def place(c, img, cx, cy, rot=0, scale=1.0, alpha=1.0):
    if scale != 1.0: img = img.resize((max(1, int(img.width*scale)), max(1, int(img.height*scale))), Image.LANCZOS)
    if rot: img = img.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 1: img = img.copy(); img.putalpha(img.split()[3].point(lambda v: int(v*alpha)))
    c.alpha_composite(img, (int(cx-img.width/2), int(cy-img.height/2)))

def place_pivot(c, img, px, py, rot, lift=0):
    """Rotate a card about its bottom centre (a hand of cards fans from one point)."""
    tall = Image.new('RGBA', (img.width, img.height*2), (0, 0, 0, 0)); tall.alpha_composite(img, (0, 0))
    place(c, tall, px, py-lift, rot)

def rays(c, cx, cy, t, strength):
    r = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(r); L = u(70)
    for k in range(12):
        a = math.radians(k*30+t*40); b = math.radians(k*30+t*40+11)
        d.polygon([(cx, cy), (cx+L*math.cos(a), cy+L*math.sin(a)), (cx+L*math.cos(b), cy+L*math.sin(b))], fill=(GOLD if k % 2 else HOT)+(int(235*strength),))
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((cx-u(46), cy-u(46), cx+u(46), cy+u(46)), fill=255)
    r.putalpha(ImageChops.multiply(r.split()[3], m.filter(ImageFilter.GaussianBlur(u(6)))))
    c.alpha_composite(r)

def burst(c, cx, cy, p, n=16, rad=30, cols=(GOLD, HOT, WHITE)):
    """Spark streaks flying out from a point (p 0..1)."""
    d = ImageDraw.Draw(c); e = 1-(1-p)**2; a_ = 255 if p < 0.6 else int(255*(1-p)/0.4)
    for k in range(n):
        ang = 2*math.pi*k/n+0.3; dist = u(rad)*(0.55+0.45*((k*7) % 5)/4)*e
        x, y = cx+math.cos(ang)*dist, cy+math.sin(ang)*dist+u(8)*p*p
        x2, y2 = cx+math.cos(ang)*(dist-u(5)), cy+math.sin(ang)*(dist-u(5))+u(8)*p*p
        if dist > u(5): d.line((x2, y2, x, y), fill=cols[k % 3]+(a_,), width=u(1.1))

def wave(c, cx, cy, p, w0, h0):
    d = ImageDraw.Draw(c); g = u(20)*p
    d.rounded_rectangle((cx-w0/2-g, cy-h0/2-g, cx+w0/2+g, cy+h0/2+g), radius=u(4)+g, outline=HOT+(int(230*(1-p)),), width=max(1, int(u(1.8)*(1-p))+1))

CX, CY = W//2, u(63)
def blank(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))

# ---------- timeline ----------
F = []
def add(img, ms): F.append((img, ms))
final_slab = slabbed(JC_IN_SLAB)
def final_frame(gl=None):
    c = blank(); place(c, slabbed(JC_IN_SLAB, glare_pos=gl) if gl is not None else final_slab, CX, CY); return c

add(final_frame(), 2200)
for i in range(6): add(final_frame(i/5), 45)                     # glare runs down the slab
add(final_frame(), 700)
for k, (sc, rot) in enumerate([(0.92, 12), (0.6, 40), (0.25, 80)]):  # slab spins away
    c = blank(); place(c, final_slab, CX, CY, rot=rot, scale=sc, alpha=1-k*0.25); add(c, 35)

for y, rot in [(-70, -8), (-30, -4), (6, 2), (-3, -1), (0, 0)]:     # pack drops in and lands
    c = blank(); place(c, PACK, CX, CY+u(y), rot=rot); add(c, 40)
for rot in [4, -4, 3, 0]:                                           # wiggle: what's inside?
    c = blank(); place(c, PACK, CX, CY, rot=rot); add(c, 55)
add(c, 160)

top = PACK.crop((0, 0, PW, TEAR)); body = PACK.crop((0, TEAR, PW, PHh))
py0 = CY-PHh//2
for k in range(5):                                                  # top tears off with sparks
    p = (k+1)/5; c = blank()
    place(c, body, CX, py0+TEAR+body.height//2)
    place(c, top, CX+u(24)*p, py0+TEAR//2-u(26)*p*p, rot=-35*p, alpha=1-p*0.6)
    burst(c, CX+u(10), py0+TEAR, p, n=12, rad=22); add(c, 45)

fan_px, fan_py = CX, py0+TEAR+u(64)                               # cards rise out of the pack
for k in range(5):
    p = (k+1)/5; c = blank()
    for j, card in enumerate(STOCK):
        place(c, card, CX+u((j-1.5)*1.2), py0+TEAR+CH//2+u(4)-u(46)*p*(1-0.06*j)+u(j))
    place(c, body, CX, py0+TEAR+body.height//2)
    add(c, 40)
ANG = [24, 8, -8, -24]
for k in range(6):                                                  # pack falls away, cards fan out like a hand
    p = (k+1)/6; e = 1-(1-p)**3; c = blank()
    for j, card in enumerate(STOCK):
        place_pivot(c, card, fan_px, fan_py-u(10)*e, ANG[j]*e, lift=0)
    place(c, body, CX, py0+TEAR+body.height//2+u(70)*p*p, alpha=1-p*0.5)
    add(c, 40)
def hand(c, glint=None, drop=0.0, spread=1.0):
    for j, card in enumerate(STOCK):
        cd = holo(card, glint, 0.8) if glint is not None else card
        place_pivot(c, cd, fan_px, fan_py-u(10)+u(40)*drop*drop, ANG[j]*spread, lift=0)
for i in range(6):                                                  # holo glint runs across the hand
    c = blank(); hand(c, glint=i/5); add(c, 50)
c = blank(); hand(c); add(c, 260)

hit_y = CY
for k in range(7):                                                  # THE HIT: his card rises from behind the hand
    p = (k+1)/7; e = 1-(1-p)**3; c = blank()
    if p > 0.3: rays(c, CX, hit_y, k*0.12, min(1, (p-0.3)*2))
    hand(c, drop=p, spread=1+0.4*p)
    sc = 0.55+0.45*e
    jc = JCARD.copy()
    if k >= 4:
        f = Image.new('RGBA', jc.size, WHITE+(int(255*(0.9-(k-4)*0.3)),)); f.putalpha(ImageChops.multiply(f.split()[3], jc.split()[3])); jc.alpha_composite(f)
    place(c, jc, CX, fan_py-u(30)-(fan_py-u(30)-hit_y)*e, rot=(1-e)*-10, scale=sc)
    if k == 4: burst(c, CX, hit_y, 0.35, n=18, rad=44)
    if k == 5: burst(c, CX, hit_y, 0.6, n=18, rad=44)
    if k == 6: burst(c, CX, hit_y, 0.85, n=18, rad=44)
    add(c, 45)
for i in range(9):                                                  # holo foil sweep across HIS card, rays turning
    c = blank(); rays(c, CX, hit_y, 1+i*0.12, 1.0); place(c, holo(JCARD, i/8), CX, hit_y); add(c, 55)

for k, (sc, al) in enumerate([(1.3, 0.35), (1.15, 0.7), (1.0, 1.0)]):   # slab case forms round the card
    c = blank(); rays(c, CX, hit_y, 2.1+k*0.12, 1-k*0.33)
    s = SLAB.copy(); s.putalpha(s.split()[3].point(lambda v: int(v*al)))
    place(c, s, CX, CY, scale=sc)
    place(c, JC_IN_SLAB, CX-SW//2+SLAB_CARD[0], CY-SH//2+SLAB_CARD[1])
    add(c, 40)
LBL = SLAB.crop((u(3), u(3), SW-u(3), u(24)))
for k, (sc, rot, dy) in enumerate([(1.8, -10, -14), (1.35, -5, -6), (0.92, 1, 1), (1.06, -1, 0), (0.98, 0, 0), (1.0, 0, 0)]):
    c = blank(); s = SLAB.copy(); ImageDraw.Draw(s).rectangle((u(3), u(3), SW-u(3), u(24)), fill=(196, 202, 211, 255))
    s.alpha_composite(JC_IN_SLAB, (SLAB_CARD[0]-JC_IN_SLAB.width//2, SLAB_CARD[1]-JC_IN_SLAB.height//2))
    place(c, s, CX, CY)
    place(c, LBL, CX, CY-SH//2+u(13.5)+u(dy), rot=rot, scale=sc)        # GEM MT 10 label slams on
    if k >= 2: wave(c, CX, CY, min(1, (k-2)/3.5), SW, SH); burst(c, CX, CY-SH//2+u(13), (k-1)/5, n=16, rad=36)
    add(c, 40)
add(final_frame(), 60)

# ---------- encode: transparent GIF with delta frames ----------
from PIL import Image as _I
def shrink(f): return f.convert('RGBa').resize((int(W*OUTSCALE), int(H*OUTSCALE)), _I.LANCZOS).convert('RGBA')
imgs = [shrink(f) for f, _ in F]; durs = [d for _, d in F]; w, h = imgs[0].size
CUT = 110
pick = [0, 14, 30, 36, 50, 60]
strip = Image.new('RGB', (w*len(pick), h))
for k, i in enumerate(pick): strip.paste(imgs[min(i, len(imgs)-1)].convert('RGB'), (k*w, 0))
gp = strip.quantize(colors=170, method=Image.Quantize.MEDIANCUT)
pal = (gp.getpalette()[:510]+[0]*768)[:765]+[255, 0, 255]; gp.putpalette(pal)
full = []
for im in imgs:
    p = im.convert('RGB').quantize(palette=gp, dither=Image.Dither.NONE)
    p.paste(255, mask=im.split()[3].point(lambda v: 255 if v < CUT else 0)); full.append(p)
disp, q = [], [full[0].copy()]
for i in range(1, len(full)):
    a, b = full[i-1], full[i]
    ta = a.point(lambda v: 255 if v == 255 else 0, 'L'); tb = b.point(lambda v: 255 if v == 255 else 0, 'L')
    clear = ImageChops.subtract(tb, ta).getbbox() is not None
    disp.append(2 if clear else 1)
    if clear: q.append(b.copy()); continue
    eq = Image.eval(ImageChops.difference(a, b).convert('L'), lambda v: 255 if v == 0 else 0)
    dlt = b.copy(); dlt.paste(255, mask=eq); q.append(dlt)
disp.append(2)
for p in q: p.info['transparency'] = 255
q[0].save(OUT, save_all=True, append_images=q[1:], duration=durs, loop=0, optimize=False, disposal=disp, transparency=255)

# check sheet: each key moment on white (top) and dark mail (bottom), decoded from the GIF itself
g = Image.open(OUT); frames, starts, tt = [], [], 0
for i in range(g.n_frames): g.seek(i); frames.append(g.convert('RGBA')); starts.append(tt); tt += g.info.get('duration', 0)
keys = [0, 12, 21, 27, 40, 47, 53, 58, len(F)-3, len(F)-1]
keys = [max(k for k, st in enumerate(starts) if st <= sum(durs[:j])) for j in keys]
sheet = Image.new('RGB', (w*len(keys), h*2), WHITE); sheet.paste((24, 24, 24), (0, h, w*len(keys), h*2))
for k, i in enumerate(keys):
    for row in range(2): sheet.paste(frames[i], (k*w, row*h), frames[i])
sheet.save(os.path.join(HERE, 'frames-sheet.png'))
print(len(F), 'frames', sum(durs), 'ms', os.path.getsize(OUT)//1024, 'KB', (w, h))
