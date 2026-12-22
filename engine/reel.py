"""뉴픽분양 릴스 렌더러 (JSON 스펙 → 1080x1920 mp4)
사용: python3 engine/reel.py specs/xxx.json out_dir
"""
import sys, os, subprocess, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FD = '/usr/share/fonts/opentype/noto/'
_fc = {}
def F(w, s):
    k = (w, s)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FD + {'k': 'NotoSansCJK-Black.ttc', 'b': 'NotoSansCJK-Bold.ttc', 'm': 'NotoSansCJK-Medium.ttc', 'r': 'NotoSansCJK-Regular.ttc'}[w], s, index=1)
    return _fc[k]

RED, ORG, YEL, WHITE = (240, 58, 72), (255, 138, 52), (255, 214, 64), (255, 255, 255)
SUB = (170, 170, 184)

# ---------- easing ----------
def clamp(x): return min(max(x, 0.0), 1.0)
def out_cubic(x): x = clamp(x); return 1 - (1 - x) ** 3
def out_back(x, s=1.7):
    x = clamp(x); x -= 1; return x * x * ((s + 1) * x + s) + 1
def in_cubic(x): x = clamp(x); return x ** 3

# ---------- background ----------
rng = np.random.default_rng(7)
yy = np.linspace(0, 1, H)[:, None, None]
BASE = (np.array([18, 18, 24]) * (1 - yy) + np.array([28, 16, 20]) * yy) * np.ones((1, W, 1))
GRAIN = rng.normal(0, 5, (H, W, 1))
def blob(size, color):
    b = Image.new('RGBA', (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
    d.ellipse((size * .2, size * .2, size * .8, size * .8), fill=color + (150,))
    return b.filter(ImageFilter.GaussianBlur(size * .12))
B1, B2 = blob(900, RED), blob(800, ORG)
GRID = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(GRID)
for x in range(0, W, 90): gd.line((x, 0, x, H), fill=(255, 255, 255, 9))
for y in range(0, H, 90): gd.line((0, y, W, y), fill=(255, 255, 255, 9))
BG0 = Image.fromarray(np.clip(BASE + GRAIN, 0, 255).astype(np.uint8)).convert('RGBA')

def background(T):
    im = BG0.copy()
    x1 = int(-250 + 120 * math.sin(T * 0.35)); y1 = int(-150 + 100 * math.cos(T * 0.3))
    x2 = int(500 + 140 * math.cos(T * 0.28)); y2 = int(1150 + 120 * math.sin(T * 0.33))
    im.alpha_composite(B1, (x1, y1)); im.alpha_composite(B2, (x2, y2))
    im.alpha_composite(GRID)
    return im

# ---------- drawing helpers ----------
def grad_img(w, h, c1=RED, c2=ORG, horiz=True):
    t = np.linspace(0, 1, w if horiz else h)
    arr = (np.array(c1)[None] * (1 - t[:, None]) + np.array(c2)[None] * t[:, None]).astype(np.uint8)
    arr = np.repeat(arr[None], h, 0) if horiz else np.repeat(arr[:, None], w, 1)
    return Image.fromarray(arr).convert('RGBA')

def grad_text(im, xy, s, font, c1=RED, c2=YEL, alpha=1.0, anchor='la'):
    d0 = ImageDraw.Draw(im); bb = [int(v) for v in d0.textbbox(xy, s, font=font, anchor=anchor)]
    w, h = bb[2] - bb[0] + 4, bb[3] - bb[1] + 4
    mask = Image.new('L', (w, h), 0); ImageDraw.Draw(mask).text((xy[0] - bb[0], xy[1] - bb[1]), s, font=font, fill=int(255 * alpha), anchor=anchor)
    g = grad_img(w, h, c1, c2); g.putalpha(mask); im.alpha_composite(g, (bb[0], bb[1]))

def text(im, xy, s, font, fill=WHITE, alpha=1.0, anchor='la'):
    L = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(L).text(xy, s, font=font, fill=fill + (int(255 * alpha),), anchor=anchor)
    im.alpha_composite(L)

def rrect(im, box, r, fill, outline=None, width=2):
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width); im.alpha_composite(L)

def shadow(im, box, r, a=110, blur=24, dy=14):
    x0, y0, x1, y1 = [int(v) for v in box]; pad = blur * 3
    S = Image.new('RGBA', (x1 - x0 + pad * 2, y1 - y0 + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(S).rounded_rectangle((pad, pad, pad + x1 - x0, pad + y1 - y0), r, fill=(0, 0, 0, a))
    S = S.filter(ImageFilter.GaussianBlur(blur)); im.alpha_composite(S, (x0 - pad, y0 - pad + dy))

def sprite(w, h, draw_fn):
    S = Image.new('RGBA', (w, h), (0, 0, 0, 0)); draw_fn(S); return S

def place(im, spr, cx, cy, scale=1.0, alpha=1.0, rot=0):
    s = spr
    if rot: s = s.rotate(rot, resample=Image.BICUBIC, expand=True)
    if abs(scale - 1) > 1e-3:
        if scale <= 0.01: return
        s = s.resize((max(1, int(s.width * scale)), max(1, int(s.height * scale))), Image.BICUBIC)
    if alpha < 1: s = s.copy(); s.putalpha(s.getchannel('A').point(lambda v: int(v * alpha)))
    im.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2))) if (cx - s.width / 2 >= -W and cy - s.height / 2 >= -H) else None

