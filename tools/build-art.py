"""Build the BGA image sprites in img/ from the publisher's print PDFs (also in img/, not deployed).

Requires Pillow and PyMuPDF:  python -m pip install --user pillow pymupdf
Run from the repo root:       python tools/build-art.py
Then deploy:                  bash tools/deploy-bga.sh img/player-boards.jpg img/power-tiles.jpg img/di-cards.jpg
                              img/acquire-tokens.png img/silver-token.png img/battle-sample.jpg
                              img/fp-tokens.png img/veteran-token.jpg img/statues.png
                              img/storm-blue.png img/storm-brown.png img/map-east-closed.png

Outputs
  img/player-boards.jpg  5 Individual boards (Player Board Front), 720 x 516 each, stacked vertically
                         in player-color order: red, orange/yellow, blue, green, black.
  img/power-tiles.jpg    the 64 Power tiles (Punchboard Front pages 1-3), 8 x 8 grid of 195 x 172,
                         numbered row by row in punchboard order (page, row, column).
  img/di-cards.jpg       printed DI cards visible in the Player Aid, five cards in one row.
  img/acquire-tokens.png printed Acquire tokens (cut from their punchboard surround), four colors in one row;
                         the white token fields are transparent so they sit on the Individual board.
  img/silver-token.png   silver Action token illustration from the rulebook.
  img/battle-sample.jpg  battle card illustration shown in the rulebook (shared prototype art).
  img/fp-tokens.png      Fame Point tokens: Divine, Battle (its back), Pyramid, Temple; 100 x 100 cells.
  img/veteran-token.jpg  one scarab Veteran token.
  img/storm-blue.png     Storm tiles (art: Punchboard Front p4 / p3), each shaped to its City zone on the board.
  img/storm-brown.png
  img/map-east-closed.png grey 'not in play' east bank for 2-3 players (from the rulebook setup diagrams).
  img/statues.png        upright Statue tokens in player-board order (red, yellow, blue, green, black), 86 x 160 cells.
"""
import io
import re

import pymupdf
from PIL import Image, ImageChops, ImageDraw, ImageFilter

BOARD_W, BOARD_H = 720, 516
TILE_W, TILE_H = 195, 172


def board_images(path):
    """Yield (rgb, alpha) for each board page. The art is CMYK JPEG with a grayscale soft mask."""
    doc = pymupdf.open(path)
    for page in doc:
        xref = page.get_images(full=True)[0][0]
        info = doc.extract_image(xref)
        rgb = Image.open(io.BytesIO(info["image"]))
        if rgb.mode == "CMYK":
            rgb = ImageChops.invert(rgb)  # Adobe CMYK JPEGs are stored inverted
        rgb = rgb.convert("RGB")
        smask = info.get("smask") or 0
        alpha = Image.open(io.BytesIO(doc.extract_image(smask)["image"])).convert("L") if smask else None
        yield rgb, alpha


def build_boards():
    boards = list(board_images("img/Kemet Player Board Front.pdf"))
    sheet = Image.new("RGB", (BOARD_W, BOARD_H * len(boards)), (26, 20, 16))
    for i, (rgb, alpha) in enumerate(boards):
        rgb = rgb.resize((BOARD_W, BOARD_H), Image.LANCZOS)
        mask = alpha.resize((BOARD_W, BOARD_H), Image.LANCZOS) if alpha else None
        sheet.paste(rgb, (0, i * BOARD_H), mask)
    sheet.save("img/player-boards.jpg", quality=82, optimize=True, progressive=True)
    print("img/player-boards.jpg", sheet.size)


def runs(n, blank, min_len=40):
    out, start = [], None
    for i in range(n):
        if not blank(i) and start is None:
            start = i
        elif blank(i) and start is not None:
            out.append((start, i))
            start = None
    if start is not None:
        out.append((start, n))
    return [r for r in out if r[1] - r[0] > min_len]


