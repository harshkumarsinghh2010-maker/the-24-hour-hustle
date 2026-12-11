from PIL import Image, ImageDraw
import math
import lib as L
from lib import (W, H, INK, PAPER, lerp, clamp, ease_out, ease_io, pop, mixc,
                 P, lerp_pose, Draw, font, dtt, text_with_outline, wrap)

ARLO = dict(hoodie=(58, 63, 80), hair="messy", haircol=(42, 38, 36), skin=(255, 214, 170))
GRAN = dict(hoodie=(96, 176, 165), hair="bun", haircol=(205, 205, 210), skin=(255, 222, 195),
            skirt=(186, 122, 146), glasses=True)
RUIZ = dict(hoodie=(126, 108, 200), hair="bun", haircol=(60, 45, 40), skin=(240, 190, 150),
            skirt=(70, 80, 110), glasses=True, apron=(240, 130, 90))
WALK = dict(alu=30, alo=-40, aru=-30, aro=40, llu=-25, llo=30, lru=25, lro=-30)

def wpose(t, sp=1.0):
    p = dict(WALK)
    p["bounce"] = abs(math.sin(t * 7 * sp)) * 3
    p["alu"] = 30 + math.sin(t * 7 * sp) * 22
    p["aru"] = -30 + math.sin(t * 7 * sp) * 22
    p["llu"] = -25 + math.sin(t * 7 * sp) * 24
    p["lru"] = 25 + math.sin(t * 7 * sp) * 24
    return L.P(**p)

def bubble(d, x, y, txt, fs=26, col=(255, 255, 255), tail="down", w_pad=26):
    f = font(fs)
    lines = wrap(txt, f, 340)
    bw = max(dtt(l, f) for l in lines) + w_pad * 2
    bh = len(lines) * (fs + 8) + 24
    bx, by = x - bw / 2, y - bh
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=18, fill=col, outline=INK, width=4)
    if tail == "down":
        d.polygon([(x - 14, by + bh - 2), (x + 14, by + bh - 2), (x + 4, by + bh + 26)], fill=col, outline=INK)
        d.polygon([(x - 12, by + bh - 3), (x + 12, by + bh - 3), (x + 3, by + bh + 22)], fill=col)
    for i, l in enumerate(lines):
        d.text((x, by + 16 + i * (fs + 8)), l, font=f, fill=INK, anchor="ma")

def confetti(d, t, n=26, ox=W / 2, oy=H / 2):
    cols = [(255, 90, 90), (90, 200, 120), (255, 210, 60), (100, 160, 255), (220, 120, 230)]
    for i in range(n):
        a = i * 2.399
        r = ease_out((t * 0.9 + (i % 5) * 0.13) % 1.0) * 420
        x, y = ox + math.cos(a) * r, oy + math.sin(a) * r * 0.7 - 40
        sz = 8 + (i % 3) * 4
        d.rectangle([x, y, x + sz, y + sz * 0.6], fill=cols[i % 5], outline=INK, width=2)

# ================================================================ scenes
def s01(t, dur):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = L.room_bg(img, wall=(255, 226, 186), floor=(160, 118, 84))
    if t < 6:                                  # beat 1: empty wallet + $0
        sc = pop(t / 0.4)
        L.draw_person(d, 480, 640, 1.7, P(aru=95, aro=70, alu=95, alo=70, mouth="flat", eyes="wide", brow=1), **ARLO)
        wx, wy = 620, 470
        d.rounded_rectangle([wx - 40, wy - 28, wx + 40, wy + 28], radius=10, fill=(150, 100, 60), outline=INK, width=5)
        d.ellipse([wx - 18, wy - 8, wx + 18, wy + 8], fill=(120, 80, 50), outline=INK, width=3)
        if t > 2.5:
            L.big_word(d, 880, 420, "$0", t - 2.5, 150, (255, 90, 90))
            L.impact_lines(d, 880, 420, (t - 2.5) / 0.6, r0=70, r1=130)
    elif t < 12:                               # beat 2: dead phones + bills
        L.draw_person(d, 440, 640, 1.7, P(mouth="frown", eyes="wide", alu=70, alo=30, aru=70, aro=30), **ARLO)
        for i in range(3):
            p = ((t * 0.6 + i * 0.37) % 1.0)
            bx = 760 + i * 130 + math.sin(p * 6 + i) * 24
            by = 200 + p * 260
            d.save = None
            d.rectangle([bx - 60, by - 40, bx + 60, by + 40], fill=(255, 255, 255), outline=INK, width=4)
            d.line([bx - 40, by - 18, bx + 40, by - 18], fill=(230, 90, 80), width=6)
            d.line([bx - 40, by + 4, bx + 40, by + 4], fill=INK, width=3)
            d.line([bx - 40, by + 22, bx + 20, by + 22], fill=INK, width=3)
        L.phone(d, 700, 600, 1.0, screen=(60, 64, 80), bat=0.0)
        if t > 8: L.big_word(d, 960, 380, "BILLS!", t - 8, 90, (255, 90, 90))
    elif t < 18:                               # beat 3: rent due calendar
        cx, cy = W / 2, 300
        sc = pop((t - 12) / 0.4)
        cw, ch = 300 * clamp(sc, 0.05, 1.1), 260 * clamp(sc, 0.05, 1.1)
        d.rounded_rectangle([cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2], radius=16, fill=PAPER, outline=INK, width=6)
        d.rectangle([cx - cw / 2, cy - ch / 2, cx + cw / 2, cy - ch / 2 + 60], fill=(230, 90, 80))
        text_with_outline(d, (cx, cy - ch / 2 + 32), "RENT DUE", font(38), (255, 255, 255), INK, 3)
        text_with_outline(d, (cx, cy + 40), "24 HRS", font(66), INK, PAPER, 2)
        L.draw_person(d, 950, 640, 1.55, P(mouth="o", eyes="wide", lean=8, alu=120, alo=10), flip=True, **ARLO)
        L.sweat(d, 1000, 430, t)
    else:                                      # beat 4: clock ticking, stressed
        for k in range(2):
            if t > 18 + k * 1.6:
                a = math.pi * ((t - 18) * 2)
                d.ellipse([560 - 90, 200 - 90, 560 + 90, 200 + 90], fill=PAPER, outline=INK, width=6)
                d.line([560, 200, 560 + math.cos(a) * 60, 200 + math.sin(a) * 60], fill=INK, width=6)
                d.line([560, 200, 560, 200 - 40], fill=INK, width=5)
        L.draw_person(d, 900, 640, 1.7, P(mouth="flat", eyes="open", alu=-40, alo=10, aru=-40, aro=10,
                                          bounce=math.sin(t * 9) * 1.5, lean=math.sin(t * 2) * 4), **ARLO)
        L.sweat(d, 950, 440, t * 1.5)
    zoom = 1.18 if t > 24.5 else 1.0
    img = L.cam(img, zoom)
    return img

