import os
import random
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ASSETS = os.path.join(ROOT, "src", "assets")
IMG_DIR = os.path.join(ASSETS, "img")
OUT_SCE = os.path.join(ROOT, "src", "sce_sys")
OUT_LA = os.path.join(OUT_SCE, "livearea", "contents")
os.makedirs(OUT_LA, exist_ok=True)
FONT_PATH = os.path.join(ASSETS, "monofonto.ttf")


def load_frame(fn, fw, fh, idx=0):
    im = Image.open(os.path.join(IMG_DIR, fn)).convert("RGBA")
    cols = max(1, im.width // fw)
    x = (idx % cols) * fw
    y = (idx // cols) * fh
    return im.crop((x, y, x + fw, y + fh))


def draw_centered_text(draw, text, cx, y, font, fill):
    b = draw.textbbox((0, 0), text, font=font)
    draw.text((cx - (b[2] - b[0]) // 2, y), text, font=font, fill=fill)


def save_vita_png(img, path, keep_alpha=False):
    if keep_alpha:
        q = img.convert("RGBA").quantize(colors=256, method=Image.Quantize.FASTOCTREE)
    else:
        q = img.convert("RGB").quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    q.save(path, format="PNG", optimize=True)
    print(f"Saved {path} ({q.size}, mode={q.mode}, {os.path.getsize(path)} bytes)")


# Ensure user-edited icon0.png is 8-bit indexed without overwriting their artwork
icon0_path = os.path.join(OUT_SCE, "icon0.png")
if os.path.exists(icon0_path):
    ic = Image.open(icon0_path)
    if ic.mode != "P":
        save_vita_png(ic, icon0_path, keep_alpha=(ic.mode == "RGBA"))
    else:
        print(f"Kept user icon0.png ({ic.size}, mode={ic.mode}, {os.path.getsize(icon0_path)} bytes)")

# Exact 40x33 sprites from assets.txt
train_icon = Image.open(os.path.join(ROOT, "icon.png")).convert("RGBA")
bush_lg = load_frame("bush0.png", 40, 33, 0)
bush_md = load_frame("bush0.png", 40, 33, 4)
player = load_frame("player.png", 40, 33, 0)
plane = load_frame("plane.png", 40, 33, 0)

f_logo_lg = ImageFont.truetype(FONT_PATH, 92)
f_logo_xl = ImageFont.truetype(FONT_PATH, 108)
f_sub = ImageFont.truetype(FONT_PATH, 20)

def make_tiled_purple_bg(w, h, seed=42):
    sheet = Image.open(os.path.join(IMG_DIR, "bg1.png")).convert("RGBA")
    tiles = []
    for i in range(10):
        tx = (i % 4) * 25
        ty = (i // 4) * 25
        tiles.append(sheet.crop((tx, ty, tx + 25, ty + 25)))
    rng = random.Random(seed)
    base = Image.new("RGBA", (w, h), (40, 26, 34, 255))
    for y in range(0, h, 25):
        for x in range(0, w, 25):
            base.paste(rng.choice(tiles), (x, y))
    return base


# 1) bg.png (840x500) - dark purple tiled background, full 40x33 sprites in top corners, logo at bottom
bg = make_tiled_purple_bg(840, 500, seed=42)
bg.alpha_composite(train_icon.resize((84, 84), Image.Resampling.NEAREST), (54, 48))
bg.alpha_composite(bush_lg.resize((80, 66), Image.Resampling.NEAREST), (156, 128))
bg.alpha_composite(bush_md.resize((60, 50), Image.Resampling.NEAREST), (62, 174))
bg.alpha_composite(plane.resize((80, 66), Image.Resampling.NEAREST), (688, 52))
bg.alpha_composite(bush_lg.resize((80, 66), Image.Resampling.NEAREST), (602, 146))
bg.alpha_composite(player.resize((80, 66), Image.Resampling.NEAREST), (716, 152))
dbg = ImageDraw.Draw(bg)
draw_centered_text(dbg, "ZAG 2000", 416, 338, f_logo_lg, (80, 80, 80, 255))
draw_centered_text(dbg, "ZAG 2000", 420, 334, f_logo_lg, (255, 255, 255, 255))
draw_centered_text(dbg, "revirtualis.net", 104, 16, f_sub, (160, 160, 160, 255))
save_vita_png(bg, os.path.join(OUT_LA, "bg.png"), keep_alpha=False)

# 2) pic0.png (960x544) - dark purple tiled boot splash
pic0 = make_tiled_purple_bg(960, 544, seed=99)
pic0.alpha_composite(train_icon.resize((96, 96), Image.Resampling.NEAREST), (432, 304))
dp = ImageDraw.Draw(pic0)
draw_centered_text(dp, "ZAG 2000", 476, 174, f_logo_xl, (80, 80, 80, 255))
draw_centered_text(dp, "ZAG 2000", 480, 170, f_logo_xl, (255, 255, 255, 255))
save_vita_png(pic0, os.path.join(OUT_SCE, "pic0.png"), keep_alpha=False)

# 3) In-game 960x544 Arcade Bezel (src/assets/vita_bezel.png) with exact 40x33 sprites
W, H = 960, 544
WIN_W = (544 * 640) // 480  # 725
WIN_X0 = (W - WIN_W) // 2   # 117
WIN_X1 = WIN_X0 + WIN_W     # 842

bezel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
px = bezel.load()
for x0, x1 in [(0, WIN_X0), (WIN_X1, W)]:
    w = x1 - x0
    for y in range(H):
        scan = -3 if (y % 3 == 0) else 0
        for x in range(x0, x1):
            t = abs((x - x0) / max(1, w - 1) - 0.5) * 2.0
            v = max(0, int(28 - 8 * t) + scan)
            px[x, y] = (v, v, v, 255)

db = ImageDraw.Draw(bezel)
for offset, col in [(0, (120, 62, 102, 255)), (1, (120, 62, 102, 255)), (2, (64, 34, 54, 255))]:
    db.line([WIN_X0 - 1 - offset, 0, WIN_X0 - 1 - offset, H - 1], fill=col)
    db.line([WIN_X1 + offset, 0, WIN_X1 + offset, H - 1], fill=col)
db.line([4, 14, 4, H - 15], fill=(56, 56, 56, 255))
db.line([W - 5, 14, W - 5, H - 15], fill=(56, 56, 56, 255))

f_title = ImageFont.truetype(FONT_PATH, 24)
f_hdr = ImageFont.truetype(FONT_PATH, 16)
f_med = ImageFont.truetype(FONT_PATH, 14)
f_small = ImageFont.truetype(FONT_PATH, 12)
lcx = WIN_X0 // 2
rcx = WIN_X1 + (W - WIN_X1) // 2

draw_centered_text(db, "ZAG", lcx, 28, f_title, (255, 255, 255, 255))
draw_centered_text(db, "2000", lcx, 54, f_title, (235, 225, 55, 255))
db.line([16, 86, WIN_X0 - 18, 86], fill=(120, 62, 102, 255))

bezel.alpha_composite(train_icon.resize((60, 60), Image.Resampling.NEAREST), (lcx - 30, 108))
db.line([16, 186, WIN_X0 - 18, 186], fill=(120, 62, 102, 255))

db.rectangle([lcx - 5, 220, lcx + 5, 250], fill=(38, 38, 38, 255), outline=(165, 165, 165, 255), width=1)
db.rectangle([lcx - 15, 230, lcx + 15, 240], fill=(38, 38, 38, 255), outline=(165, 165, 165, 255), width=1)
db.rectangle([lcx - 4, 231, lcx + 4, 239], fill=(38, 38, 38, 255))

draw_centered_text(db, "D-PAD / STICK", lcx, 264, f_small, (235, 225, 55, 255))
draw_centered_text(db, "MOVE", lcx, 294, f_med, (215, 215, 215, 255))
draw_centered_text(db, "UP / DOWN", lcx, 314, f_small, (165, 165, 165, 255))
draw_centered_text(db, "LEFT / RIGHT", lcx, 332, f_small, (165, 165, 165, 255))

bezel.alpha_composite(bush_lg.resize((60, 50), Image.Resampling.NEAREST), (lcx - 30, 384))
db.line([16, 470, WIN_X0 - 18, 470], fill=(64, 64, 64, 255))
draw_centered_text(db, "revirtualis", lcx, H - 30, f_small, (130, 130, 130, 255))

draw_centered_text(db, "CONTROLS", rcx, 34, f_hdr, (235, 225, 55, 255))
db.line([WIN_X1 + 16, 62, W - 16, 62], fill=(120, 62, 102, 255))

draw_centered_text(db, "SHOOT", rcx, 96, f_med, (215, 215, 215, 255))
cx, cy, r = rcx - 26, 132, 9
db.ellipse([cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2], fill=(34, 34, 34, 255), outline=(90, 90, 90, 255), width=1)
db.line([cx - 6, cy - 6, cx + 6, cy + 6], fill=(120, 175, 255, 255), width=2)
db.line([cx - 6, cy + 6, cx + 6, cy - 6], fill=(120, 175, 255, 255), width=2)
db.text((rcx - 8, 125), "CROSS", font=f_small, fill=(185, 185, 185, 255))

db.line([WIN_X1 + 22, 168, W - 22, 168], fill=(54, 54, 54, 255))
draw_centered_text(db, "START GAME", rcx, 184, f_med, (215, 215, 215, 255))
draw_centered_text(db, "PRESS CROSS", rcx, 206, f_small, (165, 165, 165, 255))

db.line([WIN_X1 + 22, 240, W - 22, 240], fill=(120, 62, 102, 255))
bezel.alpha_composite(plane.resize((60, 50), Image.Resampling.NEAREST), (rcx - 30, 272))
bezel.alpha_composite(player.resize((60, 50), Image.Resampling.NEAREST), (rcx - 30, 368))

db.line([WIN_X1 + 22, 470, W - 22, 470], fill=(64, 64, 64, 255))
draw_centered_text(db, "PS VITA", rcx, H - 30, f_small, (130, 130, 130, 255))

bezel_path = os.path.join(ASSETS, "vita_bezel.png")
bezel.save(bezel_path, format="PNG", optimize=True)
print(f"Saved {bezel_path} ({bezel.size}, {os.path.getsize(bezel_path)} bytes)")
