"""뉴픽분양 카드뉴스 렌더러 (JSON 스펙 → 1080x1350 JPG 여러 장)
사용: python3 engine/carousel.py specs/xxx.json out_dir
슬라이드 종류: cover / items / table / steps / example / cta
"""
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1350
FD = '/usr/share/fonts/opentype/noto/'
_fc = {}
def F(w, s):
    k = (w, s)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FD + {'k': 'NotoSansCJK-Black.ttc', 'b': 'NotoSansCJK-Bold.ttc', 'm': 'NotoSansCJK-Medium.ttc', 'r': 'NotoSansCJK-Regular.ttc'}[w], s, index=1)
    return _fc[k]
RED, ORG, YEL, WHITE, SUB, INK = (240, 58, 72), (255, 138, 52), (255, 214, 64), (255, 255, 255), (170, 170, 184), (30, 30, 36)

def grad_img(w, h, c1=RED, c2=ORG, horiz=True):
    t = np.linspace(0, 1, w if horiz else h)
    arr = (np.array(c1)[None] * (1 - t[:, None]) + np.array(c2)[None] * t[:, None]).astype(np.uint8)
    arr = np.repeat(arr[None], h, 0) if horiz else np.repeat(arr[:, None], w, 1)
    return Image.fromarray(arr).convert('RGBA')

def bg(seed=0):
    rng = np.random.default_rng(seed)
    yy = np.linspace(0, 1, H)[:, None, None]
    base = (np.array([18, 18, 24]) * (1 - yy) + np.array([28, 16, 20]) * yy) * np.ones((1, W, 1)) + rng.normal(0, 4, (H, W, 1))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert('RGBA')
    for (x, y, s, c) in [(-300, -250, 850, RED), (520, 800, 800, ORG)]:
        b = Image.new('RGBA', (s, s), (0, 0, 0, 0)); ImageDraw.Draw(b).ellipse((s * .2, s * .2, s * .8, s * .8), fill=c + (130,))
        im.alpha_composite(b.filter(ImageFilter.GaussianBlur(s * .12)), (x, y))
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for x in range(0, W, 90): d.line((x, 0, x, H), fill=(255, 255, 255, 8))
    for y in range(0, H, 90): d.line((0, y, W, y), fill=(255, 255, 255, 8))
    im.alpha_composite(g); return im

def T(im, xy, s, font, fill=WHITE, anchor='la'):
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(L).text(xy, s, font=font, fill=fill + (255,), anchor=anchor); im.alpha_composite(L)

def GT(im, xy, s, font, c1=RED, c2=YEL, anchor='la'):
    bb = [int(v) for v in ImageDraw.Draw(im).textbbox(xy, s, font=font, anchor=anchor)]
    w, h = bb[2] - bb[0] + 4, bb[3] - bb[1] + 4
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).text((xy[0] - bb[0], xy[1] - bb[1]), s, font=font, fill=255, anchor=anchor)
    g = grad_img(w, h, c1, c2); g.putalpha(m); im.alpha_composite(g, (bb[0], bb[1]))

def RR(im, box, r, fill, outline=None, width=2):
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(L).rounded_rectangle(box, r, fill=fill, outline=outline, width=width); im.alpha_composite(L)

def GRR(im, box, r):
    x0, y0, x1, y1 = [int(v) for v in box]; g = grad_img(x1 - x0, y1 - y0)
    m = Image.new('L', g.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, x1 - x0, y1 - y0), r, fill=255); g.putalpha(m); im.alpha_composite(g, (x0, y0))

def wrap(s, font, maxw):
    out = []
    for para in s.split('\n'):
        line = ''
        for ch in para.split(' '):
            cand = (line + ' ' + ch).strip()
            if font.getlength(cand) <= maxw: line = cand
            else:
                if line: out.append(line)
                line = ch
        out.append(line)
    return out

def chrome(im, idx, n):
    RR(im, (60, 60, 330, 128), 34, (255, 255, 255, 26), outline=(255, 255, 255, 60))
    d = ImageDraw.Draw(im); d.ellipse((72, 70, 120, 118), fill=RED)
    T(im, (96, 94), 'N', F('k', 30), YEL, anchor='mm'); T(im, (134, 94), '뉴픽분양', F('k', 32), anchor='lm')
    T(im, (W - 60, 94), f'{idx}/{n}', F('b', 32), SUB, anchor='rm')