def s02(t, dur):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = L.room_bg(img, wall=(180, 232, 205), floor=(150, 118, 86))
    L.whiteboard(d, 90, 130, 430, 330, ["THE PLAN:", "1 phone", "24 hours", "$100"], 34)
    L.draw_person(d, 760, 640, 1.7, P(alu=60, alo=25, aru=-30, aro=20, mouth="grin", eyes="happy"), **ARLO)
    words = [(1.5, "24 HOURS", 880, 240, (255, 150, 60)), (6.5, "ONE PHONE", 950, 330, (90, 160, 255)),
             (13.0, "$100", 900, 430, (255, 210, 60)), (19.5, "NO EXCUSES", 880, 520, (235, 90, 90))]
    for wt, txt, x, y, col in words:
        if t > wt:
            L.big_word(d, x, y, txt, t - wt, 72, col)
            if t - wt < 0.3: L.impact_lines(d, x, y, (t - wt) / 0.4, r0=60, r1=110)
    if t > 20:
        d = L.bg(img, (255, 213, 79))
        for i in range(-2, 12):
            d.polygon([(i * 180, H), (i * 180 + 70, H), (i * 180 + 210, 0), (i * 180 + 140, 0)], fill=(255, 170, 60))
        L.burst(d, W / 2, 280, 190, rot=t * 1.2)
        text_with_outline(d, (W / 2, 280), "HOUR ONE", font(96), (255, 255, 255), INK, 6)
        text_with_outline(d, (W / 2, 420), "STARTS NOW", font(72), INK, PAPER, 5)
        L.draw_person(d, W / 2, 640, 1.7, P(mouth="grin", eyes="happy", alu=150, alo=20, aru=150, aro=20,
                                            bounce=abs(math.sin(t * 8)) * 5), **ARLO)
    return img

def s03(t, dur):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = L.room_bg(img, wall=(197, 226, 255), floor=(158, 122, 90))
    d.rounded_rectangle([880, 430, 1130, 640], radius=14, fill=(196, 140, 90), outline=INK, width=6)
    d.rectangle([880, 430, 1130, 470], fill=(160, 108, 66), outline=INK, width=4)
    items = [("OLD PHONE", (140, 250), (255, 120, 90)), ("COMICS", (330, 220), (120, 170, 255)),
             ("LAMP", (540, 240), (255, 210, 60))]
    if t < 13:
        for i, (txt, (x, y), col) in enumerate(items):
            if t > 1.5 + i * 1.6:
                p = ease_out((t - 1.5 - i * 1.6) / 1.1)
                ix, iy = x, y
                fx, fy = lerp(ix, 1000, p), lerp(iy, 500, p * p)
                d.ellipse([fx - 34, fy - 34, fx + 34, fy + 34], fill=col, outline=INK, width=5)
                text_with_outline(d, (fx, fy), ["", "", ""][i], font(20), INK, PAPER, 1)
                text_with_outline(d, (x, y - 60), txt, font(30), col, INK, 4)
        L.draw_person(d, 700, 640, 1.65, P(alu=110, alo=30, aru=100, aro=35, mouth="grin", eyes="happy",
                                           bounce=abs(math.sin(t * 6)) * 3), **ARLO)
    else:
        L.phone(d, 560, 560, 1.5, screen=(200, 240, 255), buzz=t * 6)
        for i in range(3):
            if t > 18.5 + i * 1.7:
                p = ((t - 18.5 - i * 1.7) * 0.9) % 1.0
                text_with_outline(d, (760, 380 - p * 60 - i * 40), "ding!", font(int(26 + (1 - p) * 14)),
                                  (255, 210, 60), INK, 3)
        L.draw_person(d, 880, 640, 1.65, P(mouth="grin", eyes="happy", lean=-5, alu=80, alo=20, aru=-20, aro=10), **ARLO)
    if t > 24.5:
        L.big_word(d, W / 2, 160, "+$9", t - 24.5, 110, (90, 200, 120))
        L.impact_lines(d, W / 2, 160, (t - 24.5) / 0.5, r0=80, r1=140)
    zoom = 1.15 if 12 < t < 14 else 1.0
    return L.cam(img, zoom)