def safe_place(im, spr, x, y, alpha=1.0):
    """top-left placement with clipping"""
    if alpha < 1: spr = spr.copy(); spr.putalpha(spr.getchannel('A').point(lambda v: int(v * alpha)))
    x, y = int(x), int(y)
    sx0, sy0 = max(0, -x), max(0, -y)
    if sx0 >= spr.width or sy0 >= spr.height or x >= W or y >= H: return
    im.alpha_composite(spr.crop((sx0, sy0, spr.width, spr.height)), (x + sx0, y + sy0))

# ---------- shared chrome ----------
def brand_chip():
    def d(S):
        rrect(S, (0, 0, 300, 76), 38, (255, 255, 255, 26), outline=(255, 255, 255, 60))
        dd = ImageDraw.Draw(S); dd.ellipse((14, 12, 66, 64), fill=RED + (255,))
        text(S, (40, 38), 'N', F('k', 32), YEL, anchor='mm')
        text(S, (84, 38), '뉴픽분양', F('k', 34), WHITE, anchor='lm')
    return sprite(300, 76, d)
CHIP = brand_chip()

def chrome(im, idx, p, show_chip=True):
    """brand chip + story-style progress bar (idx scene, p progress in scene)"""
    if show_chip: safe_place(im, CHIP, 60, 210)
    n = len(SCENES); gap = 10; w = (W - 120 - gap * (n - 1)) / n
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i in range(n):
        x0 = 60 + i * (w + gap); fill = 1 if i < idx else (p if i == idx else 0)
        d.rounded_rectangle((x0, 170, x0 + w, 178), 4, fill=(255, 255, 255, 50))
        if fill > 0: d.rounded_rectangle((x0, 170, x0 + w * fill, 178), 4, fill=(255, 255, 255, 230))
    im.alpha_composite(L)

# wipe panel (slanted gradient bar)
WIPE = grad_img(W + 900, H, RED, ORG)
_WM = Image.new('L', WIPE.size, 0)
ImageDraw.Draw(_WM).polygon([(450, 0), (W + 900, 0), (W + 450, H), (0, H)], fill=255)
WIPE_P = WIPE.copy(); WIPE_P.putalpha(_WM)
def wipe(im, x, label=None):
    """x: 0 -> panel fully covering. label: (kicker, title) 다음 장면 소제목"""
    safe_place(im, WIPE_P, x - 450, 0)
    if label and -W < x < W:
        kicker, title = label
        cx = x + W / 2
        if kicker:
            kw = F('k', 46).getlength(kicker) + 64
            rrect(im, (cx - kw / 2, H / 2 - 190, cx + kw / 2, H / 2 - 112), 39, (255, 255, 255, 255))
            text(im, (cx, H / 2 - 151), kicker, F('k', 46), RED, anchor='mm')
        fs = 130
        while F('k', fs).getlength(title) > W - 140 and fs > 70: fs -= 6
        text(im, (cx, H / 2 + 10), title, F('k', fs), WHITE, anchor='mm')