def heading(im, num, title, y=200):
    if num:
        RR(im, (60, y, 60 + F('k', 36).getlength(num) + 48, y + 64), 32, RED + (255,))
        T(im, (84, y + 32), num, F('k', 36), anchor='lm'); y += 90
    for line in title.split('\n'):
        T(im, (58, y), line, F('k', 78)); y += 100
    return y + 20

def footer(im, s):
    if s: T(im, (W / 2, H - 70), s, F('m', 30), SUB, anchor='mm')

# ---------------- slide types ----------------
def s_cover(im, sl):
    RR(im, (60, 300, 60 + F('k', 40).getlength(sl['kicker']) + 60, 376), 38, YEL + (255,))
    T(im, (90, 338), sl['kicker'], F('k', 40), INK, anchor='lm')
    y = 430
    lines = sl['title'].split('\n')
    for i, line in enumerate(lines):
        if i == len(lines) - 1: GT(im, (56, y), line, F('k', 120))
        else: T(im, (56, y), line, F('k', 120))
        y += 150
    for line in wrap(sl.get('sub', ''), F('m', 46), W - 120):
        T(im, (60, y + 30), line, F('m', 46), (225, 225, 232)); y += 64
    if sl.get('hint'):
        RR(im, (60, H - 200, W - 60, H - 100), 50, (255, 255, 255, 22), outline=(255, 255, 255, 60))
        T(im, (W / 2, H - 150), sl['hint'], F('b', 38), anchor='mm')