def s04(t, dur):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = L.sky_bg(img, (135, 206, 250), (200, 236, 255), ground=(126, 200, 116), ground_h=200)
    for i, x in enumerate((150, 950, 1150)):
        d.rectangle([x - 12, H - 260, x + 12, H - 180], fill=(140, 100, 70), outline=INK, width=4)
        L.burst(d, x, H - 300, 70, col=(90, 180, 90), rot=i)
    if t < 12.5:
        L.draw_person(d, 500, 600, 1.65, wpose(t), **ARLO)
        for i, x in enumerate((700, 900, 1080)):
            col = [(200, 140, 80), (90, 90, 100), (235, 200, 140)][i]
            L.dog(d, x, 610, 1.2, col=col, run=t + i, flip=(i == 1))
        for i in range(3):
            L.dust(d, 460 + i * 130, 650, t + i * 0.3, n=3)
    elif t < 18.5:
        L.draw_person(d, 430, 610, 1.7, P(lean=35, alu=160, alo=60, aru=140, aro=60, llu=60, llo=40,
                                          lru=-40, lro=20, mouth="o", eyes="wide"), **ARLO)
        L.dog(d, 700, 620, 1.3, col=(200, 140, 80), run=t * 2)
        d.ellipse([880, 330, 940, 380], fill=(150, 150, 160), outline=INK, width=4)
        d.polygon([(900, 340), (930, 340), (915, 300)], fill=(160, 160, 170), outline=INK, width=3)
        d.line([940, 340, 990, 330], fill=(160, 160, 170), width=6)
        L.big_word(d, 560, 240, "SQUIRREL!", t - 12.5, 84, (255, 150, 60))
        L.impact_lines(d, 560, 240, (t - 12.5) / 0.5, r0=90, r1=160)
    else:
        L.draw_person(d, 420, 620, 1.7, P(mouth="flat", eyes="closed", lean=10, alu=40, alo=20, aru=40, aro=20), **ARLO)
        for i, x in enumerate((640, 830, 1010)):
            L.dog(d, x, 630, 1.1, col=[(200, 140, 80), (90, 90, 100), (235, 200, 140)][i], run=t * 0.4 + i)
        if t > 24.5:
            L.big_word(d, W / 2, 170, "+$12", t - 24.5, 110, (90, 200, 120))
            L.impact_lines(d, W / 2, 170, (t - 24.5) / 0.5, r0=80, r1=150)
    return L.cam(img, 1.12 if 12.5 < t < 14 else 1.0)

def s05(t, dur):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if t < 1.7:
        return L.chapter_card(img, "HOUR 6", "the wall has arrived", t, dur, bg=(255, 120, 80), accent=(255, 220, 90))
    d = L.room_bg(img, wall=(255, 214, 170), floor=(150, 112, 82))
    if t < 14:
        wob = math.sin(t * 1.4) * 3
        L.draw_person(d, 380, 660, 1.7, P(lean=14, mouth="flat", eyes="closed", alu=-50, alo=8, aru=-55, aro=8,
                                          bounce=wob * 0.4), **ARLO)
        L.zzz(d, 440, 420, t)
        if t > 8.5: L.big_word(d, 850, 300, "BRAIN: 2%", t - 8.5, 74, (150, 150, 170))
        if t > 11: text_with_outline(d, (850, 390), "MOTIVATION: BUFFERING", font(34), (150, 150, 170), INK, 3)
    elif t < 20.5:
        n = int((t - 14) / 1.1) + 1
        L.draw_person(d, 640, 665, 1.75, P(alu=150, alo=-10, aru=150, aro=-10, mouth="grit" if False else "open",
                                           eyes="happy", bounce=abs(math.sin(t * 5)) * 6), **ARLO)
        L.burst(d, 640, 480, 120 + math.sin(t * 5) * 8, col=(255, 200, 70), rot=t)
        text_with_outline(d, (640, 480), str(max(1, n)), font(110), INK, PAPER, 4)
        text_with_outline(d, (640, 590), "PUSH-UPS", font(34), INK, PAPER, 3)
        L.dust(d, 520, 670, t, 3); L.dust(d, 760, 670, t + 0.3, 3)
    else:
        L.draw_person(d, 560, 650, 1.75, P(alu=140, alo=20, aru=-60, aro=30, mouth="grin", eyes="happy"), **ARLO)
        L.burst(d, 900, 300, 150, rot=t * 2)
        text_with_outline(d, (900, 300), "GREATNESS!", font(56), (255, 255, 255), INK, 4)
        if t > 25.5: L.big_word(d, 900, 420, "(it kind of worked)", t - 25.5, 40, (255, 220, 90))
    return img

