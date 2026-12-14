"""Draws the 10 RTB crew stickers. Usage: python3 render.py OUTDIR [design numbers]
All sizes are base units; S is the supersample factor. Port these layouts to the portal canvas code."""
import math, re, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(HERE, "fonts") + "/"
S = 2  # supersample
OUT = sys.argv[1]
LOGO = Image.open(os.path.join(HERE, "rtb-logo-white.png")).convert("RGBA")

WHITE = (255, 255, 255, 255)
BLACK = (0, 0, 0, 255)
INK = (20, 20, 20, 255)
PANEL = (31, 31, 31, 255)
RED = (255, 0, 40, 255)
ORANGE = (255, 112, 0, 255)
YELLOW = (255, 255, 0, 255)


def font(name, size):
    return ImageFont.truetype(F + name, max(1, int(size * S)))


def P(v):
    return int(round(v * S))


def canvas(w, h):
    im = Image.new("RGBA", (P(w), P(h)), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def tw(d, s, f, track=0):
    if not track:
        return d.textlength(s, font=f) / S
    return sum(d.textlength(c, font=f) for c in s) / S + track * (len(s) - 1)


def text(d, x, y, s, f, fill, anchor="ls", track=0, stroke=0, stroke_fill=None):
    """x,y in base units. anchor horizontal: l/m/r, vertical uses PIL codes."""
    if not track:
        d.text((P(x), P(y)), s, font=f, fill=fill, anchor=anchor,
               stroke_width=P(stroke) if stroke else 0, stroke_fill=stroke_fill)
        return
    total = tw(d, s, f, track)
    h = anchor[0]
    cx = x - (total / 2 if h == "m" else total if h == "r" else 0)
    for c in s:
        d.text((P(cx), P(y)), c, font=f, fill=fill, anchor="l" + anchor[1],
               stroke_width=P(stroke) if stroke else 0, stroke_fill=stroke_fill)
        cx += d.textlength(c, font=f) / S + track


def fit(d, s, name, max_w, max_size, track=0):
    size = max_size
    while size > 8:
        f = font(name, size)
        if tw(d, s, f, track) <= max_w:
            return f, size
        size -= 1
    return font(name, size), size


def cap_h(f):
    # height of capital letters in base units
    b = f.getbbox("H", anchor="ls")
    return (b[3] - b[1]) / S


def logo(color=WHITE, h=60):
    lw = int(LOGO.width * P(h) / LOGO.height)
    lg = LOGO.resize((lw, P(h)), Image.LANCZOS)
    solid = Image.new("RGBA", lg.size, color)
    solid.putalpha(ImageChops.multiply(lg.split()[3], Image.new("L", lg.size, color[3])))
    return solid


def paste(im, src, x, y):
    im.alpha_composite(src, (P(x), P(y)))


def shadow(im, radius=14, alpha=110, off=(0, 6)):
    a = im.split()[3].filter(ImageFilter.GaussianBlur(P(radius)))
    a = a.point(lambda v: int(v * alpha / 255))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh.putalpha(a)
    base = Image.new("RGBA", im.size, (0, 0, 0, 0))
    base.alpha_composite(sh, (P(off[0]), P(off[1])))
    base.alpha_composite(im)
    return base


def finish(im, name, pad=24):
    bb = im.split()[3].getbbox()
    im = im.crop((max(0, bb[0] - P(pad)), max(0, bb[1] - P(pad)),
                  min(im.width, bb[2] + P(pad)), min(im.height, bb[3] + P(pad))))
    im = im.resize((im.width // S, im.height // S), Image.LANCZOS)
    im.save(os.path.join(OUT, name))
    return im


def split_time(t):
    m = re.match(r"(\d+)(?::(\d+))?(AM|PM)", t)
    return m.group(1), m.group(2) or "00", m.group(3)


# 1. THE BLOCK ----------------------------------------------------------
def d1(t):
    W, H = 900, 640
    im, d = canvas(W, H)
    d.rounded_rectangle([0, 0, P(W), P(H)], radius=P(30), fill=PANEL)
    M = 70
    lg = logo(WHITE, 54)
    paste(im, lg, M, 64)
    lw = lg.width / S
    d.rectangle([P(M + lw + 22), P(90), P(W - M), P(92)], fill=WHITE)
    f, sz = fit(d, t, "Anton.ttf", W - 2 * M, 300)
    y = 160 + cap_h(f)
    text(d, M - 4, y, t, f, WHITE)
    fc = font("Anton.ttf", 150)
    y2 = y + 30 + cap_h(fc)
    text(d, M - 2, y2, "CREW", fc, WHITE)
    cw = tw(d, "CREW", fc)
    d.rectangle([P(M + cw + 30), P(y2 - 22), P(W - M), P(y2)], fill=RED)
    fl = font("BCBold.ttf", 30)
    text(d, W - M, y2 - 40, "RAISE THE BAR", fl, (255, 255, 255, 160), anchor="rs", track=4)
    return finish(shadow(im, 10, 70), "01_the_block.png", 30)


# 2. THE SEAL -----------------------------------------------------------
def circle_text(im, cx, cy, r, s, f, fill, track=6, start=-90):
    d = ImageDraw.Draw(im)
    widths = [d.textlength(c, font=f) / S + track for c in s]
    total = sum(widths)
    ang = start - math.degrees(total / r) / 2
    for c, w in zip(s, widths):
        mid = ang + math.degrees((w / 2) / r)
        tile = Image.new("RGBA", (P(120), P(120)), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        td.text((P(60), P(60)), c, font=f, fill=fill, anchor="mm")
        rot = tile.rotate(-(mid + 90), resample=Image.BICUBIC)
        x = cx + r * math.cos(math.radians(mid))
        y = cy + r * math.sin(math.radians(mid))
        im.alpha_composite(rot, (P(x) - P(60), P(y) - P(60)))
        ang += math.degrees(w / r)


def circle_text_bottom(im, cx, cy, r, s, f, fill, track=6):
    d = ImageDraw.Draw(im)
    widths = [d.textlength(c, font=f) / S + track for c in s]
    total = sum(widths)
    ang = 90 + math.degrees(total / r) / 2
    for c, w in zip(s, widths):
        mid = ang - math.degrees((w / 2) / r)
        tile = Image.new("RGBA", (P(120), P(120)), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        td.text((P(60), P(60)), c, font=f, fill=fill, anchor="mm")
        rot = tile.rotate(90 - mid, resample=Image.BICUBIC)
        x = cx + r * math.cos(math.radians(mid))
        y = cy + r * math.sin(math.radians(mid))
        im.alpha_composite(rot, (P(x) - P(60), P(y) - P(60)))
        ang -= math.degrees(w / r)


def d2(t):
    D = 760
    im, d = canvas(D, D)
    c = D / 2
    d.ellipse([0, 0, P(D), P(D)], fill=INK)
    d.ellipse([P(18), P(18), P(D - 18), P(D - 18)], outline=WHITE, width=P(5))
    d.ellipse([P(118), P(118), P(D - 118), P(D - 118)], outline=WHITE, width=P(3))
    f = font("BCXB.ttf", 46)
    circle_text(im, c, c, 296, "RAISE THE BAR", f, WHITE, track=10, start=-90)
    circle_text_bottom(im, c, c, 296, "STRENGTH CREW", f, WHITE, track=10)
    for a in (180, 0):
        x = c + 296 * math.cos(math.radians(a)); y = c + 296 * math.sin(math.radians(a))
        d.ellipse([P(x - 8), P(y - 8), P(x + 8), P(y + 8)], fill=RED)
    lg = logo(WHITE, 52)
    paste(im, lg, c - lg.width / S / 2, 196)
    ft, _ = fit(d, t, "Anton.ttf", 420, 190)
    yb = 300 + cap_h(ft)
    text(d, c, yb, t, ft, WHITE, anchor="ms")
    fc = font("Anton.ttf", 78)
    text(d, c, yb + 26 + cap_h(fc), "CREW", fc, RED, anchor="ms", track=14)
    return finish(shadow(im, 12, 90), "02_the_seal.png", 30)


# 3. TAPE --------------------------------------------------------------
def tape(w, h, fill, teeth=14):
    im, d = canvas(w, h)
    pts = []
    step = h / teeth
    pts.append((0, 0))
    pts.append((w, 0))
    for i in range(teeth + 1):
        pts.append((w - (10 if i % 2 else 0), i * step))
    pts.append((0, h))
    for i in range(teeth, -1, -1):
        pts.append(((10 if i % 2 else 0), i * step))
    d.polygon([(P(x), P(y)) for x, y in pts], fill=fill)
    return im, d


def d3(t):
    im, d = canvas(1000, 520)
    a, ad = tape(820, 210, WHITE)
    f, _ = fit(ad, t + " CREW", "Anton.ttf", 700, 160)
    text(ad, 410, 105 + cap_h(f) / 2, t + " CREW", f, INK, anchor="ms")
    b, bd = tape(500, 120, INK, teeth=8)
    lg = logo(WHITE, 56)
    paste(b, lg, 40, 32)
    fb = font("BCXB.ttf", 30)
    text(bd, 40 + lg.width / S + 26, 60 + cap_h(fb) / 2, "RAISE THE BAR", fb, WHITE, track=4)
    a = a.rotate(-3, expand=True, resample=Image.BICUBIC)
    b = b.rotate(4, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(b, (P(380), P(270)))
    im.alpha_composite(a, (P(60), P(60)))
    return finish(shadow(im, 10, 120, (0, 8)), "03_tape.png", 30)


# 4. VARSITY -----------------------------------------------------------
def d4(t):
    im, d = canvas(1000, 720)
    lg = logo(WHITE, 70)
    # black backing for logo legibility
    lgb = logo(BLACK, 70)
    for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3), (3, 3), (-3, 3)):
        paste(im, lgb, 500 - lg.width / S / 2 + dx, 40 + dy)
    paste(im, lg, 500 - lg.width / S / 2, 40)
    f, _ = fit(d, t, "Anton.ttf", 760, 300)
    y = 150 + cap_h(f)
    text(d, 500, y, t, f, BLACK, anchor="ms", stroke=26, stroke_fill=BLACK)
    text(d, 500, y, t, f, RED, anchor="ms", stroke=16, stroke_fill=RED)
    text(d, 500, y, t, f, WHITE, anchor="ms", stroke=6, stroke_fill=BLACK)
    # ribbon
    ry = y + 40
    rh = 120
    rw = 560
    x0 = 500 - rw / 2
    tail = [(x0 - 90, ry + 24), (x0 + 10, ry + 24), (x0 + 10, ry + rh + 24), (x0 - 90, ry + rh + 24), (x0 - 50, ry + 24 + rh / 2)]
    d.polygon([(P(a), P(b)) for a, b in tail], fill=(170, 0, 27, 255), outline=BLACK, width=P(5))
    tail2 = [(W2 := 1000 - xx, yy) for xx, yy in tail]
    d.polygon([(P(a), P(b)) for a, b in tail2], fill=(170, 0, 27, 255), outline=BLACK, width=P(5))
    d.rectangle([P(x0), P(ry), P(x0 + rw), P(ry + rh)], fill=RED, outline=BLACK, width=P(6))
    fc = font("Anton.ttf", 92)
    text(d, 500, ry + rh / 2 + cap_h(fc) / 2, "CREW", fc, WHITE, anchor="ms", track=18)
    return finish(shadow(im, 12, 120), "04_varsity.png", 30)


# 5. ECHO --------------------------------------------------------------
def d5(t):
    im, d = canvas(1000, 1200)
    M = 40
    f, _ = fit(d, t, "Anton.ttf", 820, 330)
    ch = cap_h(f)
    y = 40 + ch
    for alpha in (90, 170):
        text(d, M, y, t, f, (0, 0, 0, 0), stroke=3, stroke_fill=(255, 255, 255, alpha))
        y += ch + 22
    text(d, M, y, t, f, WHITE)
    by = y + 30
    bh = 120
    fc = font("Anton.ttf", 84)
    lg = logo(INK, 54)
    bw = max(tw(d, t, f), 28 + tw(d, "CREW", fc, 10) + 50 + lg.width / S + 28)
    d.rectangle([P(M), P(by), P(M + bw), P(by + bh)], fill=WHITE)
    text(d, M + 28, by + bh / 2 + cap_h(fc) / 2, "CREW", fc, INK, track=10)
    paste(im, lg, M + bw - 28 - lg.width / S, by + bh / 2 - 27)
    return finish(shadow(im, 14, 120), "05_echo.png", 30)


# 6. ALARM -------------------------------------------------------------
def d6(t):
    h, m, ap = split_time(t)
    im, d = canvas(940, 640)
    # bells/buttons
    d.rounded_rectangle([P(170), P(30), P(330), P(78)], radius=P(14), fill=(60, 60, 60, 255))
    d.rounded_rectangle([P(610), P(30), P(770), P(78)], radius=P(14), fill=RED)
    d.rounded_rectangle([P(40), P(60), P(900), P(600)], radius=P(60), fill=INK)
    d.rounded_rectangle([P(90), P(160), P(850), P(500)], radius=P(26), fill=(8, 8, 8, 255),
                        outline=(55, 55, 55, 255), width=P(4))
    lg = logo(WHITE, 46)
    paste(im, lg, 100, 98)
    fl = font("BCXB.ttf", 34)
    text(d, 840, 98 + 23 + cap_h(fl) / 2, "ALARM SET", fl, (255, 255, 255, 170), anchor="rs", track=5)
    clock = f"{h}:{m}"
    ghost = "8" * len(h) + ":88"
    f = font("Anton.ttf", 250)
    cx = 430
    ybase = 330 + cap_h(f) / 2
    # glow
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    text(gd, cx, ybase, clock, f, RED, anchor="ms")
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(P(14))))
    text(d, cx, ybase, clock, f, RED, anchor="ms")
    fa = font("Anton.ttf", 70)
    gw = tw(d, clock, f)
    text(d, cx + gw / 2 + 22, ybase, ap, fa, RED)
    fc = font("Anton.ttf", 64)
    text(d, 470, 545 + cap_h(fc) / 2, "CREW", fc, WHITE, anchor="ms", track=22)
    d.rectangle([P(140), P(545), P(300), P(549)], fill=(255, 255, 255, 120))
    d.rectangle([P(640), P(545), P(800), P(549)], fill=(255, 255, 255, 120))
    return finish(shadow(im, 12, 110), "06_alarm.png", 30)


# 7. PILL TAG ----------------------------------------------------------
def d7(t):
    im, d = canvas(1100, 200)
    H = 150
    fc = font("Anton.ttf", 84)
    label = t + " CREW"
    lw = tw(d, label, fc, 3)
    lg = logo(INK, 58)
    gw = lg.width / S
    W = 50 + gw + 34 + 4 + 34 + lw + 56
    d.rounded_rectangle([P(10), P(10), P(10 + W), P(10 + H)], radius=P(H / 2), fill=WHITE)
    paste(im, lg, 60, 10 + H / 2 - 29)
    x = 60 + gw + 34
    d.rectangle([P(x), P(10 + 36), P(x + 4), P(10 + H - 36)], fill=RED)
    text(d, x + 38, 10 + H / 2 + cap_h(fc) / 2, label, fc, INK, track=3)
    return finish(shadow(im, 10, 110), "07_pill_tag.png", 30)


# 8. TICKET ------------------------------------------------------------
def d8(t):
    h, m, ap = split_time(t)
    W, H = 1000, 440
    im, d = canvas(W, H)
    stub = 250
    px = W - stub
    d.rounded_rectangle([0, 0, P(px), P(H)], radius=P(22), fill=WHITE)
    d.rounded_rectangle([P(px), 0, P(W), P(H)], radius=P(22), fill=INK)
    d.rectangle([P(px - 30), 0, P(px + 30), P(H)], fill=WHITE)
    d.rectangle([P(px), 0, P(px + 30), P(H)], fill=INK)
    # notches
    cut = Image.new("L", im.size, 255)
    cd = ImageDraw.Draw(cut)
    for yy in (0, H):
        cd.ellipse([P(px - 30), P(yy - 30), P(px + 30), P(yy + 30)], fill=0)
    for yy in range(40, H - 30, 34):
        cd.ellipse([P(px - 5), P(yy), P(px + 5), P(yy + 10)], fill=0)
    im.putalpha(ImageChops.multiply(im.split()[3], cut))
    d = ImageDraw.Draw(im)
    M = 60
    fs = font("BCXB.ttf", 34)
    text(d, M, 90, "MEMBER OF THE", fs, (20, 20, 20, 180), track=6)
    f, _ = fit(d, t, "Anton.ttf", px - 2 * M - 40, 200)
    y = 120 + cap_h(f)
    text(d, M - 4, y, t, f, INK)
    fc = font("Anton.ttf", 96)
    text(d, M, y + 24 + cap_h(fc), "CREW", fc, RED, track=16)
    # stub
    lg = logo(WHITE, 60).rotate(90, expand=True)
    paste(im, lg, px + 50, H / 2 - lg.height / S / 2)
    fn = font("BCXB.ttf", 30)
    num = f"NO. {int(h):02d}{m}"
    tmp = Image.new("RGBA", (P(400), P(60)), (0, 0, 0, 0))
    tdd = ImageDraw.Draw(tmp)
    text(tdd, 200, 30 + cap_h(fn) / 2, num, fn, WHITE, anchor="ms", track=6)
    tmp = tmp.rotate(90, expand=True)
    im.alpha_composite(tmp, (P(px + 150), P(H / 2 - 200)))
    return finish(shadow(im, 12, 110), "08_ticket.png", 30)


# 9. SUNRISE -----------------------------------------------------------
def d9(t):
    W = 900
    im, d = canvas(W, 820)
    cx, base, r = W / 2, 380, 320
    sun = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sun)
    sd.pieslice([P(cx - r), P(base - r), P(cx + r), P(base + r)], 180, 360, fill=ORANGE)
    r2 = r - 70
    sd.pieslice([P(cx - r2), P(base - r2), P(cx + r2), P(base + r2)], 180, 360, fill=YELLOW)
    # retro stripes
    mask = Image.new("L", im.size, 255)
    md = ImageDraw.Draw(mask)
    gap, yy = 6, base - 16
    for i in range(6):
        md.rectangle([0, P(yy - gap), P(W), P(yy)], fill=0)
        yy -= 32 + i * 6
        gap += 3
    sun.putalpha(ImageChops.multiply(sun.split()[3], mask))
    im.alpha_composite(sun)
    d = ImageDraw.Draw(im)
    bh = 360
    d.rounded_rectangle([P(40), P(base), P(W - 40), P(base + bh)], radius=P(26), fill=INK)
    d.rectangle([P(40), P(base), P(W - 40), P(base + 30)], fill=INK)
    f, _ = fit(d, t, "Anton.ttf", 470, 190)
    y = base + 60 + cap_h(f)
    text(d, 90, y, t, f, WHITE)
    fc = font("Anton.ttf", 92)
    text(d, W - 90, y, "CREW", fc, ORANGE, anchor="rs", track=6)
    lg = logo(WHITE, 44)
    paste(im, lg, 90, base + bh - 44 - 30)
    fl = font("BCXB.ttf", 28)
    text(d, W - 90, base + bh - 52 + cap_h(fl) / 2 + 22 - 14, "BEFORE THE SUN", fl, (255, 255, 255, 160), anchor="rs", track=5)
    return finish(shadow(im, 12, 100), "09_sunrise.png", 30)


# 10. SLASH ------------------------------------------------------------
def d10(t):
    im, d = canvas(1100, 520)
    sk = 70

    def para(x, y, w, h, fill):
        d.polygon([(P(x + sk), P(y)), (P(x + w + sk), P(y)), (P(x + w), P(y + h)), (P(x), P(y + h))], fill=fill)

    fi = font("BCBlkI.ttf", 230)
    label = t
    lw = tw(d, label, fi)
    W = max(lw + 160, 640)
    para(70, 40, W, 270, RED)
    text(d, 70 + 80, 40 + 135 + cap_h(fi) / 2, label, fi, WHITE)
    fc = font("BCBlkI.ttf", 120)
    cw = tw(d, "CREW", fc, 8)
    lg = logo(WHITE, 62)
    bw = cw + lg.width / S + 150
    bx = 70 + W - bw - 30
    para(bx - 30, 290, bw, 150, INK)
    text(d, bx + 34, 290 + 75 + cap_h(fc) / 2, "CREW", fc, WHITE, track=8)
    paste(im, lg, bx + 34 + cw + 40, 290 + 75 - 31)
    return finish(shadow(im, 12, 110), "10_slash.png", 30)


DESIGNS = [
    (d1, "THE BLOCK", "5AM"),
    (d2, "THE SEAL", "5AM"),
    (d3, "TAPE", "6AM"),
    (d4, "VARSITY", "5AM"),
    (d5, "ECHO", "5AM"),
    (d6, "ALARM CLOCK", "5:20AM"),
    (d7, "PILL TAG", "5:20AM"),
    (d8, "TICKET", "5AM"),
    (d9, "SUNRISE", "5AM"),
    (d10, "SLASH", "6PM"),
]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[2:] if len(sys.argv) > 2 else None
    for i, (fn, name, t) in enumerate(DESIGNS, 1):
        if only and str(i) not in only:
            continue
        im = fn(t)
        print(i, name, t, im.size)