# ---------- scenes ----------
def header(im, t, tag, title, count=None):
    a = out_cubic(t / 0.45); dx = (1 - a) * -60
    rrect(im, (60 + dx, 330, 60 + dx + F('k', 40).getlength(tag) + 60, 400), 35, RED + (int(255 * a),))
    text(im, (90 + dx, 365), tag, F('k', 40), WHITE, a, anchor='lm')
    b = out_cubic((t - 0.1) / 0.5); dy = (1 - b) * 50
    text(im, (56, 430 + dy), title, F('k', 96), WHITE, b)
    if count:
        tw = F('k', 96).getlength(title)
        grad_text(im, (56 + tw + 24, 430 + dy), count, F('k', 96), RED, YEL, b)

def make_card(i, name, sub, label, date, note=None, h=230):
    w = W - 120
    def d(S):
        rrect(S, (0, 0, w, h), 36, (255, 255, 255, 22), outline=(255, 255, 255, 45))
        # index
        cp = h < 220
        text(S, (44, 26 if cp else 54), f'{i:02d}', F('k', 34), ORG)
        text(S, (44, 62 if cp else 98), name, F('k', 48 if len(name) < 16 else 42), WHITE)
        text(S, (44, 136 if cp else (166 if note else 172)), sub, F('m', 34), SUB)
        if note:
            rrect(S, (44, 218, 44 + F('b', 28).getlength(note) + 36, 262), 22, (255, 214, 64, 40))
            text(S, (62, 240), note, F('b', 28), YEL, anchor='lm')
        # date box
        bx, bw, bh = w - 200, 168, 150
        by = (h - bh) // 2
        g = grad_img(bw, bh, RED, ORG, horiz=False); mk = Image.new('L', (bw, bh), 0)
        ImageDraw.Draw(mk).rounded_rectangle((0, 0, bw, bh), 28, fill=255); g.putalpha(mk); S.alpha_composite(g, (bx, by))
        text(S, (bx + bw / 2, by + 40), label, F('b', 28), (255, 235, 225), anchor='mm')
        text(S, (bx + bw / 2, by + 98), date, F('k', 50 if len(date) <= 5 else 38), WHITE, anchor='mm')
    return sprite(w, h, d)

def list_scene(tag, title, count, rows, h=230, gap=30, y0=580):
    cards = [make_card(i + 1, *r, h=(h + 50 if len(r) > 4 else h)) for i, r in enumerate(rows)]
    starts = [0.35 + 0.22 * i for i in range(len(cards))]
    def fn(t, im):
        header(im, t, tag, title, count)
        y = y0
        for c, s in zip(cards, starts):
            a = clamp((t - s) / 0.5); e = out_back(a, 1.2)
            x = 60 + (1 - e) * 700
            if a > 0:
                shadow(im, (x, y, x + c.width, y + c.height), 36, a=int(120 * a))
                safe_place(im, c, x, y, alpha=min(1, a * 2))
            y += c.height + gap
    fn.pops = starts
    return fn


def hook_scene(chip, line1, big, line2, line3=None, sticker=None, count_to=None):
    def fn(t, im):
        a = out_back(t / 0.45, 2.0)
        cw = int(F('b', 38).getlength(chip) + 80)
        s = sprite(cw, 90, lambda S: (rrect(S, (0, 0, cw, 90), 45, (255, 255, 255, 30), outline=(255, 255, 255, 80)),
                                      text(S, (cw / 2, 45), chip, F('b', 38), WHITE, anchor='mm')))
        place(im, s, W / 2, 560, scale=max(0.01, a), alpha=clamp(t / 0.2))
        b = out_cubic((t - 0.15) / 0.5)
        fs = 130 if len(line1) <= 7 else 104
        text(im, (W / 2, 720 + (1 - b) * 60), line1, F('k', fs), WHITE, b, anchor='mm')
        if t > 0.35:
            sc = out_back((t - 0.35) / 0.5, 2.2)
            txt = big
            if count_to is not None:
                c = clamp((t - 0.35) / 0.7); v = count_to * out_cubic(c)
                dec = len(repr(count_to).split('.')[1]) if isinstance(count_to, float) else 0
                txt = big.replace('{n}', (f'{v:.{dec}f}' if dec else f'{int(round(v)):,}'))
            bs = 280 if len(txt) <= 4 else (220 if len(txt) <= 6 else 170)
            num = sprite(1060, 340, lambda S: grad_text(S, (530, 170), txt, F('k', bs), RED, YEL, anchor='mm'))
            place(im, num, W / 2, 940, scale=max(0.01, sc))
        d = out_cubic((t - 0.9) / 0.5)
        text(im, (W / 2, 1160 + (1 - d) * 40), line2, F('k', 76 if len(line2) <= 10 else 62), WHITE, d, anchor='mm')
        if line3:
            e = out_cubic((t - 1.15) / 0.5)
            text(im, (W / 2, 1265), line3, F('m', 44), SUB, e, anchor='mm')
        if sticker and t > 1.4:
            k = out_back((t - 1.4) / 0.4, 2.5)
            sw = int(F('k', 50).getlength(sticker) + 70)
            st = sprite(sw, 110, lambda S: (rrect(S, (0, 0, sw, 110), 24, YEL + (255,)),
                                            text(S, (sw / 2, 55), sticker, F('k', 50), (30, 20, 20), anchor='mm')))
            place(im, st, 800, 430, scale=max(0.01, k), rot=8)
    fn.pops = [0.0, 0.35] + ([1.4] if sticker else [])
    return fn