def s06(t, dur):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if t < 1.7:
        return L.chapter_card(img, "FROZEN PEAS", "official sponsor of the comeback", t, dur,
                              bg=(90, 190, 120), accent=(255, 240, 150))
    d = L.room_bg(img, wall=(255, 236, 200), floor=(150, 112, 82))
    d.rounded_rectangle([240, 380, 700, 470], radius=18, fill=(196, 140, 90), outline=INK, width=6)
    for lx in (280, 660): d.line([lx, 470, lx, 640], fill=(160, 108, 66), width=14)
    for lx in (280, 660): d.line([lx - 40, 640, lx + 40, 640], fill=(160, 108, 66), width=14)
    if t < 8:
        L.draw_person(d, 430, 620, 1.7, P(lean=25, mouth="o", eyes="x", alu=120, alo=50, llu=70, llo=30,
                                          lru=-30, lro=10), **ARLO)
        L.dog(d, 700, 630, 1.2, run=t * 1.5, ear="point")
        L.impact_lines(d, 430, 560, min(1, t / 0.4), r0=70, r1=130)
        L.big_word(d, 640, 240, "*ROLLED ANKLE*", t, 60, (235, 90, 90))
    elif t < 21:
        L.draw_person(d, 420, 560, 1.7, P(mouth="flat", eyes="open", alu=90, alo=40, aru=-40, aro=20,
                                          llu=80, llo=20, lru=60, lro=10), **ARLO)
        L.pea_bag(d, 430, 610, 0.9, ang=25 + math.sin(t * 2) * 4)
        if t > 14.5:
            L.phone(d, 800, 520, 1.3, buzz=t * 8, screen=(210, 240, 255))
            text_with_outline(d, (800, 420), "buzz", font(28), (170, 170, 190), INK, 2)
            text_with_outline(d, (960, 380), "ignore. ice first.", font(28), (150, 150, 170), INK, 2)
    else:
        L.draw_person(d, 620, 560, 1.65, P(mouth="grin", eyes="happy", alu=100, alo=30, aru=-30, aro=20,
                                           llu=80, llo=20, lru=60, lro=10), **ARLO)
        L.pea_bag(d, 630, 610, 0.9, ang=20)
        L.phone(d, 900, 520, 1.3, screen=(210, 240, 255))
        L.burst(d, 620, 330, 130, col=(150, 220, 150), rot=t)
        text_with_outline(d, (620, 330), "ICED. LISTED.", font(44), (255, 255, 255), INK, 4)
        text_with_outline(d, (620, 390), "KEPT GOING.", font(44), (255, 255, 255), INK, 4)
    return L.cam(img, 1.15 if 7 < t < 9 else 1.0)

def s07(t, dur):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = L.sky_bg(img, (135, 210, 250), (210, 240, 255), ground=(240, 200, 140), ground_h=190)
    d.rectangle([300, 330, 980, 380], fill=(230, 120, 90), outline=INK, width=6)
    for lx in (330, 950): d.line([lx, 380, lx, 560], fill=(160, 108, 66), width=16)
    d.rectangle([560, 200, 720, 330], fill=(255, 245, 210), outline=INK, width=5)
    text_with_outline(d, (640, 240), "FRESH", font(36), (235, 70, 60), PAPER, 2)
    text_with_outline(d, (640, 290), "TOMATOES $1", font(32), INK, PAPER, 2)
    for i in range(5):
        L.tomato(d, 380 + i * 120, 330, 26)
    if t < 13:
        L.draw_person(d, 1080, 620, 1.6, P(mouth="grin", eyes="happy", alu=70, alo=20, bounce=abs(math.sin(t * 6)) * 3), **ARLO)
        for i in range(3):
            if t > 6.5 + i * 1.8:
                text_with_outline(d, (240, 420 + i * 10 - i * 4), ["\"EXTREMELY RED!\"", "\"HAND-PICKED!\"", "\"RIPENED ANGRY!\""][i],
                                  font(30), (255, 255, 255), INK, 3)
                L.draw_person(d, 160, 620, 1.3, P(mouth="o", eyes="wide"), flip=True,
                              hoodie=[(90, 160, 220), (240, 170, 90), (120, 190, 120)][i], hair="cap", haircol=(70, 70, 90))
    elif t < 18.5:
        stamp = pop((t - 13) / 0.35)
        sc = clamp(stamp, 0.05, 1.2)
        d = L.bg(img, (250, 245, 235))
        a = math.radians(-8)
        f = font(int(110 * sc))
        text_with_outline(d, (W / 2, H / 2 - 40), "SOLD OUT", f, (235, 70, 60), INK, 6)
        L.impact_lines(d, W / 2, H / 2 - 40, (t - 13) / 0.6, r0=200, r1=340)
        text_with_outline(d, (W / 2, H / 2 + 90), "40 MINUTES. TWICE.", font(46), INK, PAPER, 3)
    else:
        L.draw_person(d, 620, 620, 1.6, P(mouth="grin", eyes="happy", alu=120, alo=10, aru=120, aro=10), **ARLO)
        d.rounded_rectangle([820, 480, 960, 560], radius=40, fill=(255, 220, 90), outline=INK, width=5)
        text_with_outline(d, (890, 520), "$$$", font(40), INK, (255, 220, 90), 1)
        L.draw_person(d, 1080, 620, 1.45, P(mouth="smile", eyes="happy", alu=130, alo=10), flip=True, **GRAN)
        if t > 24.5:
            L.burst(d, 1080, 400, 90, col=(255, 210, 60), rot=t * 2)
            text_with_outline(d, (1080, 400), "APPROVED", font(34), INK, (255, 210, 60), 3)
    return L.cam(img, 1.14 if 13 < t < 15 else 1.0)

