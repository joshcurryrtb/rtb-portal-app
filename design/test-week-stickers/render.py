"""Draws the 10 RTB test week PB stickers. Usage: python3 render.py OUTDIR [design numbers]
Needs fonts/ (Anton, Barlow Condensed) and rtb-logo-white.png beside this script, same as the crew sticker renderer.
All sizes are base units; S is the supersample factor."""
import math, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = os.environ.get("RTB_ASSETS") or os.path.dirname(os.path.abspath(__file__))
F = os.path.join(HERE, "fonts") + "/"
S = 2
OUT = sys.argv[1]
LOGO = Image.open(os.path.join(HERE, "rtb-logo-white.png")).convert("RGBA")

WHITE = (255, 255, 255, 255)
BLACK = (0, 0, 0, 255)
INK = (20, 20, 20, 255)
PANEL = (31, 31, 31, 255)
RED = (255, 0, 40, 255)
DARKRED = (170, 0, 27, 255)
ORANGE = (255, 112, 0, 255)
YELLOW = (255, 255, 0, 255)
MUTED = (255, 255, 255, 150)

# Sample PBs (placeholders). In the portal these come from the member's test week results.
LIFTS = [("DEADLIFT", "180"), ("SQUAT", "140"), ("BENCH", "100")]
UNIT = "KG"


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


