import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, matplotlib

W, H = 1280, 720
FPS = 10
FONT_DIR = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
_fcache = {}

def font(sz, bold=True):
    key = (sz, bold)
    if key not in _fcache:
        f = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        _fcache[key] = ImageFont.truetype(os.path.join(FONT_DIR, f), sz)
    return _fcache[key]

INK = (26, 28, 38)
PAPER = (255, 251, 240)

def lerp(a, b, t): return a + (b - a) * t
def clamp(v, lo=0.0, hi=1.0): return max(lo, min(hi, v))
def ease_out(t): t = clamp(t); return 1 - (1 - t) ** 3
def ease_in(t): t = clamp(t); return t ** 3
def ease_io(t): t = clamp(t); return t * t * (3 - 2 * t)
def pop(t):  # overshoot scale 0..1
    t = clamp(t)
    if t >= 1: return 1.0
    return 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2 if t > 0.6 else (t / 0.6) ** 2 * 0.55

def mixc(c1, c2, t):
    return tuple(int(lerp(a, b, clamp(t))) for a, b in zip(c1, c2))

# ---------------------------------------------------------------- poses
def P(lean=0.0, alu=-20, alo=15, aru=20, aro=-15, llu=8, llo=5, lru=-8, lro=-5,
      bounce=0.0, tilt=0.0, mouth="smile", eyes="open", brow=0, extra=None):
    """angles in degrees relative: arm upper from straight-down, lower bend; leg similar"""
    d = dict(lean=lean, alu=alu, alo=alo, aru=aru, aro=aro, llu=llu, llo=llo,
             lru=lru, lro=lro, bounce=bounce, tilt=tilt, mouth=mouth, eyes=eyes,
             brow=brow, extra=extra or {})
    return d

def lerp_pose(a, b, t):
    d = {}
    for k in a:
        if k == "extra":
            d[k] = b.get(k, a[k])
        elif isinstance(a[k], (int, float)):
            d[k] = lerp(a[k], b[k], t)
        else:
            d[k] = a[k] if t < 0.5 else b[k]
    return d

# ---------------------------------------------------------------- stickman
def _rot(x, y, deg):
    r = math.radians(deg)
    return x * math.cos(r) - y * math.sin(r), x * math.cos(r) * 0 + (x * math.sin(r) + y * math.cos(r))

def _seg(d, pts, w, col, outline=True, ow=None):
    pts = [(x, y) for x, y in pts]
    if outline:
        d.line(pts, fill=INK, width=int(w + ow if ow else w + 7), joint="curve")
        for p in (pts[0], pts[-1]):
            d.ellipse([p[0]-w/2-3.5, p[1]-w/2-3.5, p[0]+w/2+3.5, p[1]+w/2+3.5], fill=INK)
    d.line(pts, fill=col, width=int(w), joint="curve")
    for p in (pts[0], pts[-1]):
        d.ellipse([p[0]-w/2, p[1]-w/2, p[0]+w/2, p[1]+w/2], fill=col)