def s08(t, dur):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = L.room_bg(img, wall=(255, 205, 160), floor=(150, 112, 82))
    if t < 12:
        L.draw_person(d, 480, 620, 1.7, P(alu=130, alo=-30, aru=125, aro=-25, mouth="o", eyes="wide",
                                          bounce=abs(math.sin(t * 7)) * 4), **ARLO)
        for i, (x, y) in enumerate(((760, 380), (900, 330), (1030, 400))):
            p = math.sin(t * 5 + i * 2) * 14
            if i == 0:
                d.rounded_rectangle([x - 30, y + p - 20, x + 30, y + p + 20], radius=8, fill=(220, 120, 90), outline=INK, width=4)
            elif i == 1:
                L.phone(d, x, y + p, 0.8, ang=14)
            else:
                d.ellipse([x - 26, y + p - 20, x + 26, y + p + 20], fill=(170, 170, 180), outline=INK, width=4)
        if t > 6.5:
            L.big_word(d, 900, 200, "PHONE: 2%", t - 6.5, 72, (235, 90, 90))
            L.impact_lines(d, 900, 200, (t - 6.5) / 0.5, r0=80, r1=150)
    elif t < 18.5:
        L.draw_person(d, 520, 620, 1.7, P(alu=100, alo=40, aru=95, aro=35, mouth="o", eyes="wide",
                                          bounce=abs(math.sin(t * 8)) * 5), **ARLO)
        d.ellipse([820, 480 - math.sin(t * 6) * 30, 880, 540 - math.sin(t * 6) * 30], fill=(180, 180, 195), outline=INK, width=4)
        d.ellipse([836, 494 - math.sin(t * 6) * 30, 862, 514 - math.sin(t * 6) * 30], fill=(255, 170, 60), outline=INK, width=2)
        d.polygon([(848, 480 - math.sin(t * 6) * 30), (858, 462 - math.sin(t * 6) * 30), (840, 466 - math.sin(t * 6) * 30)], fill=(255, 170, 60))
        text_with_outline(d, (850, 620), "1 confused pigeon", font(30), (120, 120, 140), INK, 2)
        if t > 14: L.big_word(d, 300, 260, "orders!", t - 14, 64, (255, 210, 60))
    else:
        L.phone(d, 640, 500, 2.0, screen=(150, 220, 255), buzz=t * 10, bat=0.12)
        d.rounded_rectangle([560, 600, 720, 630], radius=8, fill=(60, 64, 80), outline=INK, width=4)
        text_with_outline(d, (640, 615), "CHARGER", font(24), (255, 210, 60), INK, 2)
        L.burst(d, 640, 500, 160, col=(255, 220, 120), rot=t)
        if t > 24.5: L.big_word(d, W / 2, 150, "money: moving. sleep: not.", t - 24.5, 44, (255, 255, 255))
    return img

def s09(t, dur):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if t < 1.7:
        return L.chapter_card(img, "3 AM", "the numbers sat unimpressed", t, dur, bg=(46, 52, 90), accent=(140, 170, 255))
    d = L.bg(img, (30, 34, 56))
    d.rectangle([0, H - 140, W, H], fill=(24, 27, 44))
    d.line([0, H - 140, W, H - 140], fill=(60, 66, 96), width=4)
    d.rectangle([980, 120, 1230, 340], fill=(38, 44, 74), outline=(70, 78, 110), width=5)
    d.rectangle([1000, 140, 1210, 320], fill=(56, 64, 100))
    if t < 14:
        glow = 0.5 + math.sin(t * 2) * 0.1
        L.phone(d, 640, 430, 2.2, screen=(int(140 * glow + 40), int(170 * glow), 255))
        L.draw_person(d, 480, 600, 1.6, P(lean=22, mouth="flat", eyes="open", alu=60, alo=30, aru=-50, aro=10), **ARLO)
        text_with_outline(d, (640, 430), "$53.00", font(44), (200, 230, 255), (30, 34, 56), 2)
        if t > 8.5: text_with_outline(d, (900, 300), "not $100.", font(38), (120, 130, 180), INK, 3)
        if t > 11: text_with_outline(d, (900, 360), "not yet.", font(38), (120, 130, 180), INK, 3)
    elif t < 21:
        L.draw_person(d, 620, 610, 1.6, P(mouth="frown", eyes="open", lean=6, alu=-40, alo=10, aru=-40, aro=10), **ARLO)
        L.sweat(d, 680, 420, t * 0.8)
        for i in range(3):
            text_with_outline(d, (300 + i * 40, 220 + i * 50), "?" * (3 - i % 2), font(40 + i * 10), (90, 100, 150), INK, 2)
        if t > 14.5: text_with_outline(d, (950, 280), "an expensive mistake?", font(34), (150, 160, 210), INK, 2)
    else:
        L.draw_person(d, 640, 640, 1.6, P(mouth="flat", eyes="closed"), **ARLO)
        L.zzz(d, 700, 470, t)
        text_with_outline(d, (W / 2, 200), "the ceiling had no answers.", font(38), (120, 130, 180), INK, 3)
    return img