def alert_scene(badge, title1, title2, chips, box_title, box_sub):
    def fn(t, im):
        a = out_back(t / 0.4, 2.2)
        bw = int(F('k', 44).getlength(badge) + 70)
        bd = sprite(bw, 86, lambda S: (rrect(S, (0, 0, bw, 86), 43, YEL + (255,)),
                                       text(S, (bw / 2, 43), badge, F('k', 44), (30, 20, 20), anchor='mm')))
        place(im, bd, 60 + bw / 2, 372, scale=max(0.01, a))
        b = out_cubic((t - 0.1) / 0.5)
        text(im, (56, 450 + (1 - b) * 50), title1, F('k', 120 if len(title1) <= 8 else 96), WHITE, b)
        grad_text(im, (56, 590 + (1 - b) * 50), title2, F('k', 104 if len(title2) <= 8 else 84), RED, YEL, b)
        for i, n in enumerate(chips):
            s = 0.45 + 0.09 * i
            if t < s: continue
            k = out_back((t - s) / 0.35, 1.8)
            col, row = i % 2, i // 2
            cx, cy = 60 + 235 + col * 490, 820 + row * 116
            chip = sprite(470, 96, lambda S, n=n: (rrect(S, (0, 0, 470, 96), 30, (255, 255, 255, 26), outline=(255, 255, 255, 60)),
                                                  text(S, (235, 48), n, F('b', 38 if len(n) <= 10 else 32), WHITE, anchor='mm')))
            place(im, chip, cx, cy, scale=max(0.01, k))
        if t > 1.15:
            c = out_cubic((t - 1.15) / 0.5)
            y = 820 + ((len(chips) + 1) // 2) * 116 + 30 + (1 - c) * 60
            shadow(im, (60, y, W - 60, y + 260), 36, a=int(140 * c))
            rrect(im, (60, y, W - 60, y + 260), 36, (255, 255, 255, int(245 * c)))
            text(im, (W / 2, y + 90), box_title, F('k', 60 if len(box_title) <= 14 else 50), RED, c, anchor='mm')
            text(im, (W / 2, y + 180), box_sub, F('m', 40 if len(box_sub) <= 20 else 34), (60, 60, 70), c, anchor='mm')
    fn.pops = [0.0] + [0.45 + 0.09 * i for i in range(len(chips))] + [1.15]
    return fn

def cta_scene(line1='매주 월요일', line2='청약 일정 업데이트', button='팔로우  @newpickbunyang', notes=None):
    notes = notes if notes is not None else ['※ 일정은 변경될 수 있어요', '신청 전 입주자모집공고를 꼭 확인하세요']
    def fn(t, im):
        a = out_cubic(t / 0.5)
        text(im, (W / 2, 640 + (1 - a) * 50), line1, F('k', 130 if len(line1) <= 6 else 100), WHITE, a, anchor='mm')
        b = out_cubic((t - 0.15) / 0.5)
        grad_text(im, (W / 2, 800 + (1 - b) * 50), line2, F('k', 100 if len(line2) <= 9 else 80), RED, YEL, b, anchor='mm')
        if t > 0.5:
            c = out_back((t - 0.5) / 0.45, 2.0); pulse = 1 + 0.03 * math.sin(max(0, t - 1.0) * 7)
            btn = sprite(720, 130, lambda S: (S.alpha_composite(grad_img(720, 130, RED, ORG)),
                                              text(S, (360, 65), button, F('k', 50), WHITE, anchor='mm')))
            m = Image.new('L', (720, 130), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 720, 130), 65, fill=255); btn.putalpha(m)
            place(im, btn, W / 2, 1010, scale=max(0.01, c * pulse))
        d = out_cubic((t - 0.9) / 0.5)
        for i, n in enumerate(notes):
            text(im, (W / 2, 1170 + 52 * i), n, F('m', 36), SUB, d, anchor='mm')
    fn.pops = [0.5]
    return fn