def draw_person(d, x, y, s, pose, hoodie=(58, 63, 80), skin=(255, 214, 170),
                hair="messy", haircol=(40, 36, 34), skirt=None, glasses=False,
                apron=None, bun=None, mustache=False, flip=False, shirt=None,
                pants=(44, 48, 62), shoes=(240, 240, 245), outline_w=6):
    """x,y = ground point between feet. s = scale (head radius ~ 26*s)."""
    fx = -1 if flip else 1
    hr = 26 * s            # head radius
    neck_len = 6 * s
    torso = 62 * s         # neck->hip
    uarm, larm = 30 * s, 28 * s
    uleg, lleg = 34 * s, 32 * s
    bob = pose["bounce"] * s
    hipx, hipy = x, y - (torso + uleg + lleg * 0.55) - bob
    lean = pose["lean"] * fx
    neckx = hipx + math.sin(math.radians(lean)) * torso
    necky = hipy - math.cos(math.radians(lean)) * torso
    hdx = neckx + math.sin(math.radians(lean + pose["tilt"] * fx)) * (neck_len + hr * 0.8)
    hdy = necky - math.cos(math.radians(lean + pose["tilt"] * fx)) * (neck_len + hr * 0.8)

    def limb(bx, by, a_up, a_lo, l1, l2, w, col, endcol):
        a1 = math.radians(180 + a_up * fx - lean)  # 180 = pointing down
        mx = bx + math.sin(a1) * l1 * -1
        # angle measured: 0 = straight down
        r1 = math.radians(a_up * fx)
        mxx = bx + math.sin(r1) * l1
        myy = by + math.cos(r1) * l1
        r2 = math.radians((a_up + a_lo) * fx)
        exx = mxx + math.sin(r2) * l2
        eyy = myy + math.cos(r2) * l2
        _seg(d, [(bx, by), (mxx, myy), (exx, eyy)], w, col)
        if endcol is not None:
            er = 7 * s
            d.ellipse([exx - er, eyy - er, exx + er, eyy + er], fill=endcol, outline=INK, width=max(2, int(outline_w * s)))
        return exx, eyy

    shx, shy = (hipx + neckx) / 2, (hipy + necky) / 2 - 4 * s
    skin_h = skin
    # far arm (behind)
    acol = hoodie if shirt is None else mixc(shirt, INK, 0.12)
    limb(shx, shy, pose["aru"], pose["aro"], uarm, larm, 11 * s, acol, None)
    # far leg
    limb(hipx, hipy, pose["lru"], pose["lro"], uleg, lleg, 12 * s, mixc(pants, INK, 0.18), None)
    # torso
    if skirt:
        d.polygon([(hipx - 20 * s, hipy - 8 * s), (hipx + 20 * s, hipy - 8 * s),
                   (hipx + 30 * s, y - bob - 2 * s), (hipx - 30 * s, y - bob - 2 * s)],
                  fill=skirt, outline=INK, width=max(2, int(outline_w * s)))
    tw = 26 * s
    _seg(d, [(hipx, hipy), (neckx, necky)], tw, hoodie)
    if apron:
        d.polygon([(hipx - 14 * s, hipy + 2 * s), (hipx + 14 * s, hipy + 2 * s),
                   (neckx + 10 * s, necky + 8 * s), (neckx - 10 * s, necky + 8 * s)],
                  fill=apron, outline=INK, width=max(2, int(outline_w * s)))
    # near leg
    ex, ey = limb(hipx, hipy, pose["llu"], pose["llo"], uleg, lleg, 12 * s, pants, None)
    er = 9 * s
    d.ellipse([ex - er, ey - er * 0.7, ex + er + 6 * s * fx, ey + er * 0.9], fill=shoes, outline=INK, width=max(2, int(outline_w * s)))
    ex, ey = limb(hipx, hipy, pose["lru"], pose["lro"], uleg, lleg, 12 * s, mixc(pants, INK, 0.18), None)
    d.ellipse([ex - er - (0 if flip else 0), ey - er * 0.7, ex + er + 6 * s * fx, ey + er * 0.9], fill=mixc(shoes, INK, 0.1), outline=INK, width=max(2, int(outline_w * s)))
    # near arm
    hx, hy = limb(shx, shy, pose["alu"], pose["alo"], uarm, larm, 11 * s, hoodie, skin_h)
    # head
    d.ellipse([hdx - hr, hdy - hr, hdx + hr, hdy + hr], fill=skin, outline=INK, width=max(3, int(outline_w * s * 1.15)))
    _face(d, hdx, hdy, hr, s, pose, flip, glasses, mustache)
    _hair(d, hdx, hdy, hr, s, hair, haircol, bun, flip, hood=(shirt is None and apron is None and skirt is None))
    # hood behind neck for hoodie chars
    if hair == "hooded":
        d.arc([hdx - hr * 1.35, hdy - hr * 0.95, hdx + hr * 1.35, hdy + hr * 1.15], 200, 340, fill=INK, width=int(5 * s))
    return hx, hy

