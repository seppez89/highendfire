# High End Fire animated signature photo ("pulled a hit").
# Same canvas, timing style and palette rules as the Essetech (Emma/Jonathon) and BTF
# builders, but on the HEF black card: dark ground, fire + holo foil.
# Sequence: finished look -> label pops off, ring burns out -> disc flips to its
# HEF card back -> flips again with a flash to reveal him -> rainbow holo foil sweep
# -> fire ring ignites with embers -> "GEM MINT 10" grade label SLAMS on.
# Run from this folder: python3 build_gif.py -> hef-jonathon-holo.gif + frames-sheet.png
import math, os, random
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = 'hef-jonathon-holo-v2.gif'   # v2: transparent ground, works on white and dark mail
S = 2; W, H = 150*S, 140*S; PH = 100*S; PX = (W-PH)//2; PY = 5*S
BG = (17, 17, 17)                       # card ground (signature table is solid #111111)
ORANGE = (224, 92, 42); HOT = (255, 140, 70); GOLD = (255, 200, 90); WHITE = (255, 255, 255)
CX, CY = PX+PH//2, PY+PH//2; RR = PH//2+3*S
random.seed(7)

def circ(img, n=PH):
    im = img.convert('RGBA').resize((n, n), Image.LANCZOS)
    m = Image.new('L', (n*4, n*4), 0); ImageDraw.Draw(m).ellipse((0, 0, n*4-1, n*4-1), 255)
    im.putalpha(m.resize((n, n), Image.LANCZOS)); return im

# the styled headshot has an orange ring baked in; crop inside it so only our ring shows
src = Image.open(os.path.join(ROOT, 'images/jonathon-headshot-styled.png')).convert('RGBA')
flat = Image.new('RGBA', src.size, BG+(255,)); flat.alpha_composite(src)
photo = circ(flat.crop((26, 26, 334, 334)))
mask = photo.split()[3]