def label_of(s):
    """전환 패널 문구. 장면 제목을 반복하지 말고 궁금증을 주는 문구를 spec의 "label": ["PART 1", "가장 뜨거웠던 곳은?"]로 넣는다."""
    if s.get('label'): return tuple(s['label']) if isinstance(s['label'], list) else (None, s['label'])
    t = s['type']
    if t == 'list': return (None, f"{s.get('tag', '')}에선 무슨 일이?".strip())
    if t == 'alert': return (None, '잠깐, 이건 꼭 알고 가세요')
    if t == 'cta': return (s.get('line1', '매주 월요일'), s.get('line2', '청약 일정 업데이트'))
    return (None, '')


# ---------- 표지(카드뉴스 첫 장 스타일) ----------
COVER_BG = grad_img(W, H, ORG, RED, horiz=False)
def cover_scene(chip, lines, pill=None, sub=None, footer_right='끝까지 보세요 →'):
    """첫 화면: 주황→빨강 배경, 큰 흰 글씨(마지막 줄 노랑), 날짜 알약. t=0부터 다 보여서 첫 프레임·커버로 쓴다."""
    def fn(t, im):
        im.alpha_composite(COVER_BG)
        # 칩
        cw = F('k', 50).getlength(chip) + 72
        rrect(im, (70, 470, 70 + cw, 560), 45, (255, 255, 255, 255))
        text(im, (106, 515), chip, F('k', 50), RED, anchor='lm')
        # 큰 제목
        fs = 150
        while max(F('k', fs).getlength(l) for l in lines) > W - 140 and fs > 90: fs -= 6
        y = 610
        for i, l in enumerate(lines):
            text(im, (66, y), l, F('k', fs), YEL if i == len(lines) - 1 else WHITE)
            y += int(fs * 1.22)
        y += 30
        if pill:
            pw = F('k', 64).getlength(pill) + 90
            pulse = 1 + 0.025 * math.sin(t * 5)
            pill_s = sprite(int(pw), 120, lambda S: (rrect(S, (0, 0, int(pw), 120), 60, (255, 255, 255, 255)),
                                                     text(S, (pw / 2, 60), pill, F('k', 64), RED, anchor='mm')))
            place(im, pill_s, 70 + pw / 2, y + 60, scale=pulse)
            y += 160
        if sub:
            text(im, (72, y + 10), sub, F('m', 48), (255, 236, 228))
        text(im, (72, 1600), 'newpick 분양', F('k', 44), WHITE)
        text(im, (W - 72, 1600), footer_right, F('k', 44), WHITE, anchor='ra')
    fn.pops = []
    fn.is_cover = True
    return fn


# ---------- 짧은 릴스용 (2026-12-22): 첫 프레임부터 보이는 한 문장 + 끝 화면 ----------
def _fit(lines, maxw, start=170, minimum=96):
    fs = start
    while max(F('k', fs).getlength(l) for l in lines) > maxw and fs > minimum: fs -= 6
    return fs