def _face(d, cx, cy, hr, s, pose, flip, glasses, mustache):
    ey = cy - hr * 0.12
    edx = hr * 0.42
    e = pose["eyes"]
    if e == "open":
        for sx in (-1, 1):
            d.ellipse([cx + sx * edx - 4.2 * s, ey - 5 * s, cx + sx * edx + 4.2 * s, ey + 5 * s], fill=INK)
    elif e == "wide":
        for sx in (-1, 1):
            d.ellipse([cx + sx * edx - 6.5 * s, ey - 7.5 * s, cx + sx * edx + 6.5 * s, ey + 7.5 * s], fill=PAPER, outline=INK, width=max(2, int(2.5 * s)))
            d.ellipse([cx + sx * edx - 3 * s, ey - 3.5 * s, cx + sx * edx + 3 * s, ey + 3.5 * s], fill=INK)
    elif e == "happy":
        for sx in (-1, 1):
            d.arc([cx + sx * edx - 6 * s, ey - 6 * s, cx + sx * edx + 6 * s, ey + 6 * s], 190, 350, fill=INK, width=max(2, int(3.4 * s)))
    elif e == "closed":
        for sx in (-1, 1):
            d.line([cx + sx * edx - 5 * s, ey, cx + sx * edx + 5 * s, ey], fill=INK, width=max(2, int(3 * s)))
    elif e == "x":
        for sx in (-1, 1):
            ex0 = cx + sx * edx
            r = 5 * s
            d.line([ex0 - r, ey - r, ex0 + r, ey + r], fill=INK, width=max(2, int(3 * s)))
            d.line([ex0 - r, ey + r, ex0 + r, ey - r], fill=INK, width=max(2, int(3 * s)))
    m = pose["mouth"]
    my = cy + hr * 0.42
    if m == "smile":
        d.arc([cx - 10 * s, my - 8 * s, cx + 10 * s, my + 6 * s], 20, 160, fill=INK, width=max(2, int(3.2 * s)))
    elif m == "grin":
        d.pieslice([cx - 12 * s, my - 10 * s, cx + 12 * s, my + 8 * s], 15, 165, fill=INK)
        d.pieslice([cx - 9 * s, my - 3 * s, cx + 9 * s, my + 9 * s], 0, 180, fill=(255, 255, 255))
    elif m == "o":
        d.ellipse([cx - 5 * s, my - 6 * s, cx + 5 * s, my + 6 * s], fill=INK)
    elif m == "frown":
        d.arc([cx - 9 * s, my - 2 * s, cx + 9 * s, my + 12 * s], 195, 345, fill=INK, width=max(2, int(3.2 * s)))
    elif m == "flat":
        d.line([cx - 7 * s, my + 2 * s, cx + 7 * s, my + 2 * s], fill=INK, width=max(2, int(3 * s)))
    elif m == "open":
        d.ellipse([cx - 6.5 * s, my - 7 * s, cx + 6.5 * s, my + 7 * s], fill=INK)
    # brows
    b = pose["brow"]
    if b:
        for sx in (-1, 1):
            yy = ey - 11 * s
            d.line([cx + sx * edx - 6 * s, yy + b * 2.2 * s * (1 if sx == flip else 1), cx + sx * edx + 6 * s, yy - b * 2.2 * s], fill=INK, width=max(2, int(3 * s)))
    if glasses:
        for sx in (-1, 1):
            d.ellipse([cx + sx * edx - 9 * s, ey - 9 * s, cx + sx * edx + 9 * s, ey + 9 * s], outline=INK, width=max(2, int(3 * s)))
        d.line([cx - edx + 9 * s, ey, cx + edx - 9 * s, ey], fill=INK, width=max(2, int(3 * s)))
    if mustache:
        d.arc([cx - 12 * s, my - 16 * s, cx + 12 * s, my - 2 * s], 25, 155, fill=INK, width=max(2, int(4 * s)))

