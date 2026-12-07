#!/usr/bin/env python3
"""Generates all sprites for the MaikinArsenal Mindustry mod.

Run from repo root:  python3 tools/gen_sprites.py
Sprites are written to MaikinArsenal/sprites/.
"""
import math
import os
import random

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "MaikinArsenal", "sprites")

random.seed(7)


def mix(c1, c2, t):
    return tuple(round(a + (b - a) * t) for a, b in zip(c1, c2))


def shade(color, t):
    if t >= 0:
        return mix(color, (255, 255, 255), t)
    return mix(color, (0, 0, 0), -t)


def rect_px(d, x, y, w, h, color):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=color)


def outline(d, x, y, w, h, color):
    d.rectangle([x, y, x + w - 1, y + h - 1], outline=color)


def rivets(d, size, color, inset=3, step=8):
    for ix in range(inset, size - inset, step):
        for iy in range(inset, size - inset, step):
            d.point((ix, iy), fill=color)


def metal_panel(size, base, detail=(255, 255, 255, 28), seed=7):
    """Simple beveled metal square panel."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rect_px(d, 0, 0, size, size, base)
    edge = shade(base, -0.35)
    lite = shade(base, 0.25)
    rect_px(d, 1, 1, size - 2, 1, lite)
    rect_px(d, 1, 1, 1, size - 2, lite)
    rect_px(d, 1, size - 2, size - 2, 1, edge)
    rect_px(d, size - 2, 1, 1, size - 2, edge)
    outline(d, 0, 0, size, size, shade(base, -0.55))
    rnd = random.Random(seed)
    for _ in range(size * size // 24):
        x, y = rnd.randrange(2, size - 2), rnd.randrange(2, size - 2)
        c = shade(base, rnd.choice((-0.18, -0.1, 0.08, 0.15)))
        d.point((x, y), fill=c)
    rivets(d, size, shade(base, -0.45), inset=4, step=10)
    if detail:
        d.rectangle([size // 2 - 2, size // 2 - 2, size // 2 + 1, size // 2 + 1],
                    outline=detail)
    return img


def wall_sprite(size, base):
    img = metal_panel(size, base)
    d = ImageDraw.Draw(img)
    inner = shade(base, -0.25)
    step = max(8, size // 4)
    for i in range(step, size - 1, step):
        d.line([(i, 2), (i, size - 3)], fill=inner)
        d.line([(2, i), (size - 3, i)], fill=inner)
    d.rectangle([1, 1, size - 2, size - 2], outline=shade(base, 0.15))
    return img


def turret_base(size, base):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    body = metal_panel(size, shade(base, -0.3))
    img.alpha_composite(body)
    d = ImageDraw.Draw(img)
    c = size // 2
    r = size // 3
    d.ellipse([c - r, c - r, c + r - 1, c + r - 1], fill=shade(base, -0.15),
              outline=shade(base, -0.6))
    return img


def gun_sprite(size, base, barrels, barrel_len=None):
    """Turret rotating part; barrels point up (negative y)."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = size // 2
    if barrel_len is None:
        barrel_len = size // 2 - 2
    bw = 3
    total = barrels * bw + (barrels - 1)
    x0 = c - total // 2
    dark = shade(base, -0.45)
    for i in range(barrels):
        bx = x0 + i * (bw + 1)
        rect_px(d, bx, c - barrel_len, bw, barrel_len + 3, shade(base, 0.05))
        rect_px(d, bx, c - barrel_len, 1, barrel_len + 3, shade(base, 0.3))
        rect_px(d, bx + bw - 1, c - barrel_len, 1, barrel_len + 3, dark)
    r = size // 4
    d.ellipse([c - r, c - r, c + r - 1, c + r - 1], fill=base,
              outline=shade(base, -0.55))
    d.ellipse([c - r // 2, c - r // 2, c + r // 2, c + r // 2],
              fill=shade(base, 0.35))
    return img


def laser_turret_sprite(size, base):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = size // 2
    lens = (120, 235, 255, 255)
    rect_px(d, c - 4, 2, 8, size // 2 + 4, shade(base, -0.1))
    rect_px(d, c - 2, 0, 4, size // 2 + 6, lens)
    rect_px(d, c - 6, size // 2 - 4, 12, 10, shade(base, 0.15))
    r = size // 3
    d.ellipse([c - r, c - r + 4, c + r - 1, c + r + 3], fill=shade(base, -0.2),
              outline=shade(base, -0.55))
    d.ellipse([c - r // 2, c - r // 2 + 4, c + r // 2, c + r // 2 + 4],
              fill=(90, 200, 255, 255))
    return img


def _band(d, size, base, phase, vertical=True):
    """Draw a conveyor band with moving stripes."""
    off = (phase * (size // 4)) % size
    lite = shade(base, 0.3)
    mid = shade(base, 0.12)
    if vertical:
        for yy in range(-size, size * 2, size // 2):
            y = yy + off
            d.line([(3, y), (size - 4, y + 3)], fill=lite)
            d.line([(3, y + 1), (size - 4, y + 4)], fill=mid)
    else:
        for xx in range(-size, size * 2, size // 2):
            x = xx + off
            d.line([(x, 3), (x + 3, size - 4)], fill=lite)
            d.line([(x + 1, 3), (x + 4, size - 4)], fill=mid)


def conveyor_frame(size, base, variant, phase):
    """Conveyor connection variants 0..6, animation frames 0..3."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    dark = shade(base, -0.55)
    rect_px(d, 0, 0, size, size, dark)
    band = shade(base, -0.25)
    # vertical band through the middle
    rect_px(d, 2, 0, size - 4, size, band)
    if variant == 1:
        # curve: add horizontal band merging to the top
        rect_px(d, 0, 2, size // 2, size - 4, band)
    elif variant == 2:
        # curve from the bottom
        rect_px(d, 0, size // 2, size - 4, size - 4, band)
    elif variant in (3, 4):
        # T junctions: stub to one/both sides
        rect_px(d, 0, 2, size, size - 4, band)
    elif variant in (5, 6):
        # cross / lone
        rect_px(d, 0, 2, size, size - 4, band)
        if variant == 6:
            rect_px(d, 2, 0, size - 4, size, shade(base, -0.45))
    _band(d, size, base, phase)
    if variant in (1, 2):
        _band(d, size, base, phase, vertical=False)
    rect_px(d, 0, 0, 2, size, shade(base, -0.35))
    rect_px(d, size - 2, 0, 2, size, shade(base, -0.35))
    rect_px(d, 0, 0, size, 2, shade(base, -0.35))
    rect_px(d, 0, size - 2, size, 2, shade(base, -0.35))
    return img


def drill_top(size, base):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([3, 3, size - 4, size - 4], outline=shade(base, -0.55), width=3)
    d.ellipse([size // 4, size // 4, size - size // 4 - 1, size - size // 4 - 1],
              outline=shade(base, -0.3))
    return img


def generator_sprite(size, base):
    img = metal_panel(size, base)
    d = ImageDraw.Draw(img)
    c = size // 2
    flame = (255, 160, 60, 255)
    r = size // 5
    d.ellipse([c - r, c - r, c + r - 1, c + r - 1], fill=(60, 50, 45, 255),
              outline=shade(base, -0.6))
    d.ellipse([c - r + 2, c - r + 2, c + r - 3, c + r - 3], fill=flame)
    rect_px(d, 3, 3, size - 6, 2, shade(base, 0.3))
    return img


def thermal_sprite(size, base):
    img = metal_panel(size, base)
    d = ImageDraw.Draw(img)
    c = size // 2
    for i, col in enumerate([(70, 200, 250, 255), (140, 230, 255, 255)]):
        r = size // 4 - i * 3
        d.ellipse([c - r, c - r, c + r - 1, c + r - 1], outline=col)
    d.ellipse([c - 3, c - 3, c + 2, c + 2], fill=(150, 235, 255, 255))
    for a in range(0, 360, 45):
        x = c + round(math.cos(math.radians(a)) * size * 0.38)
        y = c + round(math.sin(math.radians(a)) * size * 0.38)
        d.point((x, y), fill=shade(base, -0.5))
    return img


def node_sprite(size, base):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = size // 2
    d.ellipse([1, 1, size - 2, size - 2], outline=shade(base, -0.5))
    d.ellipse([4, 4, size - 5, size - 5], outline=shade(base, -0.3))
    d.ellipse([c - 5, c - 5, c + 4, c + 4], fill=shade(base, -0.15),
              outline=shade(base, -0.6))
    d.ellipse([c - 2, c - 2, c + 1, c + 1], fill=(255, 245, 160, 255))
    for a in range(0, 360, 90):
        x = c + round(math.cos(math.radians(a)) * (size * 0.32))
        y = c + round(math.sin(math.radians(a)) * (size * 0.32))
        d.line([(c, c), (x, y)], fill=shade(base, -0.4))
    return img


def crafter_sprite(size, base):
    img = metal_panel(size, base)
    d = ImageDraw.Draw(img)
    hole = (35, 30, 28, 255)
    m = size // 5
    d.rectangle([m, size - m - size // 5, size - m - 1, size - m - 1], fill=hole,
                outline=shade(base, -0.6))
    d.rectangle([m + 2, size - m - size // 5 + 2, size - m - 3, size - m - 3],
                outline=(255, 150, 60, 200))
    rect_px(d, 2, 2, size - 4, 3, shade(base, 0.3))
    return img


def drill_sprite(size, base):
    img = metal_panel(size, base)
    d = ImageDraw.Draw(img)
    c = size // 2
    d.ellipse([2, 2, size - 3, size - 3], outline=shade(base, -0.5))
    d.ellipse([c - size // 5, c - size // 5, c + size // 5 - 1, c + size // 5 - 1],
              fill=(40, 36, 34, 255), outline=shade(base, -0.7))
    return img


def drill_rotator(size, base):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = size // 2
    r = size // 3
    for i in range(3):
        a = math.radians(i * 120)
        x1 = c + round(math.cos(a) * r)
        y1 = c + round(math.sin(a) * r)
        d.line([(c, c), (x1, y1)], fill=shade(base, 0.25), width=3)
    d.ellipse([c - r, c - r, c + r - 1, c + r - 1], outline=shade(base, -0.4))
    d.ellipse([c - 3, c - 3, c + 2, c + 2], fill=shade(base, -0.6))
    return img


def factory_sprite(size, base):
    img = metal_panel(size, base)
    d = ImageDraw.Draw(img)
    pad = size // 8
    d.rectangle([pad, pad, size - pad - 1, size - pad - 1],
                outline=shade(base, -0.5))
    d.rectangle([pad + 3, pad + 3, size - pad - 4, size - pad - 4],
                outline=shade(base, 0.2))
    c = size // 2
    d.ellipse([c - 6, c - 6, c + 5, c + 5], fill=(50, 45, 42, 255),
              outline=shade(base, -0.6))
    d.ellipse([c - 3, c - 3, c + 2, c + 2], fill=(255, 200, 90, 255))
    for i in range(3):
        x = pad + 4 + i * 8
        rect_px(d, x, size - pad - 6, 4, 3, shade(base, -0.4))
    return img


def unit_body(size, base):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    w = int(size * 0.62)
    x0 = size // 2 - w // 2
    y0 = size // 4
    body = base
    d.polygon([(size // 2, 1), (x0 + w, size // 2), (size // 2, size - 3),
               (x0, size // 2)], fill=body, outline=shade(body, -0.55))
    d.polygon([(size // 2, 3), (x0 + w - 3, size // 2), (size // 2, size - 6),
               (x0 + 3, size // 2)], fill=shade(body, 0.15))
    d.ellipse([size // 2 - 3, size // 2 - 3, size // 2 + 2, size // 2 + 2],
              fill=(255, 230, 150, 255))
    return img


def unit_leg(w, h, base):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([w // 3, 0, 2 * w // 3, h - 1], fill=shade(base, -0.25),
                outline=shade(base, -0.6))
    d.rectangle([w // 4, h - w, 3 * w // 4, h - 1], fill=shade(base, -0.4),
                outline=shade(base, -0.7))
    return img


def weapon_sprite(w, h, base):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = w // 2
    rect_px(d, cx - 2, 0, 4, h - 4, shade(base, 0.05))
    rect_px(d, cx - 2, 0, 1, h - 4, shade(base, 0.35))
    rect_px(d, cx + 1, 0, 1, h - 4, shade(base, -0.4))
    rect_px(d, cx - 4, h - 8, 8, 8, shade(base, -0.1))
    outline(d, cx - 4, h - 8, 8, 8, shade(base, -0.6))
    return img


def missile_sprite(w, h, base):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = w // 2
    d.polygon([(cx, 0), (cx + 3, 6), (cx + 3, h - 4), (cx, h),
               (cx - 4, h - 4), (cx - 4, 6)], fill=shade(base, 0.1),
              outline=shade(base, -0.55))
    rect_px(d, cx - 4, h - 6, 3, 4, (255, 170, 60, 255))
    rect_px(d, cx + 2, h - 6, 3, 4, (255, 170, 60, 255))
    return img


def item_sprite(size, base):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = size // 2
    d.polygon([(c, 1), (size - 2, c), (c, size - 2), (1, c)], fill=base,
              outline=shade(base, -0.5))
    d.polygon([(c, 3), (size - 4, c), (c, size - 4), (3, c)],
              fill=shade(base, 0.25))
    return img


def save(img, name):
    path = os.path.join(OUT, name + ".png")
    img.save(path)
    print("wrote", os.path.relpath(path, OUT))


def main():
    os.makedirs(OUT, exist_ok=True)
    steel = (150, 158, 168, 255)
    gunmetal = (108, 116, 128, 255)
    maikin_orange = (232, 150, 62, 255)
    gold = (242, 179, 74, 255)

    save(wall_sprite(32, steel), "maikin-wall")
    save(wall_sprite(64, steel), "maikin-wall-large")

    for v in range(7):
        for i in range(4):
            save(conveyor_frame(32, maikin_orange, v, i),
                 "maikin-conveyor-%d-%d" % (v, i))

    save(metal_panel(32, gunmetal), "maikin-junction")

    save(turret_base(32, gunmetal), "maikin-chaingun-base")
    save(gun_sprite(32, gunmetal, 2), "maikin-chaingun")

    save(turret_base(64, gunmetal), "maikin-railgun-base")
    save(gun_sprite(64, gunmetal, 2, barrel_len=30), "maikin-railgun")

    save(turret_base(64, gunmetal), "maikin-laser-base")
    save(laser_turret_sprite(64, gunmetal), "maikin-laser")

    save(generator_sprite(32, gunmetal), "maikin-burn-generator")
    save(thermal_sprite(32, gunmetal), "maikin-thermal-generator")
    save(node_sprite(32, gunmetal), "maikin-node")

    save(drill_sprite(64, gunmetal), "maikin-drill")
    save(drill_rotator(64, gunmetal), "maikin-drill-rotator")
    save(drill_top(64, gunmetal), "maikin-drill-top")

    save(crafter_sprite(64, gunmetal), "maikin-smelter")
    save(crafter_sprite(64, gunmetal), "maikin-forge")

    save(factory_sprite(96, gunmetal), "maikin-factory")

    save(unit_body(32, gunmetal), "maikin-scout")
    save(unit_leg(10, 22, gunmetal), "maikin-scout-leg")
    save(weapon_sprite(16, 24, gunmetal), "maikin-scout-weapon")

    save(unit_body(48, maikin_orange), "maikin-titan")
    save(unit_leg(14, 26, maikin_orange), "maikin-titan-leg")
    save(weapon_sprite(20, 28, gunmetal), "maikin-titan-weapon")
    save(missile_sprite(14, 20, gold), "maikin-titan-missile")

    save(item_sprite(16, gold), "maikin-ingot")
    save(item_sprite(16, gold), "maikin-ingot-full")


if __name__ == "__main__":
    main()
