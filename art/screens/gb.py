"""Godboard screen layout (Duet).

One module for every screen: background, board, heroes, bench, HUD, shop, bottom bar.
All positions come from the background picture (bg_v2.png, 1530x2720) and the screen size,
so the same code renders 390x844 and 430x932 without hand-tuned numbers.

BOARD_ZOOM is the only size knob: 1.0 = background across the full screen width,
like the owner's reference (all four fire bowls visible). Bigger zooms in on the plaza
(and crops the sides of the background).

Run:  python3 art/screens/render.py            (writes 05/06/08 for 390 px)
      python3 art/screens/render.py 430         (same at 430x932 into art/screens/w430/)
      GRID=1 python3 art/screens/render.py      (debug: cell outlines and bench slots)
"""
import math, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.normpath(os.path.join(HERE, '..'))
L = ART + '/layers/'; UI = ART + '/ui2/'; UNITS = ART + '/units/'
FONT = ART + '/fonts/Montserrat.ttf'

BOARD_ZOOM = 1.0          # <- size of the scene (board, bench). 1.0 = as on the reference.
GRID = os.environ.get('GRID') == '1'

# ---- background geometry, in pixels of bg_v2.png (measured on the gold frame of the plaza)
BG_W, BG_H = 1530, 2720
FRAME = [(355, 649), (1172, 651), (1405, 1312), (118, 1312)]   # TL TR BR BL, outer edge of the gold frame
TORCHES = [                                                     # fire bowls drawn back over the board
    [(372, 462), (400, 462), (437, 520), (432, 580), (442, 648), (333, 648), (343, 580), (336, 520)],
    [(1105, 462), (1133, 462), (1170, 520), (1165, 580), (1175, 648), (1066, 648), (1076, 580), (1069, 520)],
    [(40, 1072), (110, 1072), (152, 1140), (142, 1205), (137, 1314), (4, 1314), (8, 1205), (3, 1140)],
    [(1368, 1078), (1442, 1078), (1478, 1140), (1468, 1205), (1462, 1314), (1338, 1314), (1338, 1205), (1322, 1140)],
]
# grid inside board_flat.png (fractions of its width/height): 6 columns, 4+4 rows
GX0, GX1 = 0.009, 0.991
GTOP, GBOT = (0.0068, 0.4995), (0.515, 0.9946)
# bench_1.png: centres of the 8 pedestal discs (fractions of the full picture) and disc width
BENCH_PX = [0.1268, 0.2333, 0.3405, 0.4462, 0.5534, 0.6560, 0.7593, 0.8673]
BENCH_PY = 0.215
BENCH_DISC = 0.094

GOLD = (255, 224, 140); WHITE = (255, 255, 255); SUB = (200, 208, 240); DARK = (14, 8, 30)
GREEN = (80, 220, 110); RED = (255, 90, 90); PANEL = (16, 12, 38)
COST_COL = {1: (205, 210, 222), 2: (100, 225, 125), 3: (90, 165, 255), 4: (200, 130, 255), 5: (255, 190, 60)}
COST_CARD = {1: 'ui_card_grey', 2: 'ui_card_green', 3: 'ui_card_blue', 4: 'ui_card_purple', 5: 'ui_card_gold'}

K = 2  # render scale (@2x)