def _hair(d, cx, cy, hr, s, style, col, bun, flip, hood=False):
    if style == "messy":
        pts = []
        for i in range(7):
            a = math.radians(200 + i * 23)
            r = hr * (1.02 if i % 2 else 1.1)
            pts.append((cx + math.cos(a) * r, cy - hr * 0.15 + math.sin(a) * r))
        d.polygon([(cx - hr * 1.02, cy - hr * 0.1)] + pts + [(cx + hr * 1.02, cy - hr * 0.1)], fill=col)
        d.arc([cx - hr, cy - hr, cx + hr, cy + hr], 180, 360, fill=col, width=int(7 * s))
    elif style == "bun":
        d.arc([cx - hr, cy - hr, cx + hr, cy + hr], 175, 365, fill=col, width=int(9 * s))
        br = hr * 0.34
        d.ellipse([cx - hr * 0.1 - br, cy - hr - br * 1.4, cx - hr * 0.1 + br, cy - hr + br * 0.6], fill=col, outline=INK, width=max(2, int(3 * s)))
    elif style == "cap":
        d.arc([cx - hr, cy - hr, cx + hr, cy + hr], 180, 360, fill=col, width=int(9 * s))
        d.pieslice([cx - hr, cy - hr, cx + hr, cy + hr], 180, 360, fill=col)
        d.ellipse([cx + (hr * 0.2 if not flip else -hr * 1.5), cy - hr * 0.25, cx + (hr * 1.5 if not flip else hr * 0.8), cy + hr * 0.05], fill=col, outline=INK, width=max(2, int(3 * s)))
    elif style == "hooded":
        d.arc([cx - hr * 1.18, cy - hr * 1.15, cx + hr * 1.18, cy + hr * 1.25], 150, 390, fill=col, width=int(10 * s))

# ---------------------------------------------------------------- props & fx
def phone(d, x, y, s, w=34, h=62, ang=0, screen=(210, 235, 255), bat=None, buzz=0):
    img = Image.new("RGBA", (int(w * s * 2), int(h * s * 2)), (0, 0, 0, 0))
    dd = ImageDraw.Draw(img)
    cx, cy = w * s, h * s
    r = 7 * s
    dd.rounded_rectangle([cx - w * s / 2, cy - h * s / 2, cx + w * s / 2, cy + h * s / 2], radius=r, fill=(40, 44, 56), outline=INK, width=max(2, int(3 * s)))
    dd.rounded_rectangle([cx - w * s / 2 + 3.4 * s, cy - h * s / 2 + 3.4 * s, cx + w * s / 2 - 3.4 * s, cy + h * s / 2 - 3.4 * s], radius=r * 0.7, fill=screen)
    if bat is not None:
        bh = (h * s - 12 * s) * bat
        dd.rectangle([cx - 9 * s, cy + h * s / 2 - 6 * s - bh, cx + 9 * s, cy + h * s / 2 - 6 * s], fill=(90, 200, 90) if bat > 0.25 else (230, 90, 70))
    img = img.rotate(ang, expand=True, resample=Image.BICUBIC)
    base = img if buzz == 0 else img.rotate(3 * math.sin(buzz), resample=Image.BICUBIC)
    d._image.paste(base, (int(x - base.width / 2), int(y - base.height / 2)), base)

class Draw(ImageDraw.ImageDraw):
    def __init__(self, im):
        super().__init__(im)
        self._image = im

def impact_lines(d, cx, cy, t, n=14, r0=70, r1=150, col=INK):
    if t <= 0: return
    rr1 = r0 + (r1 - r0) * ease_out(t)
    for i in range(n):
        a = math.radians(i * 360 / n + (i % 3) * 7)
        d.line([cx + math.cos(a) * r0, cy + math.sin(a) * r0, cx + math.cos(a) * rr1, cy + math.sin(a) * rr1], fill=col, width=5)

def burst(d, cx, cy, r, col=(255, 210, 60), rot=0):
    pts = []
    for i in range(16):
        a = math.radians(i * 22.5 + rot)
        rr = r if i % 2 == 0 else r * 0.55
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    d.polygon(pts, fill=col, outline=INK, width=4)

def text_with_outline(d, xy, txt, f, fill=(255, 255, 255), ocol=INK, ow=4, anchor="mm"):
    x, y = xy
    for dx in (-ow, 0, ow):
        for dy in (-ow, 0, ow):
            if dx or dy:
                d.text((x + dx, y + dy), txt, font=f, fill=ocol, anchor=anchor)
    d.text(xy, txt, font=f, fill=fill, anchor=anchor)

