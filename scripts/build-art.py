from math import cos, sin, sqrt
from pathlib import Path
from random import Random

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from PIL import Image, ImageDraw, ImageColor

OUT = Path(__file__).resolve().parents[1] / "public" / "flight"
OUT.mkdir(parents=True, exist_ok=True)
W, H = 384, 224
GRID = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))


def sky(stops, seed):
    rng = Random(seed)
    image = Image.new("RGB", (W, H))
    pixels = image.load()
    for y in range(H):
        p = y * (len(stops) - 1) / H
        first, second = map(ImageColor.getrgb, stops[int(p):int(p) + 2])
        frac = p % 1
        for x in range(W):
            grain = (GRID[y % 4][x % 4] - 7.5) * .68 + rng.choice((-1, 0, 0, 0, 1))
            pixels[x, y] = tuple(round(max(0, min(255, a + (b - a) * frac + grain))) for a, b in zip(first, second))
    return image


def cloud(image, x, y, width, height, shapes, colors, step=2):
    colors = tuple(map(ImageColor.getrgb, colors))
    pixels = image.load()
    for dx in range(0, width, step):
        u = dx / width
        tops = [cy - ry * sqrt(1 - ((u - cx) / rx) ** 2) for cx, cy, rx, ry in shapes if abs(u - cx) < rx]
        if not tops:
            continue
        top = min(tops) * height
        floor = height * (.89 + .043 * cos(u * 8))
        for dy in range(0, height, step):
            if not top <= dy < floor:
                continue
            level = dy - top
            dither = GRID[(dy // step) % 4][(dx // step) % 4] / 16 - .5
            cutoff = height * (.093 + .025 * sin(u * 32))
            level += 1.9 * dither
            shade = 0 if level < cutoff * .42 else 1 if level < cutoff * 2.3 else 2 if dy < floor - height * .18 else 3
            if dy > height * .63 and .16 < u < .89:
                rim = sin(u * 24 + .8) * height * .038
                if dy > height * .67 + rim - .13 * (dy - top):
                    shade = max(2, shade)
            for yy in range(max(0, y + dy), min(H, y + dy + step)):
                for xx in range(max(0, x + dx), min(W, x + dx + step)):
                    pixels[xx, yy] = colors[shade]


PUFFS = ((.12,.71,.22,.24),(.28,.58,.22,.35),(.44,.62,.15,.25),(.57,.5,.22,.47),
         (.73,.59,.16,.31),(.88,.71,.16,.24),(.99,.81,.1,.13))
BANK = ((.08,.75,.23,.28),(.26,.62,.22,.37),(.44,.55,.19,.48),(.61,.59,.2,.42),
        (.76,.67,.22,.31),(.96,.65,.18,.31))
WISPS = ((.13,.8,.17,.16),(.31,.65,.24,.27),(.5,.61,.18,.31),(.68,.72,.25,.19),(.91,.84,.12,.11))


def cross(draw, x, y, radius, halo, center):
    draw.rectangle((x - radius, y, x + radius, y), fill=halo)
    draw.rectangle((x, y - radius, x, y + radius), fill=halo)
    draw.line((x - 1, y, x + 1, y), fill=center)
    draw.line((x, y - 1, x, y + 1), fill=center)


def clear_scene(arriving):
    image = sky(("#79b4ef", "#98ccf6", "#c5e5fc") if not arriving else
                ("#83c6f0", "#aedbf8", "#e6f3ff"), 2)
    draw = ImageDraw.Draw(image)
    if not arriving:
        # Broad, distant cloud tiers leave the name and plane in open sky.
        for x, y, w, h in ((7, 26, 74, 12),(110, 36, 58, 9),(296, 18, 101, 18),
                            (312, 79, 92, 15),(-23, 90, 106, 15),(196, 95, 93, 13)):
            cloud(image, x, y, w, h, WISPS, ("#d9ecff", "#c5e3fa", "#b7d9f8", "#a8cef2"), 1)
        for x, y, w in ((2,19,20),(91,15,16),(161,53,12),(326,46,25),(307,92,19),(37,83,15)):
            draw.line((x, y, x+w, y), fill="#b5daf8")
        for x, y in ((144,21),(356,40),(223,24),(197,76),(362,67)):
            cross(draw, x, y, 2, "#c5e5ff", "#eff7ff")
    distant = ("#e5f1ff", "#cce3fc", "#b9d6fa", "#a4c4f0")
    pastel = ("#fff9ed", "#edf4ff", "#dce8fd", "#c3d4f4")
    bright = ("#fffdf7", "#f5f7ff", "#e6edff", "#cedbf9")
    if arriving:
        for x, y, w, h in ((-50,37,142,68),(279,28,134,66),(-78,111,205,99),(270,100,175,114)):
            cloud(image, x, y, w, h, PUFFS, bright)
    else:
        for x, y, w, h in ((-52,107,164,64),(61,112,161,62),(223,107,187,72),(329,93,101,64)):
            cloud(image, x, y, w, h, BANK, distant)
        for x, y, w, h in ((-38,106,180,104),(260,112,174,106),(91,143,192,85)):
            cloud(image, x, y, w, h, PUFFS, pastel)
    for x, y, w, h in ((-69,154,213,121),(115,171,193,74),(254,149,171,116)):
        cloud(image, x, y, w, h, BANK, bright)
    for x, y, w, h in ((-40,182,170,71),(310,187,141,64)):
        cloud(image, x, y, w, h, PUFFS, ("#fffefb", "#f8f9ff", "#edf3ff", "#d6e5fc"))
    image.save(OUT / ("arrival.png" if arriving else "welcome.png"), optimize=True)


def storm_scene():
    image = sky(("#202948", "#435783", "#283554", "#21263f"), 6)
    for x, y, w, h in ((-22,65,144,42),(264,61,154,52),(82,63,213,29)):
        cloud(image, x, y, w, h, WISPS, ("#536791", "#445981", "#394e77", "#344568"))
    for x, y, w, h in ((-64,-49,208,116),(91,-56,199,117),(227,-50,220,115)):
        cloud(image, x, y, w, h, BANK, ("#52618b", "#3f4d77", "#323e65", "#252f52"))
    for x, y, w, h in ((-48,126,175,110),(275,117,179,121),(89,170,201,83)):
        cloud(image, x, y, w, h, PUFFS, ("#5b6a91", "#485b83", "#384a71", "#303c60"))
    for x, y, w, h in ((-48,159,172,100),(288,152,148,108),(81,196,213,67)):
        cloud(image, x, y, w, h, BANK, ("#435478", "#39476c", "#2d395e", "#233150"))
    image.save(OUT / "storm.png", optimize=True)

    bolt = Image.new("RGBA", (W, H))
    draw = ImageDraw.Draw(bolt)
    for points in [
        [(64,36),(62,51),(68,51),(65,60),(76,60),(70,69),(83,69),(75,87),(77,91),(66,106)],
        [(74,69),(59,74),(59,81),(48,86),(48,91)],
        [(321,51),(321,58),(314,61),(319,68),(310,74),(314,80)],
    ]:
        draw.line(points, fill="#788bcc80", width=6)
        draw.line(points, fill="#aabdfa", width=3)
        draw.line(points, fill="#e2eaff", width=1)
    bolt.save(OUT / "lightning.png", optimize=True)

    rain = Image.new("RGBA", (112, 96))
    draw = ImageDraw.Draw(rain)
    rng = Random(12)
    for _ in range(39):
        x, y = rng.randrange(2, 112), rng.randrange(0, 91)
        length = rng.randrange(2, 6)
        draw.line((x, y, x - length // 2, y + length), fill=rng.choice(("#a9c3e8a0", "#728dbb88", "#a7c6fbd0")))
    rain.save(OUT / "rain.png", optimize=True)


def planet(image, cx, cy, radius, colors, ring=False):
    draw = ImageDraw.Draw(image)
    tilt = -.31
    xys = [(round(cx + x * cos(tilt) - y * sin(tilt)), round(cy + x * sin(tilt) + y * cos(tilt)))
           for t in range(0, 630, 3)
           for x, y in [(cos(t / 100) * radius * 1.74, sin(t / 100) * radius * .46)]]
    if ring:
        draw.line(xys + [xys[0]], fill="#b594ca", width=3)
    for y in range(cy - radius, cy + radius + 1):
        for x in range(cx - radius, cx + radius + 1):
            dx, dy = (x - cx) / radius, (y - cy) / radius
            distance = dx * dx + dy * dy
            if distance > 1:
                continue
            light = -.44 * dx - .19 * dy + sqrt(1 - distance) * .75
            band = (.11 * sin(dy * 28 + dx * 3) + .03 * GRID[y % 4][x % 4] / 16)
            shade = max(0, min(4, int((light + band + .36) * 4)))
            draw.point((x, y), fill=colors[shade])
    if ring:
        front = xys[:len(xys) // 2]
        draw.line(front, fill="#9c81ba", width=4)
        draw.line(front, fill="#d4bbe7", width=1)


def space_scene():
    image = sky(("#10152e", "#242044", "#2a2451", "#161e3c"), 41)
    rng = Random(41)
    pixels = image.load()
    haze = tuple(map(ImageColor.getrgb, ("#252650", "#303062", "#42366f", "#59438c")))
    for y in range(0, H, 2):
        for x in range(0, W, 2):
            belt = abs(y - (170 - x * .30 + 19 * sin(x / 53)))
            score = (1 - belt / 60) * (.64 + .36 * cos(x / 31 + sin(y / 9))) + .1 * rng.random()
            if score > .38 + GRID[(y // 2) % 4][(x // 2) % 4] * .025:
                shade = min(3, max(0, int(score * 4) - 1))
                for yy in (y, y + 1):
                    for xx in (x, x + 1):
                        pixels[xx, yy] = haze[shade]
    draw = ImageDraw.Draw(image)
    for _ in range(258):
        x, y = rng.randrange(W), rng.randrange(H)
        draw.point((x, y), fill=rng.choice(("#5c699d", "#8099d1", "#b8c8ec", "#ceb0e8", "#f1eeff")))
    for x, y, r in ((30,53,5),(81,22,3),(139,32,3),(193,74,5),(252,16,4),(302,100,3),
                    (368,81,6),(24,162,3),(109,123,4),(340,167,4),(67,88,3),(165,193,3)):
        cross(draw, x, y, r, "#77a9e4", "#f4faff")
    planet(image, 73, 67, 24, ("#382960", "#574077", "#955f9f", "#b883c2", "#d499c8"), True)
    planet(image, 344, 115, 13, ("#23375d", "#304d88", "#496eb5", "#6588c5", "#91b5e9"))
    image.save(OUT / "space.png", optimize=True)


def ice_scene():
    image = sky(("#8ac9ea", "#b6e7f5", "#e5f7ff", "#acedf4"), 73)
    draw = ImageDraw.Draw(image)
    for x, y, w, h in ((-16,35,101,14),(139,31,146,12),(304,50,112,15)):
        cloud(image, x, y, w, h, WISPS, ("#e4f9ff", "#d4f4ff", "#c3ebfa", "#ace3f5"), 1)
    rng = Random(22)
    for _ in range(150):
        x, y = rng.randrange(W), rng.randrange(10, H)
        draw.point((x, y), rng.choice(("#f3fbff", "#daeffb", "#dbf7ff")))
    for x, y, r in ((25,25,4),(94,62,3),(151,15,3),(288,29,4),(367,16,5),(365,84,6),(35,84,6)):
        cross(draw, x, y, r, "#ecfaff", "#ffffff")

    for x, y, w, base in ((28,83,76,167),(78,105,85,177),(316,79,90,175),(373,105,76,187),
                            (7,100,100,199),(348,104,105,213),(40,119,102,229),(299,126,98,230)):
        peak = (x, y)
        left, right = (x - w // 2, base), (x + w // 2, base)
        ridge = (x + w // 8, base - 10)
        draw.polygon([left, (x-w//4,y+24), peak, (x+w//4,y+33), right, ridge], fill="#d9f5ff")
        draw.polygon([peak,(x+w//4,y+33),right,ridge,(x+2,y+22)], fill="#7dbfe0")
        draw.polygon([peak,(x+2,y+22),ridge,(x-w//6,base-4),(x-w//6,y+43)], fill="#a5dcf1")
        draw.polygon([peak,(x+6,y+25),(x-7,y+21),(x-14,y+34),(x-17,y+26)], fill="#f9fdff")
        draw.line([peak,(x+w//4,y+33),right], width=2, fill="#9bdaf2")
    for x, y, w, h in ((-50,167,125,83),(325,177,119,68),(94,186,205,70)):
        cloud(image, x, y, w, h, PUFFS, ("#f7fdff", "#e1f8ff", "#c6eefa", "#ace5f4"))
    image.save(OUT / "ice.png", optimize=True)


def plane_sprite():
    image = Image.new("RGBA", (112, 68))
    draw = ImageDraw.Draw(image)
    ink = "#182843"
    light = "#f6fcff"
    metal = "#add6ef"
    blue = "#4b92c8"
    indigo = "#346696"
    warm = "#f9c477"
    # The wings, tail, and fuselage form one silhouette with stepped edges.
    far_wing = [(40,33),(32,29),(26,25),(20,23),(16,20),(9,17),(4,17),(4,13),(12,13),(12,14),
                (22,14),(22,15),(29,15),(29,16),(37,17),(43,19),(51,22),(57,24),(61,30),(55,35)]
    near_wing = [(50,42),(60,36),(66,38),(70,42),(75,44),(79,47),(86,49),(91,52),(97,54),(102,57),
                 (105,60),(105,64),(100,64),(97,63),(91,62),(85,60),(79,59),(72,57),(65,54),(59,52),
                 (53,49)]
    tail = [(16,47),(14,43),(12,39),(12,33),(10,28),(10,22),(13,22),(16,25),(19,28),(22,30),(26,34),(30,41),(28,49)]
    body = [(6,50),(14,47),(22,44),(31,40),(40,35),(47,32),(57,27),(65,23),(76,17),(84,13),
            (92,11),(100,11),(100,12),(105,12),(105,14),(108,14),(108,17),(110,17),(110,20),(108,20),
            (108,23),(105,23),(105,25),(99,28),(91,31),(85,34),(74,39),(64,44),(55,48),(45,53),
            (35,56),(29,59),(22,59),(19,58),(14,58),(14,56),(8,56),(8,54),(5,54),(5,51)]
    for polygon in (far_wing, near_wing, tail, body):
        draw.polygon([(x + 1, y + 2) for x, y in polygon], fill="#18365355")

    def polygon(points, color):
        draw.polygon(points, fill=color)

    def outline(points, color):
        draw.polygon(points, fill=color, outline=ink, width=2)

    outline(far_wing, indigo)
    polygon([(9,15),(22,16),(36,19),(45,22),(55,26),(54,29),(39,25),(28,23),(19,20)], metal)
    polygon([(9,15),(19,16),(23,18),(13,17)], warm)
    outline(tail, blue)
    polygon([(13,25),(18,29),(23,34),(28,41),(21,41),(16,34)], metal)
    polygon([(13,25),(18,29),(17,32),(14,29)], warm)
    outline(body, light)
    polygon([(8,52),(17,51),(30,49),(41,44),(56,37),(70,31),(83,25),(96,20),(107,17),(108,20),
             (103,23),(95,27),(84,32),(71,37),(60,42),(48,47),(34,54),(25,57),(19,56),(11,55)], metal)
    polygon([(11,54),(25,54),(32,51),(43,47),(55,41),(68,35),(80,30),(92,25),(104,20),(107,20),
             (104,23),(94,28),(83,33),(70,39),(59,44),(48,49),(35,54),(27,57),(19,57)], blue)
    polygon([(82,17),(92,13),(101,13),(105,15),(101,16),(95,17),(89,20),(86,20)], "#d7efff")
    polygon([(97,15),(102,15),(105,17),(101,19),(98,19),(96,17)], ink)
    polygon([(98,15),(101,15),(103,17),(99,18)], "#6396be")
    for x, y in ((32,44),(36,42),(40,40),(44,38),(48,36),(52,34),(56,32),(60,30),(64,28),(68,26),(72,24),(76,22),(80,20)):
        draw.rectangle((x, y, x + 1, y + 1), fill="#2c4b76")
    outline(near_wing, blue)
    polygon([(53,42),(59,38),(65,40),(71,44),(78,48),(85,51),(94,54),(102,58),(100,59),
             (93,57),(87,56),(77,53),(70,50),(62,48),(56,45)], "#d5edff")
    polygon([(57,47),(65,47),(75,51),(85,55),(95,58),(101,59),(102,62),(91,60),(81,58),(73,55),(63,51)], indigo)
    polygon([(94,55),(100,57),(102,59),(99,60),(94,58)], warm)
    outline([(59,51),(63,48),(69,50),(72,53),(72,56),(69,57),(65,56),(61,55),(59,54)], "#649ccb")
    polygon([(61,51),(64,50),(67,51),(68,53),(66,54),(63,53)], "#e2f7ff")
    image.save(OUT / "plane.png", optimize=True)

    back = Image.new("RGBA", (112, 68))
    draw = ImageDraw.Draw(back)
    draw.polygon([(12,14),(85,4),(108,14),(108,54),(85,64),(15,61),(4,49),(4,22)], fill="#a5e8fca8", outline="#e7faff", width=2)
    draw.polygon([(12,14),(85,4),(108,14),(86,23),(16,24)], fill="#e6fbffbf")
    draw.polygon([(4,22),(16,24),(17,59),(5,49)], fill="#75c8ee99")
    back.save(OUT / "ice-back.png", optimize=True)

    front = Image.new("RGBA", (112, 68))
    draw = ImageDraw.Draw(front)
    draw.polygon([(16,24),(86,23),(108,14),(108,54),(85,64),(16,61)], fill="#b6e9fb55", outline="#effdff", width=2)
    draw.polygon([(17,59),(84,62),(107,53),(106,56),(85,65),(16,62)], fill="#c8f3ff")
    draw.polygon([(87,25),(108,15),(108,54),(86,63)], fill="#6abfe77a")
    for points in [[(18,59),(24,49),(30,48),(34,40),(45,40),(50,34),(57,35),(64,24)],
                   [(34,40),(31,34),(25,33),(22,24)],[(45,40),(47,45),(44,50),(48,53)],
                   [(87,63),(84,54),(77,49),(75,43),(67,42)],[(99,20),(97,26),(91,28),(88,36)]]:
        draw.line(points, fill="#f6fdff", width=1)
    for x, y, radius in ((11,18,3),(102,17,4),(90,56,3),(20,59,3)):
        cross(draw, x, y, radius, "#e5fbff", "#fff")
    front.save(OUT / "ice-front.png", optimize=True)

    mark = Image.new("RGBA", (20, 20))
    draw = ImageDraw.Draw(mark)
    draw.polygon([(3,13),(4,11),(7,11),(9,9),(5,7),(5,5),(8,5),(11,7),(14,4),(17,4),(17,7),
                  (14,10),(16,14),(16,16),(14,16),(11,12),(9,14),(9,17),(7,17),(6,14),(4,15)], fill="#fffdf7")
    mark.save(OUT / "mark.png", optimize=True)


def pixel_font():
    # Rows are an original 5-by-7 design. Each occupied cell becomes a square.
    patterns = {
        "A":"01110 11011 11011 11111 11011 11011 11011",
        "B":"11110 11011 11011 11110 11011 11011 11110",
        "C":"01111 11000 11000 11000 11000 11000 01111",
        "D":"11110 11011 11011 11011 11011 11011 11110",
        "E":"11111 11000 11000 11110 11000 11000 11111",
        "F":"11111 11000 11000 11110 11000 11000 11000",
        "G":"01111 11000 11000 11011 11011 11011 01111",
        "H":"11011 11011 11011 11111 11011 11011 11011",
        "I":"111 010 010 010 010 010 111",
        "J":"00111 00011 00011 00011 11011 11011 01110",
        "K":"11011 11011 11110 11100 11110 11011 11011",
        "L":"11000 11000 11000 11000 11000 11000 11111",
        "M":"11011 11111 11111 11011 11011 11011 11011",
        "N":"11011 11011 11111 11111 11011 11011 11011",
        "O":"01110 11011 11011 11011 11011 11011 01110",
        "P":"11110 11011 11011 11110 11000 11000 11000",
        "Q":"01110 11011 11011 11011 11011 11110 01111",
        "R":"11110 11011 11011 11110 11100 11010 11011",
        "S":"01111 11000 11000 01110 00011 00011 11110",
        "T":"11111 00100 00100 00100 00100 00100 00100",
        "U":"11011 11011 11011 11011 11011 11011 01110",
        "V":"11011 11011 11011 11011 11011 01110 00100",
        "W":"11011 11011 11011 11011 11111 11111 11011",
        "X":"11011 11011 01110 00100 01110 11011 11011",
        "Y":"11011 11011 11011 01110 00100 00100 00100",
        "Z":"11111 00011 00110 01100 11000 11000 11111",
    }
    builder = FontBuilder(920, isTTF=True)
    glyphs = {".notdef": TTGlyphPen(None).glyph(), "space": TTGlyphPen(None).glyph()}
    metrics = {".notdef": (500, 0), "space": (330, 0)}
    for character, rows in patterns.items():
        rows = rows.split()
        pen = TTGlyphPen(None)
        for row, cells in enumerate(rows):
            for col, filled in enumerate(cells):
                if filled == "1":
                    x, y = col * 100, (6 - row) * 100
                    pen.moveTo((x, y))
                    pen.lineTo((x, y + 100))
                    pen.lineTo((x + 100, y + 100))
                    pen.lineTo((x + 100, y))
                    pen.closePath()
        glyphs[character] = pen.glyph()
        metrics[character] = ((len(rows[0]) + 1) * 100, 0)

    builder.setupGlyphOrder(list(glyphs))
    builder.setupCharacterMap({32: "space", **{ord(character): character for character in patterns}})
    builder.setupGlyf(glyphs)
    builder.setupHorizontalMetrics(metrics)
    builder.setupHorizontalHeader(ascent=775, descent=-145)
    builder.setupNameTable({"familyName": "Flight Pixel", "styleName": "Regular",
                            "psName": "FlightPixel-Regular", "uniqueFontIdentifier": "FlightPixelOriginal"})
    builder.setupOS2(sTypoAscender=775, sTypoDescender=-145, usWinAscent=775, usWinDescent=145)
    builder.setupPost()
    builder.font.flavor = "woff"
    builder.save(OUT / "flight-pixel.woff")


if __name__ == "__main__":
    clear_scene(False)
    clear_scene(True)
    storm_scene()
    space_scene()
    ice_scene()
    plane_sprite()
    pixel_font()