def finish(im, name, pad=30):
    bb = im.split()[3].getbbox()
    im = im.crop((max(0, bb[0] - P(pad)), max(0, bb[1] - P(pad)),
                  min(im.width, bb[2] + P(pad)), min(im.height, bb[3] + P(pad))))
    im = im.resize((im.width // S, im.height // S), Image.LANCZOS)
    im.save(os.path.join(OUT, name))
    return im


def num_unit(d, x, y, n, fn, fu, fill_n, fill_u, anchor="r", gap=8):
    """Draw number + KG on one baseline. anchor r: right edge at x; l: left edge at x; m: centred."""
    w = tw(d, n, fn) + gap + tw(d, UNIT, fu)
    x0 = x - w if anchor == "r" else x - w / 2 if anchor == "m" else x
    text(d, x0, y, n, fn, fill_n)
    text(d, x0 + tw(d, n, fn) + gap, y, UNIT, fu, fill_u)
    return w


# 1. SCOREBOARD -----------------------------------------------------------
def d1():
    W, H = 900, 820
    im, d = canvas(W, H)
    d.rounded_rectangle([0, 0, P(W), P(H)], radius=P(30), fill=PANEL)
    M = 70
    lg = logo(WHITE, 50)
    paste(im, lg, M, 60)
    lw = lg.width / S
    d.rectangle([P(M + lw + 22), P(84), P(W - M), P(86)], fill=WHITE)
    fh = font("Anton.ttf", 128)
    y = 150 + cap_h(fh)
    text(d, M - 3, y, "TEST WEEK", fh, WHITE)
    hw = tw(d, "TEST WEEK", fh)
    fp = font("Anton.ttf", 92)
    bx = M + hw + 28
    d.rounded_rectangle([P(bx), P(y - cap_h(fh)), P(W - M), P(y)], radius=P(14), fill=RED)
    text(d, (bx + W - M) / 2, y - cap_h(fh) / 2 + cap_h(fp) / 2, "PB", fp, WHITE, anchor="ms", track=4)
    fl = font("BCXB.ttf", 46)
    fn = font("Anton.ttf", 112)
    fu = font("BCXB.ttf", 44)
    ry = y + 36
    rh = 150
    for i, (lift, n) in enumerate(LIFTS):
        top = ry + i * rh
        d.rectangle([P(M), P(top), P(W - M), P(top + 2)], fill=(255, 255, 255, 50))
        base = top + rh / 2 + cap_h(fn) / 2
        d.rectangle([P(M), P(base - cap_h(fn)), P(M + 8), P(base)], fill=RED)
        text(d, M + 34, base - cap_h(fn) / 2 + cap_h(fl) / 2, lift, fl, MUTED, track=5)
        num_unit(d, W - M, base, n, fn, fu, WHITE, RED)
    return finish(shadow(im, 10, 70), "01_scoreboard.png")


# 2. THE MEDAL ------------------------------------------------------------
def circle_text(im, cx, cy, r, s, f, fill, track=6, bottom=False):
    d = ImageDraw.Draw(im)
    widths = [d.textlength(c, font=f) / S + track for c in s]
    total = sum(widths)
    if not bottom:
        ang = -90 - math.degrees(total / r) / 2
    else:
        ang = 90 + math.degrees(total / r) / 2
    for c, w in zip(s, widths):
        if not bottom:
            mid = ang + math.degrees((w / 2) / r)
            rot_a = -(mid + 90)
        else:
            mid = ang - math.degrees((w / 2) / r)
            rot_a = 90 - mid
        tile = Image.new("RGBA", (P(120), P(120)), (0, 0, 0, 0))
        ImageDraw.Draw(tile).text((P(60), P(60)), c, font=f, fill=fill, anchor="mm")
        rot = tile.rotate(rot_a, resample=Image.BICUBIC)
        x = cx + r * math.cos(math.radians(mid))
        y = cy + r * math.sin(math.radians(mid))
        im.alpha_composite(rot, (P(x) - P(60), P(y) - P(60)))
        ang += math.degrees(w / r) * (-1 if bottom else 1)


def d2():
    D = 800
    im, d = canvas(D, D)
    c = D / 2
    d.ellipse([0, 0, P(D), P(D)], fill=INK)
    d.ellipse([P(18), P(18), P(D - 18), P(D - 18)], outline=WHITE, width=P(5))
    d.ellipse([P(112), P(112), P(D - 112), P(D - 112)], outline=WHITE, width=P(3))
    f = font("BCXB.ttf", 48)
    circle_text(im, c, c, 312, "TEST WEEK PB", f, WHITE, track=12)
    circle_text(im, c, c, 312, "RAISE THE BAR", f, WHITE, track=12, bottom=True)
    for a in (180, 0):
        x = c + 312 * math.cos(math.radians(a)); y = c + 312 * math.sin(math.radians(a))
        d.ellipse([P(x - 9), P(y - 9), P(x + 9), P(y + 9)], fill=RED)
    lg = logo(WHITE, 46)
    paste(im, lg, c - lg.width / S / 2, 168)
    fl = font("BCXB.ttf", 36)
    fn = font("Anton.ttf", 84)
    fu = font("BCXB.ttf", 34)
    L, R = c - 200, c + 200
    for i, (lift, n) in enumerate(LIFTS):
        base = 330 + i * 112
        text(d, L, base - cap_h(fn) / 2 + cap_h(fl) / 2, lift, fl, MUTED, track=4)
        num_unit(d, R, base, n, fn, fu, WHITE, RED, gap=6)
        if i < 2:
            d.rectangle([P(L), P(base + 26), P(R), P(base + 28)], fill=(255, 255, 255, 45))
    return finish(shadow(im, 12, 90), "02_medal.png")


# 3. PODIUM ---------------------------------------------------------------
def d3():
    W = 1000
    im, d = canvas(W, 760)
    # header bar
    d.rounded_rectangle([P(40), P(30), P(W - 40), P(150)], radius=P(22), fill=INK)
    lg = logo(WHITE, 50)
    paste(im, lg, 80, 65)
    fh = font("Anton.ttf", 82)
    text(d, W - 80, 90 + cap_h(fh) / 2, "TEST WEEK PB", fh, WHITE, anchor="rs", track=3)
    order = [(LIFTS[1], 300, WHITE, INK), (LIFTS[0], 400, RED, WHITE), (LIFTS[2], 240, INK, WHITE)]
    bw, gap = 296, 16
    x = 40
    floor = 740
    fn = font("Anton.ttf", 118)
    fu = font("BCXB.ttf", 40)
    fl = font("BCXB.ttf", 42)
    for (lift, n), h, bg, fg in order:
        top = floor - h
        d.rounded_rectangle([P(x), P(top), P(x + bw), P(floor)], radius=P(18), fill=bg)
        if bg == INK:
            d.rounded_rectangle([P(x), P(top), P(x + bw), P(floor)], radius=P(18), outline=(70, 70, 70, 255), width=P(3))
        cx = x + bw / 2
        nb = top + 34 + cap_h(fn)
        num_unit(d, cx, nb, n, fn, fu, fg, (fg if bg == RED else RED), anchor="m")
        text(d, cx, floor - 34, lift, fl, fg, anchor="ms", track=6)
        x += bw + gap
    return finish(shadow(im, 12, 110), "03_podium.png")


# 4. TAPE -----------------------------------------------------------------
def tape(w, h, fill, teeth=14):
    im, d = canvas(w, h)
    step = h / teeth
    pts = [(0, 0), (w, 0)]
    for i in range(teeth + 1):
        pts.append((w - (10 if i % 2 else 0), i * step))
    pts.append((0, h))
    for i in range(teeth, -1, -1):
        pts.append(((10 if i % 2 else 0), i * step))
    d.polygon([(P(x), P(y)) for x, y in pts], fill=fill)
    return im, d


def d4():
    im, d = canvas(1000, 900)
    lg = logo(WHITE, 56)
    fh = font("Anton.ttf", 78)
    _, tmpd = canvas(10, 10)
    hb, hd = tape(44 + lg.width / S + 30 + tw(tmpd, "TEST WEEK PB", fh, 3) + 50, 130, INK, teeth=10)
    paste(hb, lg, 44, 37)
    text(hd, 44 + lg.width / S + 30, 65 + cap_h(fh) / 2, "TEST WEEK PB", fh, WHITE, track=3)
    strips = []
    fl = font("Anton.ttf", 112)
    fn = font("Anton.ttf", 112)
    fu = font("Anton.ttf", 60)
    for lift, n in LIFTS:
        s, sd = tape(780, 160, WHITE, teeth=12)
        text(sd, 50, 80 + cap_h(fl) / 2, lift, fl, INK)
        num_unit(sd, 730, 80 + cap_h(fl) / 2, n, fn, fu, RED, INK)
        strips.append(s)
    rots = [-2.5, 2, -1.5]
    xs = [90, 130, 70]
    ys = [180, 360, 540]
    for s, r, x, y in zip(strips, rots, xs, ys):
        s = s.rotate(r, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(s, (P(x), P(y)))
    hb = hb.rotate(3, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(hb, (P(60), P(50)))
    return finish(shadow(im, 10, 120, (0, 8)), "04_tape.png")


# 5. PLATES ---------------------------------------------------------------
def shade(c, k):
    return (int(c[0] * k), int(c[1] * k), int(c[2] * k), 255)


def d5():
    D, gap, M = 300, 34, 40
    W = 3 * D + 2 * gap + 2 * M
    im, d = canvas(W, 660)
    # header pill
    lg = logo(WHITE, 48)
    fh = font("Anton.ttf", 74)
    hw = lg.width / S + 30 + tw(d, "TEST WEEK PB", fh, 3) + 100
    hx = (W - hw) / 2
    d.rounded_rectangle([P(hx), P(30), P(hx + hw), P(140)], radius=P(55), fill=INK)
    paste(im, lg, hx + 50, 61)
    text(d, hx + 50 + lg.width / S + 30, 85 + cap_h(fh) / 2, "TEST WEEK PB", fh, WHITE, track=3)
    cols = [(RED, WHITE), (ORANGE, INK), (YELLOW, INK)]
    fn = font("Anton.ttf", 126)
    fu = font("BCXB.ttf", 44)
    fl = font("BCXB.ttf", 40)
    for i, ((lift, n), (col, fg)) in enumerate(zip(LIFTS, cols)):
        x = M + i * (D + gap)
        top = 180
        d.ellipse([P(x), P(top), P(x + D), P(top + D)], fill=shade(col, 0.78))
        d.ellipse([P(x + 16), P(top + 16), P(x + D - 16), P(top + D - 16)], fill=col)
        d.ellipse([P(x + 40), P(top + 40), P(x + D - 40), P(top + D - 40)], outline=shade(col, 0.82), width=P(4))
        cx, cy = x + D / 2, top + D / 2
        text(d, cx, cy + cap_h(fn) / 2 - 14, n, fn, fg, anchor="ms")
        text(d, cx, cy + cap_h(fn) / 2 + 30, UNIT, fu, fg, anchor="ms", track=6)
        # name tag
        lw = tw(d, lift, fl, 5) + 56
        d.rounded_rectangle([P(cx - lw / 2), P(top + D + 22), P(cx + lw / 2), P(top + D + 86)], radius=P(32), fill=INK)
        text(d, cx, top + D + 54 + cap_h(fl) / 2, lift, fl, WHITE, anchor="ms", track=5)
    return finish(shadow(im, 12, 110), "05_plates.png")


# 6. RECEIPT --------------------------------------------------------------
def d6():
    W, H = 660, 1070
    im, d = canvas(W, H)
    z, top, bot = 22, 20, H - 20
    pts = [(20, top)]
    x = 20
    while x < W - 20:
        pts.append((x + z / 2, top + 14)); x += z; pts.append((min(x, W - 20), top))
    x = W - 20
    while x > 20:
        pts.append((x - z / 2, bot - 14)); x -= z; pts.append((max(x, 20), bot))
    d.polygon([(P(a), P(b)) for a, b in pts], fill=WHITE)
    M = 70
    lg = logo(INK, 54)
    paste(im, lg, W / 2 - lg.width / S / 2, 80)
    fh = font("Anton.ttf", 104)
    y = 170 + cap_h(fh)
    text(d, W / 2, y, "TEST WEEK", fh, INK, anchor="ms")
    fs = font("BCXB.ttf", 38)
    y += 58
    text(d, W / 2, y, "PB RECEIPT", fs, RED, anchor="ms", track=10)
    fsm = font("BCBold.ttf", 30)

    def dots(yy):
        xx = M
        while xx < W - M:
            d.ellipse([P(xx), P(yy - 2), P(xx + 4), P(yy + 2)], fill=(20, 20, 20, 120)); xx += 12

    y += 44
    dots(y)
    fl = font("BCXB.ttf", 44)
    fn = font("Anton.ttf", 70)
    fu = font("BCXB.ttf", 34)
    y += 30
    for lift, n in LIFTS:
        y += 86
        text(d, M, y, lift, fl, INK, track=3)
        num_unit(d, W - M, y, n, fn, fu, INK, INK, gap=6)
    y += 44
    dots(y)
    y += 30 + cap_h(font("Anton.ttf", 92))
    tot = str(sum(int(n) for _, n in LIFTS))
    text(d, M, y - 18, "TOTAL", fl, INK, track=3)
    num_unit(d, W - M, y, tot, font("Anton.ttf", 92), font("BCXB.ttf", 42), RED, RED, gap=8)
    y += 50
    # barcode
    bx = M + 40
    widths = [4, 2, 6, 2, 3, 8, 2, 4, 2, 6, 3, 2, 8, 4, 2, 3, 6, 2, 4, 8, 2, 3, 2, 6, 4, 2, 8, 3, 2, 4, 6, 2, 3, 2, 8, 4]
    i = 0
    while bx < W - M - 40:
        w = widths[i % len(widths)]
        if i % 2 == 0:
            d.rectangle([P(bx), P(y), P(bx + w), P(y + 80)], fill=INK)
        bx += w + 3; i += 1
    text(d, W / 2, y + 126, "RAISE THE BAR", fsm, (20, 20, 20, 170), anchor="ms", track=8)
    return finish(shadow(im, 12, 100), "06_receipt.png")


# 7. VARSITY --------------------------------------------------------------
def d7():
    W = 1000
    im, d = canvas(W, 1060)
    lg = logo(WHITE, 66)
    lgb = logo(BLACK, 66)
    for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3), (3, 3), (-3, 3)):
        paste(im, lgb, W / 2 - lg.width / S / 2 + dx, 40 + dy)
    paste(im, lg, W / 2 - lg.width / S / 2, 40)
    f = font("Anton.ttf", 320)
    y = 150 + cap_h(f)
    text(d, W / 2, y, "PB", f, BLACK, anchor="ms", stroke=26, stroke_fill=BLACK)
    text(d, W / 2, y, "PB", f, RED, anchor="ms", stroke=16, stroke_fill=RED)
    text(d, W / 2, y, "PB", f, WHITE, anchor="ms", stroke=6, stroke_fill=BLACK)
    ry, rh, rw = y + 36, 112, 600
    x0 = W / 2 - rw / 2
    tail = [(x0 - 90, ry + 22), (x0 + 10, ry + 22), (x0 + 10, ry + rh + 22), (x0 - 90, ry + rh + 22), (x0 - 50, ry + 22 + rh / 2)]
    d.polygon([(P(a), P(b)) for a, b in tail], fill=DARKRED, outline=BLACK, width=P(5))
    d.polygon([(P(W - a), P(b)) for a, b in tail], fill=DARKRED, outline=BLACK, width=P(5))
    d.rectangle([P(x0), P(ry), P(x0 + rw), P(ry + rh)], fill=RED, outline=BLACK, width=P(6))
    fc = font("Anton.ttf", 80)
    text(d, W / 2, ry + rh / 2 + cap_h(fc) / 2, "TEST WEEK", fc, WHITE, anchor="ms", track=12)
    cy = ry + rh + 60
    cw, ch, g = 270, 210, 24
    fn = font("Anton.ttf", 104)
    fu = font("BCXB.ttf", 36)
    fl = font("BCXB.ttf", 36)
    for i, (lift, n) in enumerate(LIFTS):
        cx0 = W / 2 - (3 * cw + 2 * g) / 2 + i * (cw + g)
        d.rounded_rectangle([P(cx0), P(cy), P(cx0 + cw), P(cy + ch)], radius=P(20), fill=INK, outline=BLACK, width=P(5))
        num_unit(d, cx0 + cw / 2, cy + 40 + cap_h(fn), n, fn, fu, WHITE, RED, anchor="m", gap=6)
        text(d, cx0 + cw / 2, cy + ch - 34, lift, fl, MUTED, anchor="ms", track=5)
    return finish(shadow(im, 12, 120), "07_varsity.png")


# 8. SLASH ----------------------------------------------------------------
def d8():
    im, d = canvas(1200, 900)
    sk = 60

    def para(x, y, w, h, fill):
        d.polygon([(P(x + sk), P(y)), (P(x + w + sk), P(y)), (P(x + w), P(y + h)), (P(x), P(y + h))], fill=fill)

    fh = font("BCBlkI.ttf", 110)
    lg = logo(WHITE, 60)
    hw = tw(d, "TEST WEEK PB", fh) + lg.width / S + 150
    para(100, 40, hw, 150, RED)
    paste(im, lg, 100 + 70, 40 + 75 - 30)
    text(d, 100 + 70 + lg.width / S + 34, 40 + 75 + cap_h(fh) / 2, "TEST WEEK PB", fh, WHITE)
    fl = font("BCBlkI.ttf", 96)
    fn = font("BCBlkI.ttf", 120)
    fu = font("BCBlkI.ttf", 60)
    rw = 820
    for i, (lift, n) in enumerate(LIFTS):
        y = 210 + i * 150
        x = 120 - i * 25
        para(x, y, rw, 130, INK)
        text(d, x + 60, y + 65 + cap_h(fl) / 2, lift, fl, WHITE)
        num_unit(d, x + rw - 10, y + 65 + cap_h(fn) / 2, n, fn, fu, WHITE, RED, gap=6)
    return finish(shadow(im, 12, 110), "08_slash.png")


# 9. LOADED BAR -----------------------------------------------------------
def d9():
    W, H = 1000, 760
    im, d = canvas(W, H)
    d.rounded_rectangle([0, 0, P(W), P(H)], radius=P(30), fill=PANEL)
    M = 70
    lg = logo(WHITE, 50)
    paste(im, lg, M, 60)
    fs = font("BCXB.ttf", 34)
    text(d, W - M, 85 + cap_h(fs) / 2, "RAISE THE BAR", fs, MUTED, anchor="rs", track=8)
    fh = font("Anton.ttf", 120)
    y = 150 + cap_h(fh)
    text(d, W / 2, y, "TEST WEEK PB", fh, WHITE, anchor="ms", track=3)
    # barbell
    by = y + 120
    d.rounded_rectangle([P(M + 10), P(by - 7), P(W - M - 10), P(by + 7)], radius=P(7), fill=(190, 190, 190, 255))
    plates = [(RED, 170, 34), (ORANGE, 140, 28), (YELLOW, 110, 24)]
    for side in (0, 1):
        x = 230
        for col, ph, pw in plates:
            px = x if side == 0 else W - x - pw
            d.rounded_rectangle([P(px), P(by - ph / 2), P(px + pw), P(by + ph / 2)], radius=P(8), fill=col)
            x -= pw + 6
        cx = 272 if side == 0 else W - 272 - 18
        d.rounded_rectangle([P(cx), P(by - 30), P(cx + 18), P(by + 30)], radius=P(4), fill=(220, 220, 220, 255))
    # columns
    cy = by + 120
    colw = (W - 2 * M) / 3
    fn = font("Anton.ttf", 112)
    fu = font("BCXB.ttf", 40)
    fl = font("BCXB.ttf", 40)
    for i, (lift, n) in enumerate(LIFTS):
        cx = M + colw * i + colw / 2
        num_unit(d, cx, cy + cap_h(fn), n, fn, fu, WHITE, RED, anchor="m", gap=6)
        text(d, cx, cy + cap_h(fn) + 62, lift, fl, MUTED, anchor="ms", track=5)
        if i:
            x = M + colw * i
            d.rectangle([P(x - 1), P(cy - 6), P(x + 1), P(cy + cap_h(fn) + 66)], fill=(255, 255, 255, 50))
    return finish(shadow(im, 10, 70), "09_loaded_bar.png")


# 10. STACK ---------------------------------------------------------------
def d10():
    im, d = canvas(1000, 1200)
    M = 40
    fh = font("Anton.ttf", 76)
    lg = logo(INK, 52)
    bw = 40 + lg.width / S + 34 + tw(d, "TEST WEEK PB", fh, 4) + 40
    d.rectangle([P(M), P(30), P(M + bw), P(150)], fill=WHITE)
    paste(im, lg, M + 40, 64)
    text(d, M + 40 + lg.width / S + 34, 90 + cap_h(fh) / 2, "TEST WEEK PB", fh, INK, track=4)
    fn = font("Anton.ttf", 250)
    fu = font("Anton.ttf", 90)
    fl = font("BCXB.ttf", 40)
    y = 180
    for lift, n in LIFTS:
        lw = tw(d, lift, fl, 6) + 36
        d.rectangle([P(M), P(y), P(M + lw), P(y + 58)], fill=RED)
        text(d, M + 18, y + 29 + cap_h(fl) / 2, lift, fl, WHITE, track=6)
        base = y + 70 + cap_h(fn)
        text(d, M - 6, base, n, fn, WHITE)
        text(d, M - 6 + tw(d, n, fn) + 14, base, UNIT, fu, WHITE)
        y = base + 40
    return finish(shadow(im, 14, 140), "10_stack.png")


DESIGNS = [
    (d1, "SCOREBOARD"), (d2, "THE MEDAL"), (d3, "PODIUM"), (d4, "TAPE"), (d5, "PLATES"),
    (d6, "RECEIPT"), (d7, "VARSITY"), (d8, "SLASH"), (d9, "LOADED BAR"), (d10, "STACK"),
]


def contact(ims):
    W = 1080
    M, G = 40, 24
    cw = (W - 2 * M - G) / 2
    chh = 440
    rows = 5
    H = 230 + rows * chh + (rows - 1) * G + 110
    sheet = Image.new("RGBA", (int(W * S), int(H * S)), (13, 13, 13, 255))
    d = ImageDraw.Draw(sheet)
    lg = logo(WHITE, 48)
    paste(sheet, lg, M, 54)
    d.rectangle([P(M + lg.width / S + 24), P(77), P(W - M), P(79)], fill=WHITE)
    fh = font("Anton.ttf", 78)
    text(d, M, 120 + cap_h(fh), "PICK YOUR TEST WEEK STICKER", fh, WHITE)
    fnum = font("Anton.ttf", 40)
    fname = font("Anton.ttf", 40)
    for i, (im, (_, name)) in enumerate(zip(ims, DESIGNS)):
        r, c = divmod(i, 2)
        x = M + c * (cw + G)
        y = 230 + r * (chh + G)
        d.rounded_rectangle([P(x), P(y), P(x + cw), P(y + chh)], radius=P(22), fill=(128, 138, 150, 255))
        bx, by, bw2, bh2 = x + 24, y + 84, cw - 48, chh - 160
        sc = min(bw2 / im.width, bh2 / im.height)
        sm = im.resize((max(1, int(im.width * sc * S)), max(1, int(im.height * sc * S))), Image.LANCZOS)
        sheet.alpha_composite(sm, (P(bx + (bw2 - im.width * sc) / 2), P(by + (bh2 - im.height * sc) / 2)))
        d.ellipse([P(x + 16), P(y + 16), P(x + 76), P(y + 76)], fill=RED)
        text(d, x + 46, y + 46 + cap_h(fnum) / 2, str(i + 1), fnum, WHITE, anchor="ms")
        text(d, x + 24, y + chh - 26, name, fname, WHITE)
    fs = font("BCXB.ttf", 30)
    text(d, W / 2, H - 50, "NUMBERS ARE SAMPLES. EVERY DESIGN FILLS IN EACH MEMBER'S OWN PBS.", fs, WHITE, anchor="ms", track=1)
    sheet = sheet.resize((W, int(H)), Image.LANCZOS)
    sheet.save(os.path.join(OUT, "00_contact_sheet.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[2:] if len(sys.argv) > 2 else None
    ims = []
    for i, (fn, name) in enumerate(DESIGNS, 1):
        if only and str(i) not in only:
            continue
        im = fn()
        ims.append(im)
        print(i, name, im.size)
    if not only:
        contact(ims)