def wrap(txt, f, maxw):
    words, lines, cur = txt.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if dtt(t, f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def dtt(txt, f):
    b = f.getbbox(txt)
    return b[2] - b[0]

def subtitle(d, txt, t_in, t, alpha=1.0):
    if t < t_in: return
    f = font(30)
    lines = wrap(txt, f, W - 320)
    boxh = len(lines) * 40 + 26
    y = H - 84
    box = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(box)
    bw = max(dtt(l, f) for l in lines) + 60
    bd.rounded_rectangle([W / 2 - bw / 2, y - boxh / 2, W / 2 + bw / 2, y + boxh / 2], radius=16, fill=(18, 20, 28, int(190 * alpha)))
    for i, l in enumerate(lines):
        text_with_outline(bd, (W / 2, y - boxh / 2 + 20 + i * 40 + 14), l, f, (255, 255, 255), (10, 10, 16), 3)
    d._image.alpha_composite(box)

def chapter_card(img, big, sub, t, dur, bg=(255, 90, 70), accent=(255, 210, 60)):
    d = Draw(img)
    tin = 0.28
    stripe_col = mixc(bg, (255, 255, 255), 0.12)
    if t < tin:
        e = ease_in(t / tin)
        slide = (1 - e) ** 2 * W
        d.rectangle([-W + slide, 0, slide, H], fill=bg)
        for i in range(-2, 10):
            d.polygon([(slide + i * 160, H), (slide + i * 160 + 60, H), (slide + i * 160 + 200, 0), (slide + i * 160 + 140, 0)], fill=stripe_col)
        if t < tin * 0.8:
            return img
    else:
        d.rectangle([0, 0, W, H], fill=bg)
        for i in range(-2, 10):
            d.polygon([(i * 160, H), (i * 160 + 60, H), (i * 160 + 200, 0), (i * 160 + 140, 0)], fill=stripe_col)
    sc = 0.5 + 0.5 * pop((t - tin) / 0.32) if t >= tin else 0
    f = font(130)
    tw = dtt(big, f) * sc
    cx, cy = W / 2, H / 2 - 20
    shake = math.sin(t * 60) * 3 * max(0, 1 - (t - tin)) if t >= tin else 0
    impact_lines(d, cx, cy, (t - tin) / 0.5 if t >= tin else 0, r0=180, r1=300, col=mixc(accent, INK, 0.2))
    text_with_outline(d, (cx + shake, cy), big, f, (255, 255, 255), INK, 6)
    if sc > 0.01:
        text_with_outline(d, (cx, cy + 110), sub, font(40), accent, INK, 5)
    return img

def big_word(d, x, y, txt, t, size=90, col=(255, 210, 60), ocol=INK):
    sc = pop(t / 0.3) if t > 0 else 0
    if sc <= 0.01: return
    f = font(int(size * clamp(sc, 0.05, 1.2)))
    text_with_outline(d, (x, y), txt, f, col, ocol, 6)

def cam(img, zoom=1.0, dx=0, dy=0):
    if zoom == 1.0 and dx == 0 and dy == 0: return img
    w, h = int(W / zoom), int(H / zoom)
    cx, cy = W / 2 + dx, H / 2 + dy
    x0 = clamp(cx - w / 2, 0, W - w); y0 = clamp(cy - h / 2, 0, H - h)
    return img.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W, H), Image.BILINEAR)

def sweat(d, x, y, t):
    if t <= 0: return
    p = (t % 1.0)
    yy = y + p * 40
    d.ellipse([x - 6, yy - 9, x + 6, yy + 9], fill=(120, 200, 255), outline=INK, width=3)

def zzz(d, x, y, t):
    for i in range(3):
        p = ((t * 0.7 + i * 0.33) % 1.0)
        f = font(int(18 + p * 22))
        text_with_outline(d, (x + p * 46, y - p * 60), "Z", f, (150, 190, 255), INK, 2)