def build_tiles():
    doc = pymupdf.open("img/Kemet Punchboard Front v5.pdf")
    crops = []
    cols = None
    for page in range(3):
        pix = doc[page].get_pixmap(matrix=pymupdf.Matrix(1.5, 1.5))
        im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        g = im.convert("L")
        w, h = g.size
        px = g.load()
        col_runs = runs(w, lambda x: sum(px[x, y] > 245 for y in range(0, h, 2)) / (h / 2) > 0.97)
        if cols is None:
            cols = col_runs  # page 1 has a clean 4-column grid; reuse it for the others
        row_runs = [r for r in runs(h, lambda y: sum(px[x, y] > 245 for x in range(0, w, 2)) / (w / 2) > 0.97) if 200 < r[1] - r[0] < 260]
        for (y0, y1) in row_runs:
            for (x0, x1) in cols:
                crops.append(im.crop((x0, y0, x1, y1)).resize((TILE_W, TILE_H), Image.LANCZOS))
    per_row = 8
    rows = (len(crops) + per_row - 1) // per_row
    sheet = Image.new("RGB", (TILE_W * per_row, TILE_H * rows), (255, 255, 255))
    for i, c in enumerate(crops):
        sheet.paste(c, ((i % per_row) * TILE_W, (i // per_row) * TILE_H))
    sheet.save("img/power-tiles.jpg", quality=82, optimize=True, progressive=True)
    print("img/power-tiles.jpg", sheet.size, len(crops), "tiles")


def pdf_crop(page, bounds, size):
    """Render a print-sheet rectangle at web resolution, then fit it to a sprite cell."""
    pix = page.get_pixmap(matrix=pymupdf.Matrix(3, 3), clip=pymupdf.Rect(*bounds), alpha=False)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples).resize(size, Image.LANCZOS)


def build_cards_and_tokens():
    aid_doc = pymupdf.open("img/B&S Player Aid v DEF EN.pdf")
    aid = aid_doc[4]
    # Prayer, War Fury, Iron Wall, Deadly Wound and Diversion. The prototype's
    # Reinforcement card has no matching face in the provided Player Aid.
    di_rects = [(33, 251, 90, 342), (72, 92, 130, 178), (287, 92, 345, 178),
                (56, 465, 114, 553), (373, 254, 431, 342)]
    di = Image.new("RGB", (120 * len(di_rects), 180), "#f4e4b8")
    for i, rect in enumerate(di_rects):
        di.paste(pdf_crop(aid, rect, (120, 180)), (120 * i, 0))
    di.save("img/di-cards.jpg", quality=87, optimize=True, progressive=True)
    print("img/di-cards.jpg", di.size)

    punch_doc = pymupdf.open("img/Kemet Punchboard Front v5.pdf")
    punch = punch_doc[3]
    # Ruby, Sapphire, Diamond, Onyx: one printed Acquire token of each color. Only the token itself
    # (grey field, gem on its gold bar) is cut out; the gold around it is punchboard waste.
    acquire_rects = [(709.1, 819.8, 745.6, 850.0), (709.6, 675.5, 746.1, 705.8),
                     (629.2, 387.0, 665.7, 417.2), (629.2, 531.2, 665.7, 561.4)]
    acquire = Image.new("RGB", (120 * len(acquire_rects), 100))
    for i, rect in enumerate(acquire_rects):
        acquire.paste(pdf_crop(punch, rect, (120, 100)), (120 * i, 0))
    acquire.save("img/acquire-tokens.png", optimize=True)
    print("img/acquire-tokens.png", acquire.size)

    rules = pymupdf.open("img/kemet rulebook v DEF EN.pdf")
    silver = pdf_crop(rules[4], (262, 124, 284, 146), (128, 128)).convert("RGBA")
    mask = Image.new("L", silver.size, 0)
    ImageDraw.Draw(mask).ellipse((2, 2, 125, 125), fill=255)
    silver.putalpha(mask)
    silver.save("img/silver-token.png", optimize=True)
    print("img/silver-token.png", silver.size)
    # The supplied files show one Battle card face, in the component diagram.
    # Crop its illustration only; the current prototype overlays its own values.
    sample = pdf_crop(rules[2], (522, 526, 559, 562), (260, 190))
    sample.save("img/battle-sample.jpg", quality=88, optimize=True, progressive=True)
    print("img/battle-sample.jpg", sample.size)


def build_score_pieces():
    front = pymupdf.open("img/Kemet Punchboard Front v5.pdf")
    back = pymupdf.open("img/Kemet Punchboard Back v6.pdf")

    # Fame Point tokens, 100 x 100 cells: Divine (square), Battle (square, back of Divine),
    # Pyramid (round), Temple (round). Square tokens are the inner field; the gold is waste.
    size = (100, 100)
    fp = Image.new("RGBA", (100 * 4, 100), (0, 0, 0, 0))
    fp.paste(pdf_crop(front[3], (64.8, 64.8, 104.4, 104.4), size).convert("RGBA"), (0, 0))
    fp.paste(pdf_crop(back[3], (64.8, 64.8, 104.4, 104.4), size).convert("RGBA"), (100, 0))
    disc = Image.new("L", size, 0)
    ImageDraw.Draw(disc).ellipse((1, 1, 98, 98), fill=255)
    for i, rect in ((2, (130.5, 704.0, 198.5, 772.5)), (3, (452.0, 784.5, 520.0, 852.5))):
        token = pdf_crop(front[2], rect, size).convert("RGBA")
        token.putalpha(disc)
        fp.paste(token, (100 * i, 0), token)
    fp.save("img/fp-tokens.png", optimize=True)
    print("img/fp-tokens.png", fp.size)

    veteran = pdf_crop(front[4], (741.5, 58, 797.5, 140), (80, 118))
    veteran.save("img/veteran-token.jpg", quality=86, optimize=True)
    print("img/veteran-token.jpg", veteran.size)

    # Statue tokens in player-board order (red, yellow, blue, green, black), standing upright in
    # 86 x 160 cells, cut on their rounded outline. Only the green statue stands on the sheet; the
    # others lie on their side, so each is turned head-up (head left: clockwise, head right: anticlockwise).
    rects = [((35.7, 381.5, 157.7, 444.8), -90), ((403.2, 381.5, 525.2, 444.8), -90), ((280.1, 381.5, 402.1, 444.8), 90),
             ((534.9, 361.5, 599.7, 483.0), 0), ((158.4, 381.5, 279.4, 444.8), -90)]
    stadium = Image.new("L", (344, 640), 0)
    ImageDraw.Draw(stadium).rounded_rectangle((2, 2, 341, 637), radius=170, fill=255)
    stadium = stadium.resize((86, 160), Image.LANCZOS)
    statues = Image.new("RGBA", (86 * 5, 160), (0, 0, 0, 0))
    for i, (rect, turn) in enumerate(rects):
        token = pdf_crop(front[3], rect, (86, 160) if turn == 0 else (160, 86))
        if turn:
            token = token.rotate(turn, expand=True)
        token = token.convert("RGBA")
        token.putalpha(stadium)
        statues.paste(token, (86 * i, 0), token)
    statues.save("img/statues.png", optimize=True)
    print("img/statues.png", statues.size)


def build_map_overlays():
    """Storm tiles and the grey 'not in play' area of the Kemet board, from the rulebook's player-count setups."""
    front = pymupdf.open("img/Kemet Punchboard Front v5.pdf")
    # Blue Storm (West Middle City: 2 and 4 players) and brown Storm (East Middle City: 4 and 5 players).
    rules = pymupdf.open("img/kemet rulebook v DEF EN.pdf")
    # The rulebook's setup diagrams: 259 x 316 thumbnails of the Kemet board for 2, 3, 4 and 5 players.
    thumbs = {players: Image.open(io.BytesIO(rules.extract_image(xref)["image"])).convert("RGB")
              for players, xref in ((2, 199), (3, 201), (4, 203), (5, 205))}

    # Storm tiles cover one City zone exactly: the zone is traced on our board art (inside its white
    # zone lines and the river), with the Storm outline from the rulebook diagram as an outer limit
    # where a line has a gap. It is filled with the Storm art from the punchboard.
    board = Image.open("img/prototype-board.jpg").convert("RGB")
    bw, bh = board.size
    px = board.load()

    def grow(mask, k):
        return mask.filter(ImageFilter.MaxFilter(k))

    lines = Image.new("L", board.size, 0)
    water = Image.new("L", board.size, 0)
    lp, wp = lines.load(), water.load()
    for y in range(bh):
        for x in range(bw):
            r, g, b = px[x, y]
            lo, hi = min(r, g, b), max(r, g, b)
            if lo > 190 and hi - lo < 60:
                lp[x, y] = 255
            if b > r + 15 and g > r:
                wp[x, y] = 255
    barrier = ImageChops.lighter(grow(lines, 29), grow(water, 15))

    def rulebook_outline(players, roi):
        region = thumbs[players].crop(roi)
        r, g, b = region.split()
        red = ImageChops.subtract(r.point(lambda v: 255 if v > 160 else 0),
                                  ImageChops.lighter(g.point(lambda v: 255 if v >= 80 else 0), b.point(lambda v: 255 if v >= 80 else 0)))
        shape = red.filter(ImageFilter.MaxFilter(3))
        ImageDraw.floodfill(shape, (0, 0), 128)
        full = Image.new("L", thumbs[players].size, 0)
        full.paste(shape.point(lambda v: 0 if v == 128 else 255), roi[:2])
        return full.resize(board.size, Image.BILINEAR).point(lambda v: 255 if v > 100 else 0).filter(ImageFilter.MaxFilter(41))

    def zone(seed, limit):
        allowed = ImageChops.multiply(limit, ImageChops.invert(barrier))
        ap = allowed.load()
        sx, sy = min(((x, y) for y in range(seed[1] - 40, seed[1] + 41) for x in range(seed[0] - 40, seed[0] + 41) if ap[x, y]),
                     key=lambda p: (p[0] - seed[0]) ** 2 + (p[1] - seed[1]) ** 2)
        ImageDraw.floodfill(allowed, (sx, sy), 128)
        filled = allowed.point(lambda v: 255 if v == 128 else 0)
        # Back out to the zone lines (not into the river), then fill the holes left by buildings.
        filled = ImageChops.multiply(grow(filled, 23), ImageChops.invert(water))
        outside = ImageChops.invert(filled)
        ImageDraw.floodfill(outside, (0, 0), 128)
        return outside.point(lambda v: 0 if v == 128 else 255).filter(ImageFilter.GaussianBlur(1.5))

    scale = 0.6  # storm images at 0.6 x Kemet board pixels
    for name, players, roi, seed, art_page, art_rect in (
            ("blue", 2, (30, 140, 150, 260), (520, 1060), 4, (80, 570, 630, 990)),     # West Middle City: 2 and 4 players
            ("brown", 5, (120, 90, 230, 210), (900, 800), 3, (50, 500, 600, 1025))):   # East Middle City: 4 and 5 players
        mask = zone(seed, rulebook_outline(players, roi))
        box = mask.getbbox()
        size = (round((box[2] - box[0]) * scale), round((box[3] - box[1]) * scale))
        art = pdf_crop(front[art_page], art_rect, size).convert("RGBA")
        art.putalpha(mask.crop(box).resize(size, Image.LANCZOS))
        art.save(f"img/storm-{name}.png", optimize=True)
        print(f"img/storm-{name}.png", size, "board box", box)

    # 2-3 players: the east bank is grey: where the 3-player diagram differs from the 5-player one.
    diff = ImageChops.difference(thumbs[3], thumbs[5]).convert("L").point(lambda v: 255 if v > 23 else 0)
    pad = 12  # replicate the edges so the clean-up filters do not erode the board border
    padded = Image.new("L", (diff.width + 2 * pad, diff.height + 2 * pad))
    padded.paste(diff.resize((diff.width + 2 * pad, diff.height + 2 * pad)), (0, 0))
    padded.paste(diff, (pad, pad))
    mask = padded.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(5))
    mask = mask.crop((pad, pad, pad + diff.width, pad + diff.height)).point(lambda v: 255 if v > 127 else 0)
    # Solid grey: everything not connected to the west bank (left edge) is out of play, so light spots
    # where the two diagrams happen to match do not show through.
    west = mask.copy()
    ImageDraw.floodfill(west, (2, diff.height // 2), 128)
    mask = west.point(lambda v: 0 if v == 128 else 255)
    mask = mask.resize((690, 850), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2))
    grey = Image.new("RGBA", mask.size, (58, 60, 58, 0))
    grey.putalpha(mask.point(lambda v: int(v * 0.78)))
    grey.save("img/map-east-closed.png", optimize=True)
    print("img/map-east-closed.png", grey.size)


if __name__ == "__main__":
    build_boards()
    build_tiles()
    build_cards_and_tokens()
    build_score_pieces()
    build_map_overlays()