class Screen:
    def __init__(self, sw=390, sh=844, zoom=BOARD_ZOOM):
        self.sw, self.sh, self.zoom = sw, sh, zoom
        self.W, self.H = sw * K, sh * K
        self.c = Image.new('RGBA', (self.W, self.H), (8, 5, 24, 255))
        self._fonts = {}
        self._spr = {}
        self._layout()

    # ---------------------------------------------------------------- helpers
    def P(self, v): return int(round(v * K))

    def font(self, size, w='ExtraBold'):
        k = (size, w)
        if k not in self._fonts:
            f = ImageFont.truetype(FONT, int(size * K)); f.set_variation_by_name(w); self._fonts[k] = f
        return self._fonts[k]

    def tw(self, s, size, w='ExtraBold'):
        return ImageDraw.Draw(self.c).textlength(s, font=self.font(size, w)) / K

    def text(self, s, x, y, size, w='ExtraBold', col=WHITE, box=None, align='l', stroke=2.0, scol=DARK):
        """y is the top of the capital letters' box as PIL draws it; box/align centre in a width."""
        if box is not None:
            t = self.tw(s, size, w)
            x = x + (box - t) / 2 if align == 'c' else (x + box - t if align == 'r' else x)
        ImageDraw.Draw(self.c).text((self.P(x), self.P(y)), s, font=self.font(size, w), fill=col,
                                    stroke_width=self.P(stroke) if stroke else 0, stroke_fill=scol)

    def text_mid(self, s, cx, cy, size, w='ExtraBold', col=WHITE, stroke=2.0):
        """Text centred on (cx, cy) by its real ink box (used to centre inside buttons)."""
        f = self.font(size, w)
        bb = ImageDraw.Draw(self.c).textbbox((0, 0), s, font=f, stroke_width=self.P(stroke) if stroke else 0)
        x = self.P(cx) - (bb[0] + bb[2]) / 2; y = self.P(cy) - (bb[1] + bb[3]) / 2
        ImageDraw.Draw(self.c).text((x, y), s, font=f, fill=col, stroke_width=self.P(stroke) if stroke else 0, stroke_fill=DARK)

    def rrect(self, x, y, w, h, r, fill, outline=None, ow=1.5, alpha=1.0):
        lay = Image.new('RGBA', self.c.size, (0, 0, 0, 0))
        f = tuple(fill) + (int(255 * alpha),)
        ImageDraw.Draw(lay).rounded_rectangle([self.P(x), self.P(y), self.P(x + w), self.P(y + h)], self.P(r), fill=f,
                                               outline=(tuple(outline) + (255,)) if outline else None,
                                               width=self.P(ow) if outline else 0)
        self.c.alpha_composite(lay)

    def img(self, im, x, y, w=None, h=None, fit=True):
        im = Image.open(im).convert('RGBA') if isinstance(im, str) else im
        if w and h and fit:
            s = min(self.P(w) / im.width, self.P(h) / im.height)
            im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
            ox = self.P(x) + (self.P(w) - im.width) // 2; oy = self.P(y) + (self.P(h) - im.height) // 2
        elif w and h:
            im = im.resize((self.P(w), self.P(h)), Image.LANCZOS); ox, oy = self.P(x), self.P(y)
        else:
            ox, oy = self.P(x), self.P(y)
        self.c.alpha_composite(im, (ox, oy))

    def grad(self, y0, y1, col, a0, a1):
        y0, y1 = max(0, self.P(y0)), min(self.H, self.P(y1))
        if y1 <= y0: return
        g = np.zeros((y1 - y0, self.W, 4), np.uint8); g[..., :3] = col
        g[..., 3] = np.linspace(a0 * 255, a1 * 255, y1 - y0)[:, None].astype(np.uint8)
        self.c.alpha_composite(Image.fromarray(g, 'RGBA'), (0, y0))

    # ---------------------------------------------------------------- icons (made from ui2 art)
    def icon(self, name):
        if name == 'coin':
            im = Image.open(UI + 'ui_coin_plate.png').convert('RGBA').crop((66, 62, 244, 240))
            return _circle(im)
        if name == 'xp':
            im = Image.open(UI + 'ui_btn_xp.png').convert('RGBA').crop((95, 85, 325, 315))
            return _circle(im)
        if name == 'lock': return Image.open(UI + 'ui_btn_lock.png').convert('RGBA')
        if name == 'refresh': return Image.open(UI + 'ui_btn_refresh.png').convert('RGBA')
        if name == 'heart': return _heart()
        raise KeyError(name)

    # ---------------------------------------------------------------- layout
    def _layout(self):
        sw, sh = self.sw, self.sh
        # background: full width x zoom, centred horizontally
        self.s = sw / BG_W * self.zoom
        self.bx = (sw - BG_W * self.s) / 2
        # vertical: build from the bottom up
        self.bar_h = 62
        self.bar_y = sh - 18 - self.bar_h                      # bottom buttons (18 px home-indicator gap)
        self.shop_h = 214
        self.shop_y = self.bar_y - 10 - self.shop_h            # shop panel when open
        bench = Image.open(L + 'bench_1.png')
        self.bench_full = bench
        self.bench_w = min(sw - 16, (FRAME[2][0] - FRAME[3][0]) * self.s * 1.02)
        self.bench_h = self.bench_w * bench.height / bench.width
        self.bench_vis = 0.60                                    # we show the top 60 % (pedestals + front edge)
        self.bench_y = self.shop_y - 8 - self.bench_h * self.bench_vis
        # plaza bottom sits a little above the bench so bench heroes don't stand on row 8
        plaza_bottom = self.bench_y - 26
        self.by = plaza_bottom - FRAME[2][1] * self.s          # background top on screen
        self.frame = [self.bg2s(x, y) for x, y in FRAME]

    def bg2s(self, x, y):
        return (self.bx + x * self.s, self.by + y * self.s)

    # ---------------------------------------------------------------- background + board
    def background(self):
        sw = self.sw
        bg = Image.open(L + 'bg_v2.png').convert('RGBA')
        bw, bh = int(round(BG_W * self.s * K)), int(round(BG_H * self.s * K))
        bgs = bg.resize((bw, bh), Image.LANCZOS)
        self._bgs = bgs
        ox, oy = int(round(self.bx * K)), int(round(self.by * K))
        # sky above the picture: stretched + blurred top strip, so the HUD has a calm backdrop
        if oy > 0:
            strip = bgs.crop((0, 0, bw, self.P(40))).resize((bw, oy + self.P(40)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(self.P(12)))
            self.c.alpha_composite(strip, (ox, 0))
            a = np.array(bgs); ramp = np.clip(np.arange(bh) / self.P(40), 0, 1); a[..., 3] = (a[..., 3] * ramp[:, None]).astype(np.uint8)
            self.c.alpha_composite(Image.fromarray(a), (ox, oy))
        else:
            self.c.alpha_composite(bgs.crop((-ox if ox < 0 else 0, -oy, min(bw, -ox + self.W) if ox < 0 else bw, -oy + self.H)), (max(0, ox), 0))
        # below the picture: dark
        end = self.by + BG_H * self.s
        if end < self.sh:
            self.grad(end - 60, end, (8, 5, 24), 0, 1)
        self.grad(0, 70, (8, 5, 24), 0.75, 0)

    def board(self):
        flat = cv2.imread(L + 'board_flat.png', cv2.IMREAD_COLOR)[:, :, ::-1]
        fh, fw = flat.shape[:2]
        dst = np.float32([[self.P(x), self.P(y)] for x, y in self.frame])
        self.M = cv2.getPerspectiveTransform(np.float32([[0, 0], [fw, 0], [fw, fh], [0, fh]]), dst)
        self.fw, self.fh = fw, fh
        rgba = np.dstack([flat, np.full((fh, fw), 255, np.uint8)])
        warp = cv2.warpPerspective(rgba, self.M, (self.W, self.H), flags=cv2.INTER_AREA, borderValue=(0, 0, 0, 0))
        self.c.alpha_composite(Image.fromarray(warp, 'RGBA'))
        # fire bowls back on top: the board's corners go behind them
        m = Image.new('L', (self.W, self.H), 0); d = ImageDraw.Draw(m)
        for pl in TORCHES:
            d.polygon([(self.P(a), self.P(b)) for a, b in (self.bg2s(x, y) for x, y in pl)], fill=255)
        m = m.filter(ImageFilter.GaussianBlur(self.P(0.8)))
        t = Image.new('RGBA', (self.W, self.H), (0, 0, 0, 0))
        t.alpha_composite(self._bgs, (int(round(self.bx * K)), int(round(self.by * K))))
        a = np.array(t); a[..., 3] = np.minimum(a[..., 3], np.array(m))
        self.c.alpha_composite(Image.fromarray(a))
        if GRID: self._grid()

    def cell(self, col, row, fy=0.5):
        """Screen point inside cell (col 0..5, row 0..7; rows 0-3 enemy, 4-7 own). fy=0 top edge, 1 bottom edge."""
        y0, y1 = GTOP if row < 4 else GBOT; r = row % 4
        fx = (GX0 + (GX1 - GX0) * (col + 0.5) / 6) * self.fw
        fyy = (y0 + (y1 - y0) * (r + fy) / 4) * self.fh
        q = cv2.perspectiveTransform(np.float32([[[fx, fyy]]]), self.M)[0, 0]
        return q[0] / K, q[1] / K

    def cell_w(self, row, fy=0.5):
        y0, y1 = GTOP if row < 4 else GBOT; r = row % 4
        fyy = (y0 + (y1 - y0) * (r + fy) / 4) * self.fh
        a = cv2.perspectiveTransform(np.float32([[[GX0 * self.fw, fyy], [(GX0 + (GX1 - GX0) / 6) * self.fw, fyy]]]), self.M)[0]
        return (a[1][0] - a[0][0]) / K

    def cell_h(self, row):
        return self.cell(0, row, 1.0)[1] - self.cell(0, row, 0.0)[1]

    def _grid(self):
        d = ImageDraw.Draw(self.c)
        for half, (y0, y1) in ((0, GTOP), (1, GBOT)):
            for r in range(5):
                fy = (y0 + (y1 - y0) * r / 4) * self.fh
                a = cv2.perspectiveTransform(np.float32([[[GX0 * self.fw, fy], [GX1 * self.fw, fy]]]), self.M)[0]
                d.line([tuple(a[0]), tuple(a[1])], fill=(255, 0, 255, 255), width=2)
            for cc in range(7):
                fx = (GX0 + (GX1 - GX0) * cc / 6) * self.fw
                a = cv2.perspectiveTransform(np.float32([[[fx, y0 * self.fh], [fx, y1 * self.fh]]]), self.M)[0]
                d.line([tuple(a[0]), tuple(a[1])], fill=(255, 0, 255, 255), width=2)

    # ---------------------------------------------------------------- heroes
    def sprite(self, name, back):
        k = (name, back)
        if k not in self._spr:
            im = Image.open(UNITS + ('back/' if back else 'front/') + name + '.png').convert('RGBA')
            im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())
            a = np.array(im)[..., 3]; ys, xs = np.where(a > 40)
            foot = xs[ys >= np.percentile(ys, 96)].mean() / im.width       # where the feet are, share of width
            self._spr[k] = (im, foot)
        return self._spr[k]

    def hero(self, name, x, y, cellw, back=False, flip=False, hp=None, own=True, stars=1, hk=1.5, wk=0.96):
        """Hero stands with its feet on (x, y); no wider than wk*cellw, no taller than hk*cellw."""
        im, foot = self.sprite(name, back)
        s = min(self.P(cellw * hk) / im.height, self.P(cellw * wk) / im.width)
        im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
        if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT); foot = 1 - foot
        # contact shadow, inside the cell
        lay = Image.new('RGBA', self.c.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).ellipse([self.P(x - cellw * 0.30), self.P(y - cellw * 0.07), self.P(x + cellw * 0.30), self.P(y + cellw * 0.07)], fill=(0, 0, 0, 120))
        self.c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(self.P(1.2))))
        left = int(self.P(x) - im.width * foot); top = int(self.P(y) - im.height)
        self.c.alpha_composite(im, (left, top))
        if hp is not None:
            topy = top / K; bw = max(26, cellw * 0.78); bh = 5
            yb = topy - bh - 3
            self.rrect(x - bw / 2, yb, bw, bh, 2, (10, 12, 18), alpha=0.92)
            self.rrect(x - bw / 2 + 1, yb + 1, (bw - 2) * hp, bh - 2, 1.5, GREEN if own else RED)
            for k in range(stars):
                self.star(x - (stars - 1) * 4.5 + k * 9, yb - 5.5, 4.4)
        return (left / K, top / K, im.width / K, im.height / K)

    def star(self, x, y, r):
        P = self.P
        pts = [(P(x + math.cos(math.pi / 2 + i * math.pi / 5) * (r if i % 2 == 0 else r * 0.45)),
                P(y - math.sin(math.pi / 2 + i * math.pi / 5) * (r if i % 2 == 0 else r * 0.45))) for i in range(10)]
        lay = Image.new('RGBA', self.c.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).polygon(pts, fill=(255, 206, 60, 255), outline=(70, 40, 0, 255), width=max(1, P(0.7)))
        self.c.alpha_composite(lay)

    def units(self, enemy, own):
        """enemy/own: lists of (name, row, col, stars). Drawn back to front."""
        for n, row, col, st in sorted(enemy + own, key=lambda u: (u[1], u[2])):
            isown = row >= 4
            x, y = self.cell(col, row, 0.72)
            self.hero(n, x, y, self.cell_w(row, 0.72), back=isown, flip=(isown and col >= 3),
                      hp=0.9 if isown else 0.65, own=isown, stars=st)

    # ---------------------------------------------------------------- bench
    def bench(self, names):
        b = self.bench_full.crop((0, 0, self.bench_full.width, int(self.bench_full.height * self.bench_vis)))
        x0 = (self.sw - self.bench_w) / 2
        self.img(b, x0, self.bench_y, self.bench_w, self.bench_h * self.bench_vis, fit=False)
        step = self.bench_w * (BENCH_PX[1] - BENCH_PX[0])
        slots = [(x0 + self.bench_w * px, self.bench_y + self.bench_h * BENCH_PY) for px in BENCH_PX]
        for (px, py), n in zip(slots, names):
            self.hero(n, px, py + self.bench_h * 0.035, self.bench_w * BENCH_DISC, hk=1.75, wk=1.0)
        if GRID:
            d = ImageDraw.Draw(self.c)
            for px, py in slots:
                d.ellipse([self.P(px) - 4, self.P(py) - 4, self.P(px) + 4, self.P(py) + 4], fill=(0, 255, 255, 255))
        return slots

    # ---------------------------------------------------------------- HUD (top)
    def hud(self, coins=34):
        c = self.c; sw = self.sw
        self.portrait('anubis', 10, 12, 46)
        self.text('Maxsim', 62, 13, 13)
        self.img(self.icon('heart'), 61, 34, 15, 15); self.text('76', 79, 34, 12, col=(160, 255, 170), stroke=1.6)
        self.rrect(100, 39, 46, 6, 3, (10, 12, 18), alpha=0.9); self.rrect(101, 40, 44 * 0.76, 4, 2, GREEN)
        tx = (sw - 76) / 2
        self.rrect(tx, 10, 76, 54, 14, (14, 10, 36), outline=GOLD, ow=1.6, alpha=0.92)
        self.text_mid('Раунд 7', tx + 38, 23, 10, 'Bold', SUB, stroke=0)
        self.text_mid('0:24', tx + 38, 45, 22, 'Black', GOLD, stroke=1.6)
        self.portrait('odin', sw - 56, 12, 46, ring=(255, 110, 110))
        w = self.tw('Kraken_88', 13); self.text('Kraken_88', sw - 62 - w, 13, 13)
        w = self.tw('58', 12); self.text('58', sw - 79 - w, 34, 12, col=(255, 150, 150), stroke=1.6)
        self.img(self.icon('heart'), sw - 76, 34, 15, 15)
        self.rrect(sw - 146, 39, 46, 6, 3, (10, 12, 18), alpha=0.9); self.rrect(sw - 145, 40, 44 * 0.58, 4, 2, RED)
        # synergies: 2 columns, top-left, above the plaza
        syn = [('cls_warrior', '2/4', True), ('cls_mage', '2/2', True), ('pan_japan', '2/2', True),
               ('cls_guardian', '1/2', False), ('pan_egypt', '1/2', False), ('pan_asgard', '1/2', False)]
        top = 74; rows = 3; ch = 46
        bottom_free = self.frame[0][1] - 6           # stay above the plaza's top edge
        ch = min(ch, (bottom_free - top - 8) / rows)
        self.rrect(6, top, 82, rows * ch + 6, 12, (10, 8, 30), alpha=0.55)
        isz = min(30, ch - 15)
        for i, (ic, v, act) in enumerate(syn):
            cx = 6 + 20 + (i % 2) * 41; y = top + 4 + (i // 2) * ch
            im = Image.open(UI + ic + '.png').convert('RGBA')
            if not act:
                a = im.getchannel('A'); im = im.convert('LA').convert('RGBA'); im.putalpha(a.point(lambda v: int(v * 0.75)))
            self.img(im, cx - isz / 2, y, isz, isz)
            self.text_mid(v, cx, y + isz + 7, 10, 'Black', WHITE if act else (170, 175, 195), stroke=1.3)

    def portrait(self, name, x, y, d, ring=GOLD):
        im, _ = self.sprite(name, False)
        s = self.P(d) * 1.15 / im.width; im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        tile = Image.new('RGBA', (self.P(d), self.P(d)), (40, 50, 95, 255))
        tile.alpha_composite(im, ((self.P(d) - im.width) // 2, int(self.P(d) * 0.06)))
        m = Image.new('L', tile.size, 0); ImageDraw.Draw(m).ellipse([0, 0, tile.width - 1, tile.height - 1], fill=255); tile.putalpha(m)
        self.c.alpha_composite(tile, (self.P(x), self.P(y)))
        lay = Image.new('RGBA', self.c.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).ellipse([self.P(x) - 2, self.P(y) - 2, self.P(x + d) + 2, self.P(y + d) + 2], outline=ring + (255,), width=self.P(2.5))
        self.c.alpha_composite(lay)

    # ---------------------------------------------------------------- bottom bar (always visible)
    def bottom_bar(self, coins=34, shop_open=False):
        sw = self.sw; y = self.bar_y; h = self.bar_h; cy = y + h / 2
        # level + exp (left)
        self.img(UI + 'ui_level_badge.png', 6, y + 2, 66, 42)
        self.text_mid('5', 39, y + 23, 17, 'Black', GOLD, stroke=1.8)
        self.rrect(12, y + 48, 54, 5, 2.5, (10, 12, 18), alpha=0.9); self.rrect(13, y + 49, 52 * 0.6, 3, 1.5, (150, 130, 255))
        self.text_mid('6/10', 39, y + 60, 9, 'Bold', SUB, stroke=1)
        # buy exp
        bx, bw = 78, 98
        self.img(UI + 'ui_btn_xp.png', bx, y + 6, bw, 34, fit=False)
        self.text_mid('+4', bx + 50, y + 23, 12, 'Black', WHITE, stroke=1.4)
        self.img(self.icon('coin'), bx + 64, y + 16, 14, 14); self.text_mid('4', bx + 85, y + 23, 12, 'Black', GOLD, stroke=1.4)
        self.text_mid('Купить опыт', bx + bw / 2, y + 52, 9.5, 'Bold', SUB, stroke=1)
        # shop toggle (right) + the only coin counter on the screen
        sx0 = 184; sw2 = sw - 6 - sx0
        self.img(UI + 'ui_btn_fight.png', sx0, y + 2, sw2, 44, fit=False)
        label = 'СКРЫТЬ' if shop_open else 'МАГАЗИН'
        self.text_mid(label, sx0 + sw2 * 0.58, y + 24, 15, 'Black', (70, 36, 6), stroke=0)
        cw = 78; cx0 = sx0 + (sw2 - cw) / 2
        self.rrect(cx0, y + 48, cw, 20, 10, (12, 10, 34), outline=GOLD, ow=1.2, alpha=0.95)
        self.img(self.icon('coin'), cx0 - 4, y + 45, 26, 26)
        self.text_mid(str(coins), cx0 + 13 + (cw - 13) / 2, y + 58, 12, 'Black', WHITE, stroke=1.2)

    # ---------------------------------------------------------------- shop (open state, under the bench)
    def shop(self, coins=34):
        sw = self.sw; y0 = self.shop_y; h = self.shop_h
        lay = Image.new('RGBA', self.c.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).rounded_rectangle([self.P(4), self.P(y0), self.P(sw - 4), self.P(y0 + h)], self.P(16),
                                              fill=PANEL + (238,), outline=(212, 173, 94, 255), width=self.P(1.6))
        self.c.alpha_composite(lay)
        # header: title, lock, refresh
        self.text('Магазин героев', 16, y0 + 12, 14, 'Black', WHITE, stroke=1.4)
        rb_w = 112; rb_x = sw - 12 - rb_w
        self.rrect(rb_x, y0 + 8, rb_w, 28, 14, (40, 30, 70), outline=GOLD, ow=1.2)
        self.img(self.icon('refresh'), rb_x + 2, y0 + 9, 26, 26)
        self.text_mid('Обновить', rb_x + 30 + self.tw('Обновить', 9.5, 'Bold') / 2, y0 + 22, 9.5, 'Bold', WHITE, stroke=0)
        self.img(self.icon('coin'), rb_x + rb_w - 30, y0 + 14, 14, 14)
        self.text_mid('2', rb_x + rb_w - 10, y0 + 22, 10.5, 'Black', GOLD, stroke=1)
        self.img(self.icon('lock'), rb_x - 34, y0 + 8, 28, 28)
        # five cards
        cards = [('valkyrie', 'Валькирия', 1, ['pan_asgard', 'cls_guardian'], 0), ('leshy', 'Леший', 1, ['pan_slavic', 'cls_guardian'], 0),
                 ('bastet', 'Бастет', 2, ['pan_egypt', 'cls_assassin'], 0), ('oni', 'Они', 3, ['pan_japan', 'cls_warrior'], 1),
                 ('zeus', 'Зевс', 4, ['pan_olympus', 'cls_mage'], 0)]
        gap = 6; cw = (sw - 16 - gap * 4) / 5; ch = h - 44 - 24; cy = y0 + 42
        for i, (n, nm, cost, tags, have) in enumerate(cards):
            x = 8 + i * (cw + gap)
            frame = Image.open(UI + COST_CARD[cost] + '.png').convert('RGBA')
            self.img(frame, x, cy, cw, ch, fit=False)
            # hero inside the card window (top ~62 %), feet on the window's bottom
            fx = x + cw / 2; fyy = cy + ch * 0.60
            self.hero(n, fx, fyy, cw * 0.80, hk=1.25, wk=0.95)
            # name (2 lines max: name / tags), price
            col = COST_COL[cost]
            self.rrect(x + 3, cy + ch * 0.62, cw - 6, ch * 0.36, 6, (12, 10, 30), alpha=0.82)
            size = 10 if self.tw(nm, 10) <= cw - 8 else 9
            self.text_mid(nm, fx, cy + ch * 0.62 + 10, size, 'ExtraBold', col, stroke=1.3)
            n_t = len(tags); ts = 13
            for k, t in enumerate(tags):
                self.img(UI + t + '.png', fx - n_t * (ts + 2) / 2 + k * (ts + 2) + 1, cy + ch * 0.62 + 19, ts, ts)
            pc = RED if cost > coins else WHITE
            pw = 14 + 3 + self.tw(str(cost), 11, 'Black')
            self.img(self.icon('coin'), fx - pw / 2, cy + ch - 19, 14, 14)
            self.text_mid(str(cost), fx - pw / 2 + 17 + self.tw(str(cost), 11, 'Black') / 2, cy + ch - 12, 11, 'Black', pc, stroke=1.2)
            if have:
                self.rrect(x + 4, cy + 4, cw - 8, 13, 6.5, (12, 10, 30), alpha=0.85)
                self.text_mid('в наличии ' + str(have), fx, cy + 10.5, 7, 'Bold', SUB, stroke=0)
        # odds line
        oy = y0 + h - 15
        parts = [('Ур. 5', WHITE)] + [(v, COST_COL[i + 1]) for i, v in enumerate(['70%', '25%', '5%', '0%', '0%'])]
        widths = [self.tw(p, 9.5, 'Bold') for p, _ in parts]; total = sum(widths) + 14 * (len(parts) - 1) + 8 * 5
        x = (sw - total) / 2
        for i, (p, col) in enumerate(parts):
            if i:
                lay = Image.new('RGBA', self.c.size, (0, 0, 0, 0))
                ImageDraw.Draw(lay).ellipse([self.P(x), self.P(oy - 3), self.P(x + 6), self.P(oy + 3)], fill=col + (255,)); self.c.alpha_composite(lay)
                x += 8
            self.text_mid(p, x + widths[i] / 2, oy, 9.5, 'Bold', col, stroke=0); x += widths[i] + 14

    # ---------------------------------------------------------------- reward popup
    def reward(self, total=9):
        """Round reward: title in the ribbon, lines in the window above the chest, total under the coins."""
        sw = self.sw
        self.c.alpha_composite(Image.new('RGBA', self.c.size, (6, 4, 18, 175)))
        ban = Image.open(UI + 'ui_reward_banner.png').convert('RGBA')   # 866x846
        bw = min(344, sw - 30); bh = bw * ban.height / ban.width; bx = (sw - bw) / 2
        by = (self.sh - bh) / 2 - 60
        glow = Image.new('RGBA', self.c.size, (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([self.P(bx - 10), self.P(by + bh * 0.2), self.P(bx + bw + 10), self.P(by + bh * 1.05)], fill=(255, 190, 80, 80))
        self.c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(self.P(36))))
        self.img(ban, bx, by, bw, bh, fit=False)
        Y = lambda f: by + bh * f                                          # fractions of the banner picture
        self.text_mid('ПОБЕДА!', sw / 2, Y(0.135), 19, 'Black', GOLD, stroke=2.2)
        self.text_mid('Раунд 7 · награда', sw / 2, Y(0.195), 9.5, 'Bold', (235, 225, 255), stroke=1.2)
        rows = [('За раунд', '+5', WHITE), ('За победу', '+1', WHITE),
                ('Проценты (34 монеты)', '+2', (255, 214, 110)), ('Серия побед ×3', '+1', (140, 240, 160))]
        top, bot = Y(0.325), Y(0.515)                                      # window interior above the chest lid
        step = (bot - top) / len(rows); lx = bx + bw * 0.265; rx = bx + bw * 0.735
        for i, (nm, v, col) in enumerate(rows):
            cy = top + step * (i + 0.5)
            ink = ImageDraw.Draw(self.c).textbbox((0, 0), nm, font=self.font(10.5, 'Bold'))
            self.text(nm, lx, cy - (ink[1] + ink[3]) / 2 / K, 10.5, 'Bold', col, stroke=1.2)
            self.text_mid(v, rx - self.tw(v, 12, 'Black') / 2, cy, 12, 'Black', col, stroke=1.4)
        # total under the chest
        ty = by + bh + 20; t = '+%d' % total
        w = 30 + 8 + self.tw(t, 26, 'Black'); tx = sw / 2 - w / 2
        self.img(self.icon('coin'), tx, ty - 15, 30, 30)
        self.text_mid(t, tx + 38 + self.tw(t, 26, 'Black') / 2, ty, 26, 'Black', GOLD, stroke=2.2)
        self.text_mid('Магазин откроется через 2 сек.', sw / 2, ty + 34, 11, 'Bold', SUB, stroke=1)

    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.c.convert('RGB').save(path, quality=92)
        return path


def _circle(im):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).ellipse([0, 0, im.width - 1, im.height - 1], fill=255)
    a = np.minimum(np.array(im.getchannel('A')), np.array(m)); im = im.copy(); im.putalpha(Image.fromarray(a)); return im


def _heart(n=128):
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = []
    for i in range(200):
        t = math.pi * 2 * i / 200
        x = 16 * math.sin(t) ** 3; y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((n / 2 + x * n / 36, n / 2 - y * n / 36 + n * 0.04))
    d.polygon(pts, fill=(235, 50, 70, 255), outline=(90, 10, 20, 255), width=5)
    return im