def s10(t, dur):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = L.bg(img, (255, 214, 165))
    d.rectangle([0, H - 140, W, H], fill=(214, 158, 116))
    d.line([0, H - 140, W, H - 140], fill=INK, width=5)
    d.rectangle([1000, 100, 1230, 350], fill=(255, 238, 200), outline=(200, 160, 120), width=5)
    if t < 8:
        L.draw_person(d, 480, 620, 1.6, P(mouth="frown", eyes="open", lean=8), **ARLO)
        L.draw_person(d, 860, 620, 1.6, P(mouth="smile", eyes="happy", alu=60, alo=30), flip=True, **GRAN)
        L.mug(d, 670, 600, 0.8, steam=t)
        L.mug(d, 600, 600, 0.8, steam=t + 0.4)
    elif t < 21:
        L.draw_person(d, 420, 620, 1.6, P(mouth="o", eyes="open"), **ARLO)
        L.draw_person(d, 900, 620, 1.6, P(mouth="smile", eyes="happy", alu=40, alo=25), flip=True, **GRAN)
        bubble(d, 900, 430, "You keep the promises\nyou make to yourself.", 30)
        if t > 14.5:
            bubble(d, 900, 400, "You keep the promises\nyou make to yourself.", 30)
    else:
        L.draw_person(d, 480, 620, 1.6, P(mouth="smile", eyes="closed", alu=60, alo=30), **ARLO)
        L.draw_person(d, 880, 620, 1.6, P(mouth="smile", eyes="happy", alu=70, alo=30), flip=True, **GRAN)
        L.mug(d, 680, 600, 0.8, steam=t)
        L.mug(d, 610, 600, 0.8, steam=t + 0.5)
        if t > 20.5: bubble(d, 880, 410, "The morning is smarter\nthan 3 AM. Sleep.", 28)
    if t > 25.5: text_with_outline(d, (W / 2, 160), "grandmas usually are right.", font(38), (255, 240, 200), INK, 3)
    return img

def s11(t, dur):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = L.room_bg(img, wall=(255, 236, 190), floor=(150, 112, 82))
    sun = clamp((t - 2) / 6)
    d.rectangle([980, 90, 1230, 330], fill=mixc((140, 180, 255), (255, 220, 140), sun), outline=INK, width=6)
    L.whiteboard(d, 80, 150, 440, 300, ["RESET:", "tomatoes  +++", "chaos     ---", "fewer squirrels"], 30)
    if t < 14:
        L.draw_person(d, 740, 630, 1.7, P(mouth="happy" if False else "grin", eyes="happy", alu=80, alo=20), **ARLO)
        if t > 6.5: L.big_word(d, 950, 420, "MORE TOMATOES", t - 6.5, 56, (235, 90, 90))
        if t > 12.5: L.big_word(d, 950, 510, "FEWER SQUIRRELS", t - 12.5, 50, (150, 170, 90))
    elif t < 21:
        d.rounded_rectangle([820, 300, 1140, 420], radius=10, fill=(240, 240, 245), outline=INK, width=5)
        text_with_outline(d, (980, 340), "HELP WANTED", font(40), (235, 90, 90), PAPER, 2)
        text_with_outline(d, (980, 385), "the corner shop", font(28), INK, PAPER, 2)
        L.draw_person(d, 640, 630, 1.7, P(mouth="o", eyes="wide", alu=110, alo=20), **ARLO)
        L.burst(d, 980, 240, 80, col=(255, 210, 60), rot=t)
    else:
        L.draw_person(d, 560, 640, 1.7, P(mouth="grin", eyes="happy", alu=-30, alo=5, aru=-30, aro=5), **ARLO)
        if t > 22:
            p = clamp((t - 22) / 1.5)
            d.polygon([(620, 560 - p * 40), (700, 560 - p * 40), (700, 570 - p * 40), (620, 570 - p * 40)],
                      fill=(240, 240, 250), outline=INK, width=3)
            text_with_outline(d, (660, 545 - p * 40), "iron?", font(24), (150, 150, 170), INK, 2)
        text_with_outline(d, (900, 300), "least-wrinkled", font(34), (120, 120, 140), INK, 2)
        text_with_outline(d, (900, 345), "hoodie: ON", font(34), (120, 120, 140), INK, 2)
    return img

def s12(t, dur):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = L.bg(img, (255, 228, 190))
    d.rectangle([0, H - 150, W, H], fill=(170, 130, 95))
    d.line([0, H - 150, W, H - 150], fill=INK, width=5)
    d.rectangle([0, 330, W, 380], fill=(196, 140, 90), outline=INK, width=6)
    for i in range(4):
        d.rectangle([100 + i * 300, 90, 240 + i * 300, 300], fill=(230, 200, 160), outline=INK, width=4)
        d.rectangle([115 + i * 300, 110, 225 + i * 300, 200], fill=mixc((255, 255, 255), (255, 180, 120), (i % 3) / 2.5), outline=INK, width=3)
    if t < 12:
        L.draw_person(d, 400, 600, 1.65, P(mouth="smile", eyes="open", alu=-20, alo=10, aru=-20, aro=10), **ARLO)
        L.draw_person(d, 900, 600, 1.65, P(mouth="flat", eyes="open"), flip=True, **RUIZ)
        if t > 6.5: bubble(d, 900, 400, "Why should I\nhire you?", 30)
    elif t < 18.5:
        L.draw_person(d, 400, 600, 1.65, P(mouth="grin", eyes="happy", alu=90, alo=20), **ARLO)
        L.draw_person(d, 900, 600, 1.65, P(mouth="o", eyes="wide"), flip=True, **RUIZ)
        bubble(d, 430, 400, "I sold out of tomatoes\ntwice. yesterday.", 30)
    else:
        L.draw_person(d, 400, 600, 1.65, P(mouth="flat", eyes="open", alu=-30, alo=5), **ARLO)
        L.draw_person(d, 900, 600, 1.65, P(mouth="smile", eyes="happy"), flip=True, **RUIZ)
        L.mug(d, 660, 420, 0.7, steam=t)
        if t > 20:
            text_with_outline(d, (640, 200), "\"Weekends. Sixty a week.\"", font(40), (90, 170, 110), INK, 3)
            if t > 24: text_with_outline(d, (640, 260), "\"Prove it wasn't luck.\"", font(40), (90, 170, 110), INK, 3)
    return L.cam(img, 1.13 if 18.5 < t < 20.5 else 1.0)