def dust(d, x, y, t, n=5):
    for i in range(n):
        p = ((t * 1.2 + i * 0.2) % 1.0)
        r = 6 + p * 14
        a = int(200 * (1 - p))
        d.ellipse([x + i * 14 - r, y - p * 30 - r, x + i * 14 + r, y - p * 30 + r], outline=(180, 180, 190), width=3)

def coin(d, x, y, r, col=(255, 205, 60)):
    d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=INK, width=4)
    text_with_outline(d, (x, y), "$", font(int(r * 1.3)), INK, col, 1)

def dog(d, x, y, s, col=(200, 140, 80), run=0.0, flip=False, ear="floppy"):
    fx = -1 if flip else 1
    ly = math.sin(run * 12) * 6 * s
    d.ellipse([x - 30 * s, y - 34 * s - ly, x + 30 * s, y + 4 * s - ly], fill=col, outline=INK, width=max(2, int(4 * s)))
    hx = x + 34 * s * fx
    d.ellipse([hx - 16 * s, y - 52 * s - ly, hx + 16 * s, y - 20 * s - ly], fill=col, outline=INK, width=max(2, int(4 * s)))
    d.ellipse([hx + 8 * s * fx - 6 * s, y - 44 * s - ly, hx + 8 * s * fx + 6 * s, y - 32 * s - ly], fill=(255, 255, 255), outline=INK, width=2)
    d.ellipse([hx + 10 * s * fx - 4 * s, y - 42 * s - ly, hx + 10 * s * fx + 4 * s, y - 34 * s - ly], fill=INK)
    if ear == "floppy":
        d.ellipse([hx - 14 * s * fx - 8 * s, y - 52 * s - ly, hx - 14 * s * fx + 6 * s, y - 30 * s - ly], fill=mixc(col, INK, 0.25), outline=INK, width=3)
    else:
        d.polygon([(hx - 4 * s * fx, y - 52 * s - ly), (hx + 4 * s * fx, y - 52 * s - ly), (hx, y - 64 * s - ly)], fill=col, outline=INK, width=3)
    for i in range(4):
        px = x - 18 * s + i * 12 * s
        swing = math.sin(run * 12 + i * 1.6) * 8 * s
        d.line([px, y - 4 * s - ly, px + swing, y + 10 * s], fill=col, width=max(2, int(5 * s)))
    tw = math.sin(run * 14) * 14 * s
    d.line([x - 30 * s * fx, y - 26 * s - ly, x - 44 * s * fx, y - 38 * s - ly + tw], fill=col, width=max(2, int(6 * s)))

def tomato(d, x, y, r):
    d.ellipse([x - r, y - r * 0.9, x + r, y + r * 0.9], fill=(235, 70, 60), outline=INK, width=4)
    for i in range(5):
        a = math.radians(90 + i * 72)
        d.line([x, y - r * 0.85, x + math.cos(a) * r * 0.4, y - r * 0.85 - abs(math.sin(a)) * r * 0.3], fill=(70, 160, 70), width=5)
    d.ellipse([x - r * 0.15, y - r * 1.05, x + r * 0.15, y - r * 0.75], fill=(70, 160, 70), outline=INK, width=2)

