"""SH21 extra toy-block textures (blk2 style: 8x8 big pixels, 2-3 tones, saturated) + readable sign boards.
All drawn here in code (original). -> assets/blk2/{roof,glass,spruce,door,door2,lamp,lamp_off,sign_*}.png"""
import os, random
from PIL import Image, ImageDraw
D = os.path.dirname(os.path.abspath(__file__)); B = D + "/assets/blk2/"


def grid(cells, cw=16):
    """cells: list of rows of RGB tuples -> image (each cell cw px)"""
    h = len(cells); w = len(cells[0]); im = Image.new("RGB", (w * cw, h * cw)); dr = ImageDraw.Draw(im)
    for y, row in enumerate(cells):
        for x, c in enumerate(row): dr.rectangle([x * cw, y * cw, x * cw + cw - 1, y * cw + cw - 1], fill=c)
    return im


def roof():   # terracotta shingles, offset rows
    a, b, c, d = (214, 92, 60), (190, 72, 48), (234, 120, 80), (150, 52, 36)
    rows = []
    for y in range(8):
        r = []
        for x in range(8):
            if y % 2 == 1: r.append(d if (x + (y // 2) * 2) % 4 == 0 else b)
            else: r.append(c if (x + y) % 5 == 0 else a)
        rows.append(r)
    grid(rows).save(B + "roof.png")


def spruce():  # darker, redder planks for Rocky's house (recolour of planks)
    im = Image.open(B + "planks.png").convert("RGB")
    mp = {(170, 120, 70): (104, 66, 40), (196, 144, 86): (130, 86, 52), (214, 160, 98): (148, 100, 60)}
    im = im.point(lambda v: v)
    px = im.load()
    for y in range(im.size[1]):
        for x in range(im.size[0]): px[x, y] = mp.get(px[x, y], px[x, y])
    im.save(B + "spruce.png")


def glass(lit=False):
    fr = (150, 100, 58); pane = (255, 214, 120) if lit else (170, 222, 246); hi = (255, 244, 200) if lit else (240, 252, 255)
    rows = [[fr] * 8 for _ in range(8)]
    for y in range(1, 7):
        for x in range(1, 7): rows[y][x] = pane
    for k in range(1, 4): rows[k][4 - k] = hi
    rows[2][5] = hi; rows[3][4] = hi
    for y in range(1, 7): rows[y][4] = fr if not lit else (200, 140, 70)
    grid(rows).save(B + ("glass_lit.png" if lit else "glass.png"))


def door(name, wood, dark, win=True, h=16):
    rows = [[wood[(y // 2 + x) % 2] for x in range(8)] for y in range(h)]
    for y in range(h):
        rows[y][0] = dark; rows[y][7] = dark
    for x in range(8): rows[0][x] = dark; rows[h - 1][x] = dark; rows[h // 2][x] = dark
    if win:
        for y in range(2, 5):
            for x in (2, 3, 4, 5): rows[y][x] = (40, 30, 24)
    rows[h // 2 + 1][6] = (250, 210, 60); rows[h // 2 + 2][6] = (200, 160, 40)   # knob
    grid(rows).save(B + name + ".png")


def lamp(on=True):
    a = (255, 226, 120) if on else (150, 130, 90); b = (255, 186, 60) if on else (120, 100, 70); c = (230, 140, 40) if on else (90, 80, 60)
    r = random.Random(4); rows = [[r.choice([a, a, b, c]) for _ in range(8)] for _ in range(8)]
    grid(rows).save(B + ("lamp.png" if on else "lamp_off.png"))


# ---------------------------------------------------------------- signs (5x7 pixel font, readable)
G = {
 "A": ["01110","10001","10001","11111","10001","10001","10001"], "B": ["11110","10001","10001","11110","10001","10001","11110"],
 "C": ["01110","10001","10000","10000","10000","10001","01110"], "D": ["11110","10001","10001","10001","10001","10001","11110"],
 "E": ["11111","10000","10000","11110","10000","10000","11111"], "G": ["01110","10001","10000","10111","10001","10001","01111"],
 "H": ["10001","10001","10001","11111","10001","10001","10001"], "I": ["11111","00100","00100","00100","00100","00100","11111"],
 "L": ["10000","10000","10000","10000","10000","10000","11111"], "M": ["10001","11011","10101","10101","10001","10001","10001"],
 "N": ["10001","11001","10101","10011","10001","10001","10001"], "O": ["01110","10001","10001","10001","10001","10001","01110"],
 "R": ["11110","10001","10001","11110","10100","10010","10001"], "S": ["01111","10000","10000","01110","00001","00001","11110"],
 "T": ["11111","00100","00100","00100","00100","00100","00100"], "U": ["10001","10001","10001","10001","10001","10001","01110"],
 "V": ["10001","10001","10001","10001","10001","01010","00100"], "Y": ["10001","10001","01010","00100","00100","00100","00100"],
 "W": ["10001","10001","10001","10101","10101","11011","10001"], "K": ["10001","10010","10100","11000","10100","10010","10001"],
 "!": ["00100","00100","00100","00100","00100","00000","00100"], ",": ["00000","00000","00000","00000","00110","00100","01000"],
 ":": ["00000","00100","00000","00000","00000","00100","00000"], ")": ["01000","00100","00010","00010","00010","00100","01000"],
 " ": ["000"] * 7,
 "@": ["0110110","1111111","1111111","1111111","0111110","0011100","0001000"],
}


def board(W, H):
    """blk2-style planks board: 3 horizontal planks, big pixels, darker frame"""
    cw = 48; im = Image.new("RGB", (W, H)); dr = ImageDraw.Draw(im)
    tones = [(214, 160, 98), (204, 150, 90), (222, 170, 106)]
    r = random.Random(7)
    for y in range(0, H, cw):
        for x in range(0, W, cw):
            dr.rectangle([x, y, x + cw - 1, y + cw - 1], fill=r.choice(tones))
    for k in (1, 2):
        y = H * k // 3; dr.rectangle([0, y - 6, W, y + 5], fill=(176, 124, 72))
    dr.rectangle([0, 0, W - 1, H - 1], outline=(130, 86, 48), width=34)
    return im


def sign(name, lines, ink=(54, 32, 18), heart=(230, 40, 60)):
    W, H, m = 1152, 768, 84; im = board(W, H); dr = ImageDraw.Draw(im)
    wid = lambda s: sum(len(G[c][0]) + 1 for c in s) - 1
    nl = len(lines); bw = min((W - 2 * m) // max(wid(s) for s in lines), (H - 2 * m) // (nl * 8 - 1))
    y = (H - (nl * 8 - 1) * bw) // 2
    for s in lines:
        x = (W - wid(s) * bw) // 2
        for c in s:
            g = G[c]
            for rr, row in enumerate(g):
                for k, b in enumerate(row):
                    if b == "1":
                        col = heart if c == "@" else ink
                        dr.rectangle([x + k * bw, y + rr * bw, x + (k + 1) * bw - 1, y + (rr + 1) * bw - 1], fill=col)
            x += (len(g[0]) + 1) * bw
        y += 8 * bw
    im.save(B + f"sign_{name}.png"); print(name, "cell", bw)


roof(); spruce(); glass(False); glass(True); lamp(True); lamp(False)
door("door", [(196, 144, 86), (214, 160, 98)], (150, 100, 58))
door("door2", [(130, 86, 52), (148, 100, 60)], (90, 56, 34), h=24)
sign("day1", ["HAVE A", "GREAT", "DAY :)"])
sign("day2", ["YOU CAN", "DO IT!"])
sign("day3", ["YOU ARE", "AWESOME!"])
sign("night", ["GOOD", "NIGHT,", "LITTLE", "BRO"])
sign("bro", ["GOOD", "MORNING,", "BIG BRO", "@"])
board(1152, 768).save(B + "sign_back.png")