def s13(t, dur):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = L.room_bg(img, wall=(220, 226, 240), floor=(150, 118, 86))
    d.ellipse([590, 90, 690, 190], fill=PAPER, outline=INK, width=5)
    a = math.pi * 2 * t / 6
    d.line([640, 140, 640 + math.cos(a) * 34, 140 + math.sin(a) * 34], fill=INK, width=4)
    d.line([640, 140, 640 - math.sin(a) * 22, 140 - math.cos(a) * 22], fill=INK, width=3)
    if t < 12:
        px = 400 + math.sin(t * 2.2) * 220
        L.draw_person(d, px, 640, 1.65, wpose(t, 1.4), **ARLO)
        if int(t * 2) % 2 == 0:
            L.phone(d, 640, 500, 1.1)
            text_with_outline(d, (640, 400), "check #41", font(30), (150, 150, 170), INK, 2)
    elif t < 18.5:
        L.draw_person(d, 420, 630, 1.65, P(mouth="flat", eyes="wide", alu=80, alo=20), **ARLO)
        L.phone(d, 560, 500, 1.2)
        for i in range(3):
            text_with_outline(d, (860 + i * 10, 300 + i * 60), ["casual?", "too casual?", "why like that?"][i], font(30), (150, 150, 170), INK, 2)
    else:
        L.draw_person(d, 480, 630, 1.65, P(mouth="o", eyes="wide", lean=6), **ARLO)
        L.phone(d, 620, 480, 1.6, screen=(255, 250, 200), buzz=t * 6)
        L.impact_lines(d, 620, 480, (t - 18.5) / 0.6, r0=100, r1=190)
        L.burst(d, 620, 480, 130, col=(255, 240, 160), rot=t * 3)
    return L.cam(img, 1.16 if t > 18.5 else 1.0)

def s14(t, dur):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if t < 1.7:
        return L.chapter_card(img, "+$47", "SALE CONFIRMED", t, dur, bg=(60, 190, 110), accent=(255, 230, 90))
    d = L.room_bg(img, wall=(190, 240, 205), floor=(150, 112, 82))
    if t < 8:
        L.phone(d, 640, 380, 2.0, screen=(220, 255, 230))
        text_with_outline(d, (640, 380), "+$47.00", font(52), (60, 170, 90), (220, 255, 230), 2)
        L.burst(d, 640, 380, 190 + math.sin(t * 6) * 10, col=(255, 230, 90), rot=t * 2)
        L.draw_person(d, 240, 640, 1.6, P(mouth="o", eyes="wide", alu=140, alo=20), **ARLO)
    elif t < 20.5:
        a = t * 2.4
        px = 640 + math.cos(a) * 330
        py = 560 + math.sin(a) * 60
        L.draw_person(d, px, py, 1.6, wpose(t, 2.2), **ARLO)
        L.dust(d, px - 60, py + 10, t, 3)
        text_with_outline(d, (W / 2, 180), "VICTORY LAP", font(54), (90, 200, 120), INK, 3)
        if t > 14.5: text_with_outline(d, (W / 2, 250), "push-up training: paying off", font(34), (120, 120, 140), INK, 2)
    else:
        L.draw_person(d, 480, 640, 1.7, P(mouth="grin", eyes="happy", alu=150, alo=20, aru=150, aro=20,
                                          bounce=abs(math.sin(t * 7)) * 6), **ARLO)
        confetti(d, t - 20.5)
        if t > 25.5: L.big_word(d, W / 2, 170, "$100: WITHIN REACH", t - 25.5, 64, (255, 230, 90))
    return img

def s15(t, dur):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = L.bg(img, (255, 244, 214))
    entries = [(2.0, "sell-everything pile", "+$9", 640), (7.5, "dogs", "+$12", 640),
               (13.0, "tomatoes", "+$16", 640), (18.5, "odd jobs", "+$10", 640),
               (24.5, "shop sale", "+$47", 640)]
    d.rounded_rectangle([120, 100, 760, 620], radius=14, fill=(255, 255, 255), outline=INK, width=6)
    text_with_outline(d, (440, 140), "THE FINAL TALLY", font(44), INK, PAPER, 2)
    y = 220
    shown = 0
    for st, label, amt, _ in entries:
        if t > st:
            shown += 1
            text_with_outline(d, (170, y), label, font(34), (90, 90, 110), PAPER, 2)
            text_with_outline(d, (690, y), amt, font(38), (60, 170, 90), PAPER, 2)
            y += 58
    if t > 24.5:
        text_with_outline(d, (170, y + 8), "TOTAL", font(40), INK, PAPER, 2)
        text_with_outline(d, (690, y + 8), "$94", font(44), (235, 90, 90), PAPER, 2)
    L.draw_person(d, 980, 640, 1.6, P(mouth="smile", eyes="happy", alu=60, alo=20), **ARLO)
    if t > 24.5:
        L.draw_person(d, 1150, 640, 1.45, P(mouth="smile", eyes="happy", alu=60, alo=30), flip=True, **GRAN)
        L.coin(d, 1060, 480, 30)
        text_with_outline(d, (1060, 400), "grandma: +$6", font(32), (200, 160, 40), INK, 2)
    if t > 26.5:
        L.burst(d, 440, 560, 90, col=(255, 210, 60), rot=t * 2)
        text_with_outline(d, (440, 560), "$100", font(52), (255, 210, 60), INK, 3)
    return img