def pea_bag(d, x, y, s, ang=0):
    img = Image.new("RGBA", (int(120 * s), int(160 * s)), (0, 0, 0, 0))
    dd = ImageDraw.Draw(img)
    dd.rounded_rectangle([30 * s, 20 * s, 90 * s, 140 * s], radius=12 * s, fill=(120, 200, 110), outline=INK, width=4)
    dd.rectangle([30 * s, 20 * s, 90 * s, 44 * s], fill=(90, 160, 85))
    for i in range(6):
        px = 48 * s + (i % 3) * 20 * s
        py = 66 * s + (i // 3) * 26 * s
        dd.ellipse([px - 8 * s, py - 8 * s, px + 8 * s, py + 8 * s], fill=(150, 220, 130), outline=INK, width=2)
    img = img.rotate(ang, expand=True, resample=Image.BICUBIC)
    d._image.paste(img, (int(x - img.width / 2), int(y - img.height / 2)), img)

def mug(d, x, y, s, steam=0.0):
    d.rounded_rectangle([x - 22 * s, y - 26 * s, x + 22 * s, y + 26 * s], radius=8 * s, fill=(230, 90, 90), outline=INK, width=4)
    d.arc([x + 22 * s, y - 12 * s, x + 42 * s, y + 12 * s], 270, 90, fill=INK, width=5)
    for i in range(2):
        p = ((steam + i * 0.5) % 1.0)
        if p < 0.9:
            d.arc([x - 8 * s + i * 12 * s, y - 40 * s - p * 26 * s, x + 8 * s + i * 12 * s, y - 24 * s - p * 26 * s], 90, 270, fill=(210, 210, 220), width=3)

def notebook(d, x, y, s):
    d.rounded_rectangle([x - 30 * s, y - 40 * s, x + 30 * s, y + 40 * s], radius=6 * s, fill=(255, 245, 210), outline=INK, width=4)
    d.line([x - 14 * s, y - 26 * s, x + 16 * s, y - 26 * s], fill=INK, width=3)
    d.line([x - 14 * s, y - 10 * s, x + 16 * s, y - 10 * s], fill=INK, width=3)
    d.line([x - 14 * s, y + 6 * s, x + 16 * s, y + 6 * s], fill=INK, width=3)

def whiteboard(d, x, y, w, h, lines, fs=26):
    d.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=(255, 255, 255), outline=INK, width=6)
    d.rectangle([x - 30, y + h / 2 - 6, x, y + h / 2 + 6], fill=(120, 120, 130), outline=INK, width=3)
    f = font(fs)
    for i, l in enumerate(lines):
        d.text((x + 24, y + 22 + i * (fs + 12)), l, font=f, fill=(60, 60, 140 if i == 0 else 50))

def sky_bg(img, top, bottom, ground=None, ground_h=150):
    d = Draw(img)
    for i in range(H):
        c = mixc(top, bottom, i / H)
        d.line([0, i, W, i], fill=c)
    if ground:
        d.rectangle([0, H - ground_h, W, H], fill=ground)
        d.line([0, H - ground_h, W, H - ground_h], fill=INK, width=5)
    return d

def room_bg(img, wall=(255, 224, 178), floor=(150, 110, 80)):
    d = Draw(img)
    d.rectangle([0, 0, W, H], fill=wall)
    d.rectangle([0, H - 150, W, H], fill=floor)
    d.line([0, H - 150, W, H - 150], fill=INK, width=5)
    d.rectangle([80, 70, 320, 300], fill=(190, 230, 255), outline=INK, width=6)
    d.line([200, 70, 200, 300], fill=INK, width=4)
    d.line([80, 185, 320, 185], fill=INK, width=4)
    return d

def city_skyline(d, ybase, col, seed=3, hmin=60, hmax=190):
    x = -20
    i = 0
    while x < W + 40:
        w = 60 + ((i * 37 + seed * 13) % 60)
        h = hmin + ((i * 53 + seed * 29) % (hmax - hmin))
        d.rectangle([x, ybase - h, x + w, ybase], fill=col, outline=INK, width=3)
        for r in range(int(h / 46)):
            for c in range(int(w / 40)):
                if (i + r + c) % 3:
                    d.rectangle([x + 10 + c * 38, ybase - h + 12 + r * 44, x + 30 + c * 38, ybase - h + 32 + r * 44], fill=(255, 220, 120))
        x += w + 12
        i += 1

def arrow(d, x, y, ang, ln, col=INK, wdt=8):
    ex, ey = x + math.cos(ang) * ln, y + math.sin(ang) * ln
    d.line([x, y, ex, ey], fill=col, width=wdt)
    for da in (2.6, -2.6):
        d.line([ex, ey, ex - math.cos(ang + da) * 22, ey - math.sin(ang + da) * 22], fill=col, width=wdt)

def bg(img, col):
    d = Draw(img)
    d.rectangle([0, 0, W, H], fill=col)
    return d