# card back: dark disc, orange rim, HEF logo, faint diagonal hatch
def make_back():
    b = Image.new('RGBA', (PH, PH), (28, 22, 20, 255)); d = ImageDraw.Draw(b)
    for k in range(-PH, PH*2, 7*S): d.line((k, 0, k-PH, PH), fill=(52, 34, 26, 255), width=S)
    g = Image.new('RGBA', (PH, PH), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((PH*0.2, PH*0.2, PH*0.8, PH*0.8), fill=ORANGE+(90,))
    b.alpha_composite(g.filter(ImageFilter.GaussianBlur(10*S)))
    logo = Image.open(os.path.join(ROOT, 'images/logo-dark.png')).convert('RGBA')
    lw = int(PH*0.72); logo = logo.resize((lw, int(logo.height*lw/logo.width)), Image.LANCZOS)
    b.alpha_composite(logo, ((PH-lw)//2, (PH-logo.height)//2))
    ImageDraw.Draw(b).ellipse((S, S, PH-S, PH-S), outline=ORANGE+(255,), width=2*S)
    b.putalpha(mask); return b
back = make_back()

# grade label (the "sticker"): white slab label, red band, GEM MINT 10
def make_label():
    f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Black.ttf', 11*S)
    txt = 'GEM MINT 10'; bb = f.getbbox(txt); tw, th = bb[2]-bb[0], bb[3]-bb[1]
    lw, lh = tw+14*S, th+10*S
    L = Image.new('RGBA', (lw+4*S, lh+4*S), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((2*S, 2*S, lw+2*S, lh+2*S), radius=4*S, fill=WHITE+(255,))
    d.rounded_rectangle((4*S, 4*S, lw, lh), radius=3*S, fill=ORANGE+(255,))
    d.text((2*S+(lw-tw)//2-bb[0], 2*S+(lh-th)//2-bb[1]), txt, font=f, fill=WHITE)
    return L
stk = make_label()

def put_label(c, scale=1.0, rot=-4, dy=0, alpha=1.0):
    s = stk.resize((max(1, int(stk.width*scale)), max(1, int(stk.height*scale))), Image.LANCZOS).rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 1: s.putalpha(s.split()[3].point(lambda v: int(v*alpha)))
    cx, cy = W//2, PY+PH-4*S+stk.height//2+dy
    c.alpha_composite(s, (cx-s.width//2, cy-s.height//2))

def hsv(h):
    import colorsys
    return tuple(int(v*255) for v in colorsys.hsv_to_rgb(h % 1, 0.55, 1))

def holo(img, pos, strength=1.0):
    """Rainbow foil band sweeping diagonally across the photo, like a holo card tilting."""
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    x0 = -PH*1.1+pos*PH*2.4
    for i in range(14):
        o = x0+i*5*S; a = int(95*strength*math.sin(math.pi*(i+0.5)/14))
        d.polygon([(o, 0), (o+6*S, 0), (o+6*S-PH*0.55, PH), (o-PH*0.55, PH)], fill=hsv(i/14+pos*0.3)+(a,))
    ov = ov.filter(ImageFilter.GaussianBlur(3*S))
    # bright specular streak in the middle of the band
    st = Image.new('RGBA', img.size, (0, 0, 0, 0)); x = x0+35*S
    ImageDraw.Draw(st).polygon([(x, 0), (x+4*S, 0), (x+4*S-PH*0.55, PH), (x-PH*0.55, PH)], fill=WHITE+(int(150*strength),))
    ov.alpha_composite(st.filter(ImageFilter.GaussianBlur(2*S)))
    ov.putalpha(ImageChops.multiply(ov.split()[3], img.split()[3]))
    o = img.copy(); o.alpha_composite(ov); return o

# fixed ember particles: angle on ring, rise speed, size, phase
EMBERS = [(random.uniform(0, 360), random.uniform(18, 34), random.uniform(1.0, 2.2), random.random()) for _ in range(22)]
FLAMES = [(a, random.uniform(0.6, 1.3), random.random()) for a in range(0, 360, 8)]

def pt(deg, r=RR):
    a = math.radians(deg-90); return (CX+r*math.cos(a), CY+r*math.sin(a))

def frame(face, label=None, ring=0.0, glow=0.0, flip=1.0, flash=0.0, fire=0.0, t=0.0,
          embers=0.0, wave=0.0, sparks=0.0, burn=0.0):
    c = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    glow = 0  # no soft glow: GIF transparency is on/off, a glow would leave a hard halo
    if glow:
        g = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse((PX-6*S, PY-6*S, PX+PH+6*S, PY+PH+6*S), fill=ORANGE+(int(200*glow),))
        c.alpha_composite(g.filter(ImageFilter.GaussianBlur(7*S)))
    if wave:  # shockwave ring expanding from the photo
        w = Image.new('RGBA', (W, H), (0, 0, 0, 0)); r = RR+int(wave*28*S)
        ImageDraw.Draw(w).ellipse((CX-r, CY-r, CX+r, CY+r), outline=HOT+(int(230*(1-wave)),), width=max(1, int(3*S*(1-wave))+1))
        c.alpha_composite(w)
    # coin flip: squash horizontally; flip in (-1..1), sign picks the side shown
    side = face if flip >= 0 else back
    sx = max(1, int(PH*abs(flip)))
    p = side.resize((sx, PH), Image.LANCZOS)
    if abs(flip) < 1:  # darken the edge-on moment a little for a 3D feel
        sh = Image.new('RGBA', p.size, (0, 0, 0, int(120*(1-abs(flip)))))
        sh.putalpha(ImageChops.multiply(sh.split()[3], p.split()[3])); p.alpha_composite(sh)
    c.alpha_composite(p, (CX-sx//2, PY))
    if flash:
        f = Image.new('RGBA', p.size, WHITE+(int(255*flash),)); f.putalpha(ImageChops.multiply(f.split()[3], p.split()[3]))
        c.alpha_composite(f, (CX-sx//2, PY))
    if ring:  # ring drawn on both ways from the bottom, orange -> gold at the meeting point
        r = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(r); half = 180*ring
        for a0 in range(0, int(half), 3):
            col = tuple(int(ORANGE[i]+(HOT[i]-ORANGE[i])*a0/180) for i in range(3))
            for sgn in (1, -1):
                a = 180+sgn*a0; lo, hi = sorted((a, a+sgn*min(4, half-a0)))
                d.arc((CX-RR, CY-RR, CX+RR, CY+RR), lo-90, hi-90, fill=col+(255,), width=3*S)
        c.alpha_composite(r)
    if fire:  # soft flames: blobs rising off the ring, shrinking and cooling, kept outside the photo
        fl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(fl)
        for a, h, ph in FLAMES:
            if burn and a > 360*(1-burn): continue
            for j in range(4):
                u = (t*1.6+ph+j/4) % 1.0
                x, y = pt(a, RR+S); out = 2*S+u*5*S*h
                x += math.sin(math.radians(a))*out*0.6; y -= u*14*S*h*fire+out*0.3
                x += math.sin(u*8+ph*9)*1.5*S
                r_ = (4.2-3.2*u)*S*(0.6+0.4*fire)
                col = GOLD if u < 0.25 else HOT if u < 0.55 else ORANGE if u < 0.8 else (170, 40, 20)
                d.ellipse((x-r_, y-r_, x+r_, y+r_), fill=col+(int(230*fire*(1-u*0.7)),))
        fl = fl.filter(ImageFilter.GaussianBlur(1.8*S))
        cut = Image.new('L', (W, H), 255); ImageDraw.Draw(cut).ellipse((CX-RR+2*S, CY-RR+2*S, CX+RR-2*S, CY+RR-2*S), fill=0)
        fl.putalpha(ImageChops.multiply(fl.split()[3], cut))
        c.alpha_composite(fl); c.alpha_composite(fl)
    if embers:  # glowing embers drifting up and out
        em = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(em)
        for a, sp, sz, ph in EMBERS:
            u = (t*0.9+ph) % 1.0
            x, y = pt(a, RR+u*sp*S*0.6); y -= u*sp*S; x += math.sin(u*9+ph*6)*3*S
            al = int(255*embers*math.sin(math.pi*u)); r_ = sz*S
            if al > 10: d.ellipse((x-r_, y-r_, x+r_, y+r_), fill=(GOLD if ph > 0.5 else HOT)+(al,))
        c.alpha_composite(em.filter(ImageFilter.GaussianBlur(0.8*S))); c.alpha_composite(em)
    if label is not None: put_label(c, **label)
    if sparks:  # spark burst off both ends of the label
        sp = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sp); oy = PY+PH+6*S
        e = 1-(1-sparks)**2
        for k in range(18):
            side_ = 1 if k % 2 else -1; ox = W//2+side_*36*S
            ang = math.radians(10+(k//2)*9); dist = (20+(k*7) % 16)*S*e
            x = ox+side_*math.cos(ang)*dist*1.3; y = oy-math.sin(ang)*dist+14*S*sparks**2
            a = 255 if sparks < 0.6 else int(255*(1-sparks)/0.4)
            x2 = x-side_*math.cos(ang)*4*S; y2 = y+math.sin(ang)*4*S
            d.line((x2, y2, x, y), fill=[GOLD, HOT, WHITE][k % 3]+(a,), width=int(1.6*S))
        c.alpha_composite(sp)
    return c

F = []
final = frame(photo, {}, ring=1, glow=0.25)
F.append((final, 3200))                                                  # finished look first (old Outlook shows only this)
for k, sc in enumerate([1.12, 0.7, 0.3]):                                # label pops off
    F.append((frame(photo, {'scale': sc, 'alpha': 1-k*0.35}, ring=1, glow=0.25), 35))
for i in range(6):                                                       # ring burns out into embers
    F.append((frame(photo, ring=1-(i+1)/6, fire=0.8*(1-i/6), t=i*0.08, embers=0.6, burn=(i+1)/6), 35))
for fl in [0.6, 0.15, -0.3, -0.75, -1.0]:                                # flip to the HEF card back
    F.append((frame(photo, flip=fl), 35))
F.append((frame(photo, flip=-1.0, glow=0.35), 380))                       # hold on the back: what did we pull?
for fl in [-0.7, -0.2, 0.25, 0.7]:                                       # flip back to reveal him
    F.append((frame(photo, flip=fl, glow=0.4), 30))
for fl, gl in [(0.9, 0.8), (0.5, 0.65), (0.2, 0.45), (0.0, 0.3)]:        # reveal flash
    F.append((frame(photo, flash=fl, glow=gl), 40))
n = 10
for i in range(n):                                                       # holo foil sweep
    p = i/(n-1); F.append((frame(holo(photo, p), glow=0.3), 55))
n = 12
for i in range(n):                                                       # fire ring ignites from the bottom
    p = (i+1)/n; F.append((frame(photo, ring=p, fire=min(1, p*1.4), t=0.3+i*0.07, embers=p, glow=0.2+0.5*p), 45))
for i in range(6):                                                       # blaze + embers
    F.append((frame(photo, ring=1, fire=1, t=1.2+i*0.07, embers=1, glow=0.7), 50))
slam = [(1.6, -14, -6*S), (1.25, -8, -2*S), (0.86, -1, S), (1.08, -6, 0), (0.97, -3, 0), (1.01, -4.5, 0), (1.0, -4, 0), (1.0, -4, 0)]
for k, (sc, rot, dy) in enumerate(slam):                                 # GEM MINT 10 slams on, shockwave + sparks, fire dies down
    w = min(1, k/5) if k >= 2 else 0
    fire = max(0, 1-k/7)
    F.append((frame(photo, {'scale': sc, 'rot': rot, 'dy': dy}, ring=1, fire=fire, t=1.7+k*0.07, embers=fire,
                    glow=0.25+0.45*fire, wave=w if 0 < w < 1 else 0, sparks=(k-1)/7 if k >= 2 else 0,
                    flash=0.35 if k == 2 else 0), 40))
F.append((final, 60))

def shrink(f):  # premultiplied resize so edges don't pick up dark fringes
    return f.convert('RGBa').resize((int(W*0.66), int(H*0.66)), Image.LANCZOS).convert('RGBA')
imgs = [shrink(f) for f, _ in F]; durs = [d for _, d in F]; w, h = imgs[0].size
CUT = 110   # alpha below this = transparent
strip = Image.new('RGB', (w*6, h))
for k, i in enumerate([0, 23, 29, 45, 50, len(imgs)-6]): strip.paste(imgs[i].convert('RGB'), (k*w, 0))
gp = strip.quantize(colors=127, method=Image.Quantize.MEDIANCUT)
pal = (gp.getpalette()[:381] + [0]*768)[:765] + [255, 0, 255]   # index 255 = transparent
gp.putpalette(pal)
full = []
for im in imgs:
    p = im.convert('RGB').quantize(palette=gp, dither=Image.Dither.NONE)
    hole = im.split()[3].point(lambda v: 255 if v < CUT else 0)
    p.paste(255, mask=hole); full.append(p)
# delta encoding: a frame keeps the previous one on screen (disposal 1) and stores only changed
# pixels, unless some pixel has to turn transparent; then the previous frame clears (disposal 2)
disp, q = [], [full[0].copy()]
for i in range(1, len(full)):
    a, b = full[i-1], full[i]
    ta = a.point(lambda v: 255 if v == 255 else 0, 'L'); tb = b.point(lambda v: 255 if v == 255 else 0, 'L')
    becomes_clear = ImageChops.subtract(tb, ta).getbbox() is not None
    disp.append(2 if becomes_clear else 1)
    if becomes_clear: q.append(b.copy()); continue
    same = ImageChops.difference(a.convert('L'), b.convert('L'))
    eq = Image.eval(ImageChops.difference(a, b).convert('L'), lambda v: 255 if v == 0 else 0)
    d = b.copy(); d.paste(255, mask=eq); q.append(d)
disp.append(2)
for p in q: p.info['transparency'] = 255
q[0].save(OUT, save_all=True, append_images=q[1:], duration=durs, loop=0, optimize=False, disposal=disp, transparency=255)
# check sheet: top row on white, bottom row on near-black, as each mail client would show it
idx = [0, 13, 25, 45, 52]
sheet = Image.new('RGB', (w*5, h*2), (255, 255, 255)); sheet.paste((24, 24, 24), (0, h, w*5, h*2))
g = Image.open(OUT); frames = []
starts = []; tt = 0
for i in range(g.n_frames): g.seek(i); frames.append(g.convert('RGBA')); starts.append(tt); tt += g.info.get('duration', 0)
want = [sum(durs[:j]) for j in idx]          # pick the shown frame at each source frame's start time
idx = [max(k for k, st in enumerate(starts) if st <= t0) for t0 in want]
for k, i in enumerate(idx):
    for row in range(2): sheet.paste(frames[i], (k*w, row*h), frames[i])
sheet.save('frames-sheet.png')
print(len(imgs), 'frames', sum(durs), 'ms', os.path.getsize(OUT)//1024, 'KB', imgs[0].size)