def s16(t, dur):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = L.bg(img, (255, 232, 200))
    d.rectangle([0, H - 150, W, H], fill=(210, 170, 130))
    d.line([0, H - 150, W, H - 150], fill=INK, width=5)
    d.rectangle([1040, 110, 1220, 330], fill=(255, 220, 160), outline=(200, 160, 120), width=5)
    if t < 8:
        L.draw_person(d, 620, 620, 1.7, P(mouth="smile", eyes="open", alu=-15, alo=10, aru=-15, aro=10), **ARLO)
        L.notebook(d, 760, 600, 0.9)
        text_with_outline(d, (W / 2, 170), "$100. 24 hours.", font(52), INK, PAPER, 3)
    elif t < 16:
        L.draw_person(d, 620, 620, 1.7, P(mouth="flat", eyes="open", lean=3), **ARLO)
        text_with_outline(d, (W / 2, 170), "the number wasn't the point.", font(46), INK, PAPER, 3)
        if t > 11: L.big_word(d, W / 2, 300, "HE STARTED.", t - 11, 66, (255, 170, 80))
    elif t < 24:
        L.draw_person(d, 620, 620, 1.7, P(mouth="smile", eyes="happy"), **ARLO)
        if t > 16.5: L.big_word(d, W / 2, 300, "AND KEPT STARTING.", t - 16.5, 62, (255, 170, 80))
        L.dust(d, 500, 640, t, 2); L.dust(d, 760, 640, t + 0.4, 2)
    else:
        n = int((t - 24) / 1.6) + 1
        for i in range(min(n, 4)):
            x = 300 + i * 220
            L.draw_person(d, x, 620, 1.1, P(mouth="grin", eyes="happy", alu=120, alo=20), **ARLO)
        text_with_outline(d, (W / 2, 200), "every hour: a newer him.", font(44), INK, PAPER, 3)
    return L.cam(img, 1.0 + 0.04 * math.sin(t * 0.5))

def s17(t, dur):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = L.bg(img, (60, 58, 110))
    bands = [(90, 70, 140), (130, 80, 150), (190, 100, 140), (240, 140, 120)]
    for i, c in enumerate(bands):
        d.rectangle([0, 40 + i * 100, W, 140 + i * 100], fill=c)
    stars = clamp((t - 8) / 8)
    for i in range(24):
        sx = (i * 137) % W
        sy = (i * 89) % 200
        if (i % 3) / 2 < stars:
            d.ellipse([sx, sy, sx + 4, sy + 4], fill=(255, 245, 200))
    L.city_skyline(d, 520, (40, 40, 70), seed=5)
    d.rectangle([0, 520, W, H], fill=(52, 50, 92))
    d.rectangle([0, 500, W, 528], fill=(70, 66, 110))
    for x in range(0, W, 80): d.rectangle([x, 500, x + 10, 528], fill=(90, 84, 130), outline=INK, width=2)
    d.line([0, 514, W, 514], fill=(90, 84, 130), width=8)
    L.draw_person(d, 500, 600, 1.55, P(llu=70, llo=40, lru=50, lro=30, mouth="smile", eyes="open",
                                       alu=70, alo=30), **ARLO)
    L.notebook(d, 600, 560, 0.8)
    L.tomato(d, 1060, 560, 20)
    d.polygon([(1060, 620), (1000, 560), (1120, 560)], fill=(120, 90, 60), outline=INK, width=3)
    L.dog(d, 820, 600, 0.9, run=t * 0.2, ear="point")
    if t > 8.5: text_with_outline(d, (W / 2, 160), "not a fortune.", font(44), (255, 230, 170), INK, 3)
    if t > 14.5: text_with_outline(d, (W / 2, 230), "but proof. HIS proof.", font(48), (255, 230, 170), INK, 4)
    if t > 26:
        sc = pop((t - 26) / 0.5)
        d2 = Draw(img)
        d2.rectangle([0, 0, W, H], fill=(0, 0, 0, int(140 * clamp((t - 26) / 1.5))))
        text_with_outline(d, (W / 2, 340), "THE END", font(int(100 * clamp(sc, 0.05, 1.15))), (255, 210, 60), INK, 5)
        text_with_outline(d, (W / 2, 430), "start. then keep starting.", font(36), (255, 255, 255), INK, 3)
    return L.cam(img, 1.0 + 0.03 * math.sin(t * 0.4))

SCENE_FN = {i: fn for i, fn in enumerate([s01, s02, s03, s04, s05, s06, s07, s08, s09, s10,
                                          s11, s12, s13, s14, s15, s16, s17], start=1)}