def s_items(im, sl):
    """items: [{label, value, desc}] — 큰 값 강조 카드 목록"""
    y = heading(im, sl.get('num'), sl['title'])
    items = sl['items']; avail = H - 150 - y; gap = 24
    h = min(230, (avail - gap * (len(items) - 1)) // len(items))
    for it in items:
        RR(im, (60, y, W - 60, y + h), 32, (255, 255, 255, 22), outline=(255, 255, 255, 45))
        T(im, (100, y + 34), it['label'], F('k', 46))
        if it.get('desc'):
            dy = y + 100
            for line in wrap(it['desc'], F('m', 32), W - 520)[:2]:
                T(im, (100, dy), line, F('m', 32), SUB); dy += 44
        bw = max(230, int(F('k', 56).getlength(it['value']) + 60))
        GRR(im, (W - 100 - bw, y + h / 2 - 55, W - 100, y + h / 2 + 55), 28)
        T(im, (W - 100 - bw / 2, y + h / 2), it['value'], F('k', 56), anchor='mm')
        y += h + gap
    if sl.get('total'):
        RR(im, (60, y + 4, W - 60, y + 110), 32, (255, 255, 255, 245))
        T(im, (100, y + 57), sl['total'][0], F('k', 44), INK, anchor='lm')
        GT(im, (W - 100, y + 57), sl['total'][1], F('k', 60), anchor='rm')
    footer(im, sl.get('footer'))

def s_table(im, sl):
    """rows: [[left, right], ...] 점수표"""
    y = heading(im, sl.get('num'), sl['title'])
    if sl.get('lead'):
        for line in wrap(sl['lead'], F('m', 36), W - 120):
            T(im, (60, y), line, F('m', 36), (225, 225, 232)); y += 50
        y += 20
    rows = sl["rows"]; rh = min(108, (H - 190 - y) // len(rows))
    RR(im, (60, y, W - 60, y + rh * len(rows) + 20), 30, (255, 255, 255, 18), outline=(255, 255, 255, 40))
    y += 10
    for i, (l, r) in enumerate(rows):
        hl = i == len(rows) - 1 and sl.get('highlight_last', True)
        if i % 2 == 0: RR(im, (72, y, W - 72, y + rh), 18, (255, 255, 255, 12))
        T(im, (110, y + rh / 2), l, F('b', min(44, rh - 34)), YEL if hl else WHITE, anchor='lm')
        T(im, (W - 110, y + rh / 2), r, F('k', min(50, rh - 30)), YEL if hl else ORG, anchor='rm')
        y += rh
    footer(im, sl.get('footer'))

def s_steps(im, sl):
    """비율 막대 + 단계: parts [{name, pct, amount, when, desc}]"""
    y = heading(im, sl.get('num'), sl['title'])
    x = 60; bw = W - 120; cols = [RED, ORG, YEL]
    disp = [max(p['pct'], 24) for p in sl['parts']]; tot = sum(disp)
    for i, p in enumerate(sl['parts']):
        w = bw * disp[i] / tot
        RR(im, (x, y, x + w - 6, y + 120), 24, cols[i % 3] + (255,))
        T(im, (x + (w - 6) / 2, y + 42), p['name'], F('k', 34), INK if i == 2 else WHITE, anchor='mm')
        T(im, (x + (w - 6) / 2, y + 86), f"{p['pct']}%", F('k', 38), INK if i == 2 else WHITE, anchor='mm')
        x += w
    y += 160
    for i, p in enumerate(sl['parts']):
        RR(im, (60, y, W - 60, y + 180), 30, (255, 255, 255, 22), outline=(255, 255, 255, 45))
        RR(im, (60, y, 76, y + 180), 8, cols[i % 3] + (255,))
        T(im, (104, y + 30), p['name'], F('k', 44))
        T(im, (104 + F('k', 44).getlength(p['name']) + 20, y + 44), p['when'], F('b', 30), SUB)
        GT(im, (W - 100, y + 54), p['amount'], F('k', 52), anchor='rm')
        dy = y + 104
        for line in wrap(p['desc'], F('m', 30), W - 220)[:2]:
            T(im, (104, dy), line, F('m', 30), (210, 210, 220)); dy += 38
        y += 198
    footer(im, sl.get('footer'))

def s_example(im, sl):
    """profile 설명 + 계산 rows + 결과"""
    y = heading(im, sl.get('num'), sl['title'])
    RR(im, (60, y, W - 60, y + 130), 30, (255, 214, 64, 34), outline=YEL + (120,))
    ly = y + 30
    for line in wrap(sl['profile'], F('b', 36), W - 180)[:2]:
        T(im, (100, ly), line, F('b', 36), YEL); ly += 48
    y += 160
    for (l, r) in sl['rows']:
        RR(im, (60, y, W - 60, y + 120), 28, (255, 255, 255, 22), outline=(255, 255, 255, 45))
        T(im, (100, y + 60), l, F('b', 38), anchor='lm'); T(im, (W - 100, y + 60), r, F('k', 50), ORG, anchor='rm')
        y += 138
    GRR(im, (60, y + 6, W - 60, y + 156), 32)
    T(im, (100, y + 81), sl['result'][0], F('k', 48), anchor='lm'); T(im, (W - 100, y + 81), sl['result'][1], F('k', 72), anchor='rm')
    footer(im, sl.get('footer'))

def s_cta(im, sl):
    y = 330
    for line in sl['title'].split('\n'):
        T(im, (W / 2, y), line, F('k', 92), anchor='mm'); y += 120
    GT(im, (W / 2, y), sl['accent'], F('k', 84), anchor='mm'); y += 130
    for line in wrap(sl.get('sub', ''), F('m', 40), W - 160):
        T(im, (W / 2, y), line, F('m', 40), (220, 220, 230), anchor='mm'); y += 58
    y += 40
    GRR(im, (180, y, W - 180, y + 130), 65); T(im, (W / 2, y + 65), '팔로우  @newpickbunyang', F('k', 46), anchor='mm')
    y += 190
    for i, (ic, lab) in enumerate([('저장', '저장해두기'), ('공유', '친구에게 공유')]):
        cx = W / 2 - 220 + i * 440
        RR(im, (cx - 190, y, cx + 190, y + 100), 50, (255, 255, 255, 22), outline=(255, 255, 255, 60))
        T(im, (cx, y + 50), lab, F('b', 36), anchor='mm')
    footer(im, sl.get('footer'))

KINDS = {'cover': s_cover, 'items': s_items, 'table': s_table, 'steps': s_steps, 'example': s_example, 'cta': s_cta}

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1], encoding='utf-8')); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    slides = spec['slides']; paths = []
    for i, sl in enumerate(slides):
        im = bg(i); chrome(im, i + 1, len(slides)); KINDS[sl['kind']](im, sl)
        p = f"{out}/{spec['prefix']}_{i + 1:02d}.jpg"; im.convert('RGB').save(p, quality=92); paths.append(p)
    # contact sheet
    th = [Image.open(p).resize((270, 338)) for p in paths]
    c = Image.new('RGB', (280 * len(th), 338), 'white')
    for i, m in enumerate(th): c.paste(m, (i * 280, 0))
    c.save(f'{out}/contact.jpg', quality=85)
    print('\n'.join(paths))