def punch_scene(lines, kicker=None):
    """0초부터 다 보이는 큰 한 문장. 살짝 튀는 움직임으로 시선을 잡는다."""
    fs = _fit(lines, W - 190)
    lh = int(fs * 1.2); total = lh * len(lines)
    def fn(t, im):
        im.alpha_composite(COVER_BG)
        def d(S):
            y = (S.height - total) // 2
            for i, l in enumerate(lines):
                text(S, (W / 2, y + lh // 2), l, F('k', fs), YEL if i == len(lines) - 1 else WHITE, anchor='mm')
                y += lh
        spr = sprite(W, total + 40, d)
        sc = 1 + 0.07 * math.exp(-max(t, 0) * 5) * math.cos(max(t, 0) * 16) + 0.015 * t
        place(im, spr, W / 2, 900, scale=sc)
        if kicker:
            kw = F('k', 48).getlength(kicker) + 70
            rrect(im, (W / 2 - kw / 2, 900 - total / 2 - 140, W / 2 + kw / 2, 900 - total / 2 - 54), 43, (255, 255, 255, 255))
            text(im, (W / 2, 900 - total / 2 - 97), kicker, F('k', 48), RED, anchor='mm')
    fn.pops = [0.0]; fn.is_cover = True
    return fn

def end_scene(line1, line2, follow='@newpickbunyang 팔로우'):
    """끝 화면: 첫 화면과 같은 배경이라 다시 재생될 때 자연스럽게 이어진다."""
    fs = _fit([line1, line2], W - 140, 150, 90)
    def fn(t, im):
        im.alpha_composite(COVER_BG)
        a = out_back(t / 0.3, 1.6)
        def d(S):
            text(S, (W / 2, 110), line1, F('k', fs), WHITE, anchor='mm')
            text(S, (W / 2, 110 + int(fs * 1.25)), line2, F('k', fs), YEL, anchor='mm')
        place(im, sprite(W, 420, d), W / 2, 860, scale=max(0.01, 0.9 + 0.1 * a))
        rrect(im, (W / 2 - 330, 1120, W / 2 + 330, 1230), 55, (255, 255, 255, 255))
        text(im, (W / 2, 1175), follow, F('k', 46), RED, anchor='mm')
    fn.pops = [0.0]; fn.is_cover = True
    return fn

def build(spec):
    """spec: {"scenes":[{"type":"hook"|"list"|"alert"|"cta", "dur":4.0, ...}]}"""
    out = []
    for i, s in enumerate(spec['scenes']):
        s = dict(s); typ = s.pop('type'); dur = s.pop('dur', 4.2); s.pop('label', None)
        if typ == 'hook': fn = hook_scene(**s)
        elif typ == 'cover': fn = cover_scene(**s)
        elif typ == 'punch': fn = punch_scene(**s)
        elif typ == 'end': fn = end_scene(**s)
        elif typ == 'list':
            rows = [tuple(r) for r in s.pop('rows')]; fn = list_scene(s['tag'], s['title'], s.get('count'), rows, h=s.get('h', 230), gap=s.get('gap', 30))
        elif typ == 'alert': fn = alert_scene(**s)
        elif typ == 'cta': fn = cta_scene(**s)
        else: raise ValueError(typ)
        out.append((f's{i + 1}', fn, dur))
    return out

SCENES = []
LABELS = []
FAST = False   # 짧은 릴스: 전환 패널 없음, 애니메이션 1.8배 빠르게
WIPE_IN = []   # i번째 장면 앞에 전환 패널을 쓸지 (마지막 cta 앞은 생략)
MOVE, HOLD = 0.38, 0.30          # 패널 이동 시간, 소제목 정지 시간
TIN = TOUT = MOVE + HOLD
LEAD = MOVE + HOLD * 0.5           # 다음 장면 애니메이션은 패널이 걷힐 때 시작

def frame(idx, t, T):
    name, fn, dur = SCENES[idx]
    im = background(T)
    content = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    fn((t - (LEAD if WIPE_IN[idx] else 0)) * (1.8 if FAST and not getattr(fn, 'is_cover', False) else 1), content)
    z = 1 if getattr(fn, 'is_cover', False) else 1 + 0.025 * (t / dur)
    if z > 1.001:
        cw, ch = int(W * z), int(H * z)
        content = content.resize((cw, ch), Image.BILINEAR).crop(((cw - W) // 2, (ch - H) // 2, (cw - W) // 2 + W, (ch - H) // 2 + H))
    im.alpha_composite(content)
    if not (FAST and getattr(fn, 'is_cover', False)): chrome(im, idx, t / dur, show_chip=not getattr(fn, 'is_cover', False))
    if WIPE_IN[idx] and t < TIN:
        x = 0 if t < HOLD else int(-(W + 900) * in_cubic((t - HOLD) / MOVE) ** 0.6)
        wipe(im, x, LABELS[idx])
    if idx < len(SCENES) - 1 and WIPE_IN[idx + 1] and t > dur - TOUT:
        u = t - (dur - TOUT)
        x = int((W + 900) * (1 - out_cubic(u / MOVE))) if u < MOVE else 0
        wipe(im, x, LABELS[idx + 1])
    return im.convert('RGB')

def render(args):
    idx, outdir = args
    name, fn, dur = SCENES[idx]; T0 = sum(s[2] for s in SCENES[:idx])
    out, tmp = f'{outdir}/{name}.mp4', f'{outdir}/{name}.tmp.mp4'
    pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for i in range(int(round(dur * FPS))):
        t = i / FPS; pr.stdin.write(frame(idx, t, T0 + t).tobytes())
    pr.stdin.close()
    if pr.wait() == 0: os.replace(tmp, out)
    else: sys.exit('fail ' + name)

def events():
    ev, T = [], 0
    for i, (n, fn, d) in enumerate(SCENES):
        for p in getattr(fn, 'pops', []): ev.append((T + (p / 1.8 if FAST and not getattr(fn, 'is_cover', False) else p) + (LEAD if WIPE_IN[i] else 0), 'pop'))
        if FAST and i > 0: ev.append((T + 0.02, 'whoosh'))
        if i < len(SCENES) - 1 and WIPE_IN[i + 1]: ev.append((T + d - TOUT, 'whoosh'))
        T += d
    return ev, T

def _init(spec):
    global SCENES, LABELS, WIPE_IN, FAST
    SCENES = build(spec); LABELS = [label_of(x) for x in spec['scenes']]
    n = len(spec['scenes'])
    FAST = bool(spec.get('fast'))
    WIPE_IN = [False] * n if FAST else [i > 0 and not (i == n - 1 and spec['scenes'][i]['type'] == 'cta') for i in range(n)]

if __name__ == '__main__':
    import json
    from concurrent.futures import ProcessPoolExecutor
    spec_path, outdir = sys.argv[1], sys.argv[2]
    mode = sys.argv[3] if len(sys.argv) > 3 else 'render'
    spec = json.load(open(spec_path, encoding='utf-8'))
    os.makedirs(outdir, exist_ok=True); _init(spec)
    if mode == 'cover':
        frame(0, 0.0, 0).save(f'{outdir}/cover.jpg', quality=92); print(f'{outdir}/cover.jpg')
    elif mode == 'preview':  # one still per scene at t=2.6s + contact sheet
        ims = []
        for i in range(len(SCENES)):
            p = f'{outdir}/prev_{i + 1}.jpg'; frame(i, min(2.6, SCENES[i][2] - 0.4), 5).save(p, quality=88); ims.append(Image.open(p).resize((360, 640)))
        c = Image.new('RGB', (370 * len(ims), 640), 'white')
        for i, m in enumerate(ims): c.paste(m, (i * 370, 0))
        c.save(f'{outdir}/contact.jpg', quality=85); print(f'{outdir}/contact.jpg')
    else:
        with ProcessPoolExecutor(min(6, os.cpu_count() or 2), initializer=_init, initargs=(spec,)) as ex:
            list(ex.map(render, [(i, outdir) for i in range(len(SCENES))]))
        ev, dur = events()
        here = os.path.dirname(os.path.abspath(__file__))
        subprocess.check_call([sys.executable, f'{here}/music.py', json.dumps([ev, dur]), f'{outdir}/music.wav'])
        with open(f'{outdir}/list.txt', 'w') as f:
            for n, _, _ in SCENES: f.write(f"file '{n}.mp4'\n")
        final = spec.get('output', 'reel.mp4')
        subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-i', f'{outdir}/list.txt', '-c', 'copy', f'{outdir}/video.mp4'])
        subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{outdir}/video.mp4', '-i', f'{outdir}/music.wav', '-map', '0:v', '-map', '1:a',
                               '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', f'{outdir}/{final}'])
        print(f'{outdir}/{final}')
