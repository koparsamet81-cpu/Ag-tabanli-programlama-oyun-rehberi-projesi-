"""Nano crop farm — exact Crop_Farm / dogru.mp4 schematic.

3x4x4 layout from the Bloxelizer schematic: dirt + water + farmland,
3 inward dispensers, stone-brick stair + lever, stone shell, piston,
observer facing down, redstone on the roof. Fixed isometric camera,
real Minecraft textures, block-by-block. No HUD.
"""

from __future__ import annotations

import sys
import zipfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

import render_video as rv

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "output"
OUT_MP4 = OUT_DIR / "nanocropolurins.mp4"
PREVIEW_PNG = OUT_DIR / "nanocropolurins.png"

# Dark schematic-viewer look (dogru.mp4), fixed isometric.
rv.W, rv.H = 1280, 720
rv.YAW = 0.62
rv.SCALE = 92.0
rv.BLOCK_H = 102.0
rv.V_SQUASH = 0.52
rv.BG = np.array([48, 54, 64], np.float32)

W, H = rv.W, rv.H
FPS = rv.FPS
HOLD = 7
PAUSE = 14
HOLD_END = 90

OPAQUE = {
    "dirt", "farmland", "stone", "stairs",
    "disp_east", "disp_west", "disp_south",
    "piston", "observer",
}


def load():
    z = zipfile.ZipFile(rv.JAR)
    tex = {
        "stone": rv.load_tex(z, "stone.png"),
        "bricks": rv.load_tex(z, "stone_bricks.png"),
        "dirt": rv.load_tex(z, "dirt.png"),
        "farm_top": rv.load_tex(z, "farmland_moist.png"),
        "disp_front": rv.load_tex(z, "dispenser_front.png"),
        "furnace_side": rv.load_tex(z, "furnace_side.png"),
        "furnace_top": rv.load_tex(z, "furnace_top.png"),
        "obs_front": rv.load_tex(z, "observer_front.png"),
        "obs_side": rv.load_tex(z, "observer_side.png"),
        "obs_top": rv.load_tex(z, "observer_top.png"),
        "obs_back": rv.load_tex(z, "observer_back.png"),
        "piston_top": rv.load_tex(z, "piston_top.png"),
        "piston_side": rv.load_tex(z, "piston_side.png"),
        "piston_bottom": rv.load_tex(z, "piston_bottom.png"),
        "lever": rv.load_tex(z, "lever.png"),
        "cobble": rv.load_tex(z, "cobblestone.png"),
    }
    still = rv.load_tex(z, "water_still.png")[:16, :16]
    tex["water"] = rv.tint_gray(still, rv.WATER_TINT, alpha=np.full((16, 16, 1), 220, np.uint8))
    dust = np.rot90(rv.load_tex(z, "redstone_dust_line0.png"), 1)
    tex["dust_x"] = rv.tint_gray(dust, rv.REDSTONE_TINT)
    tex["dust_z"] = rv.tint_gray(rv.load_tex(z, "redstone_dust_line0.png"), rv.REDSTONE_TINT)
    tex["dust_dot"] = rv.tint_gray(rv.load_tex(z, "redstone_dust_dot.png"), rv.REDSTONE_TINT)
    wire = np.zeros((4, 4, 4), np.uint8)
    wire[:, :] = (232, 32, 32, 255)
    tex["wire"] = wire
    z.close()
    side = tex["piston_side"]
    tex["piston_side_south"] = side
    tex["piston_side_north"] = np.rot90(side, 2)
    tex["piston_side_east"] = np.rot90(side, 3)
    tex["piston_side_west"] = np.rot90(side, 1)
    return tex


def placements():
    """Coords remapped from schematic so stairs face the camera (+z).

    Schematic (W=3,H=4,L=4): x_r=x-1, z_r=3-z. Facings flipped on Z.
    (x, z, y, kind, phase)
    """
    b = []
    add = b.append

    # Phase 0 — dirt platform
    for x, z in (
        (-1, 3), (0, 3), (1, 3),
        (-1, 2), (1, 2),
        (-1, 1), (1, 1),
        (0, 0),
    ):
        add((x, z, 0, "dirt", 0))

    # Phase 1 — water + farmland
    add((0, 1, 0, "water", 1))
    add((0, 2, 0, "farmland", 1))

    # Phase 2 — three dispensers aimed at the crop
    add((-1, 2, 1, "disp_east", 2))   # faces +x into farmland
    add((1, 2, 1, "disp_west", 2))    # faces -x into farmland
    add((0, 1, 1, "disp_south", 2))   # faces +z into farmland

    # Phase 3 — front stair, lever on west dispenser, side dust
    add((0, 3, 1, "stairs", 3))
    add((1, 3, 1, "lever", 3))
    add((1, 1, 1, "redstone", 3))

    # Phase 4 — stone shell + piston (head toward camera) + observer down
    add((-1, 2, 2, "stone", 4))
    add((1, 2, 2, "stone", 4))
    add((-1, 1, 2, "stone", 4))
    add((1, 1, 2, "stone", 4))
    add((0, 2, 2, "piston", 4))
    add((0, 1, 2, "observer", 4))

    # Phase 5 — roof redstone
    for x, z in ((-1, 2), (1, 2), (-1, 1), (0, 1), (1, 1)):
        add((x, z, 3, "redstone", 5))

    return b


def draw(canvas, items, tex, P):
    occ = {(x, z, y): k for x, z, y, k, _ph in items if k in OPAQUE}

    def hidden(nx, nz, ny):
        return occ.get((nx, nz, ny)) in OPAQUE

    def blit_masked(img, quad, shade):
        if img is None or len(quad) != 4:
            return
        xs = [p[0] for p in quad]
        ys = [p[1] for p in quad]
        minx = max(0, int(np.floor(min(xs))) - 1)
        miny = max(0, int(np.floor(min(ys))) - 1)
        maxx = min(W, int(np.ceil(max(xs))) + 1)
        maxy = min(H, int(np.ceil(max(ys))) + 1)
        bw, bh = maxx - minx, maxy - miny
        if bw < 2 or bh < 2:
            return
        th, tw = img.shape[:2]
        src = np.array([[0, 0], [tw - 1, 0], [tw - 1, th - 1], [0, th - 1]], np.float32)
        dst = np.array([[p[0] - minx, p[1] - miny] for p in quad], np.float32)
        acc = np.zeros((bh, bw, 4), np.float32)
        for idxs in ((0, 1, 2), (0, 2, 3)):
            matrix = cv2.getAffineTransform(src[list(idxs)], dst[list(idxs)])
            warped = cv2.warpAffine(
                img, matrix, (bw, bh),
                flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0),
            )
            mask = np.zeros((bh, bw), np.uint8)
            cv2.fillConvexPoly(mask, np.int32(dst[list(idxs)]), 255)
            sel = mask > 0
            acc[sel] = np.maximum(acc[sel], warped.astype(np.float32)[sel])
        alpha = acc[:, :, 3:4] / 255.0
        rgb = acc[:, :, :3] * shade
        region = canvas[miny:maxy, minx:maxx]
        canvas[miny:maxy, minx:maxx] = rgb * alpha + region * (1.0 - alpha)

    def oquad(a, top_a, b, top_b):
        sa, sb = P(*a), P(*b)
        if sa[0] <= sb[0]:
            return [P(*top_a), P(*top_b), P(*b), P(*a)]
        return [P(*top_b), P(*top_a), P(*a), P(*b)]

    def vface(img, a, top_a, b, top_b, shade):
        blit_masked(img, oquad(a, top_a, b, top_b), shade)

    def topface(img, x0, z0, x1, z1, y, shade=1.0):
        # Texture top points north (-z), matching Minecraft's up face.
        blit_masked(img, [P(x0, y, z0), P(x1, y, z0), P(x1, y, z1), P(x0, y, z1)], shade)

    def cube(x, z, y, faces, y0=None, y1=None, x0=None, x1=None, z0=None, z1=None):
        if y0 is None:
            y0 = y
        if y1 is None:
            y1 = y + 1
        if x0 is None:
            x0 = x
        if x1 is None:
            x1 = x + 1
        if z0 is None:
            z0 = z
        if z1 is None:
            z1 = z + 1
        full = (x1 - x0) > 0.99 and (z1 - z0) > 0.99 and (y1 - y0) > 0.99
        if (not full or not hidden(x, z + 1, y)) and "s" in faces:
            vface(faces["s"], (x0, y0, z1), (x0, y1, z1), (x1, y0, z1), (x1, y1, z1), 0.90)
        if (not full or not hidden(x + 1, z, y)) and "e" in faces:
            vface(faces["e"], (x1, y0, z0), (x1, y1, z0), (x1, y0, z1), (x1, y1, z1), 0.64)
        if (not full or not hidden(x - 1, z, y)) and "w" in faces:
            vface(faces["w"], (x0, y0, z0), (x0, y1, z0), (x0, y0, z1), (x0, y1, z1), 0.76)
        if (not full or not hidden(x, z - 1, y)) and "n" in faces:
            vface(faces["n"], (x0, y0, z0), (x0, y1, z0), (x1, y0, z0), (x1, y1, z0), 0.70)
        if (not full or not hidden(x, z, y + 1)) and "u" in faces:
            topface(faces["u"], x0, z0, x1, z1, y1, 1.0)
        if (not full or not hidden(x, z, y - 1)) and "d" in faces:
            topface(faces["d"], x0, z0, x1, z1, y0, 0.55)

    side = tex["furnace_side"]
    top = tex["furnace_top"]
    bricks = tex["bricks"]

    for x, z, y, kind, _ph in items:
        if kind == "dirt":
            cube(x, z, y, {k: tex["dirt"] for k in "nsewud"})
        elif kind == "stone":
            cube(x, z, y, {k: tex["stone"] for k in "nsewud"})
        elif kind == "farmland":
            cube(x, z, y, {
                "u": tex["farm_top"], "d": tex["dirt"],
                "n": tex["dirt"], "s": tex["dirt"], "e": tex["dirt"], "w": tex["dirt"],
            }, y1=y + 0.9375)
        elif kind == "water":
            cube(x, z, y, {k: tex["water"] for k in "nsewud"}, y1=y + 0.9)
        elif kind == "disp_east":
            cube(x, z, y, {"e": tex["disp_front"], "w": side, "n": side, "s": side, "u": top, "d": top})
        elif kind == "disp_west":
            cube(x, z, y, {"w": tex["disp_front"], "e": side, "n": side, "s": side, "u": top, "d": top})
        elif kind == "disp_south":
            cube(x, z, y, {"s": tex["disp_front"], "n": side, "e": side, "w": side, "u": top, "d": top})
        elif kind == "observer":
            # facing=down (model x:90): red-dot output on top, arrow texture on N/S.
            side_rot = np.rot90(tex["obs_side"], 1)
            cube(x, z, y, {
                "u": tex["obs_back"], "d": tex["obs_front"],
                "n": tex["obs_top"], "s": tex["obs_top"],
                "e": side_rot, "w": side_rot,
            })
        elif kind == "piston":
            # Head toward the camera (+z). Wood lip of the side texture stays on that edge.
            side_top = np.rot90(tex["piston_side"], 2)
            side_vert = np.rot90(tex["piston_side"], 1)
            cube(x, z, y, {
                "s": tex["piston_top"], "n": tex["piston_bottom"],
                "u": side_top, "d": side_top,
                "e": side_vert, "w": side_vert,
            })
        elif kind == "stairs":
            # Low edge toward the camera, tall half toward the farm. Brick scale matches a full face.
            low = bricks[8:]
            high = bricks[:8]
            cube(x, z, y, {"n": low, "s": low, "e": low, "w": low, "u": bricks}, y1=y + 0.5)
            cube(x, z, y, {"n": high, "s": high, "e": high, "w": high},
                 y0=y + 0.5, y1=y + 1.0, z0=z, z1=z + 0.5)
            topface(high, x, z, x + 1, z + 0.5, y + 1.0, 1.0)
        elif kind == "redstone":
            top_y = float(y) + 0.06
            dust_here = {(ix, iz, iy) for ix, iz, iy, k, _ in items if k == "redstone"}
            n = (x, z - 1, y) in dust_here
            s = (x, z + 1, y) in dust_here
            e = (x + 1, z, y) in dust_here
            w = (x - 1, z, y) in dust_here
            wire = tex["wire"]
            along_z = (n or s) and not (e or w)
            along_x = (e or w) and not (n or s)
            if along_z or not along_x:
                topface(wire, x + 0.38, z + 0.04, x + 0.62, z + 0.96, top_y)
            if along_x or not along_z:
                topface(wire, x + 0.04, z + 0.38, x + 0.96, z + 0.62, top_y)
        elif kind == "lever":
            # On the camera face of the west dispenser.
            z1 = 3.02
            vface(tex["cobble"], (1.28, 1.28, z1), (1.28, 1.74, z1), (1.72, 1.28, z1), (1.72, 1.74, z1), 0.95)
            vface(tex["lever"], (1.42, 1.12, z1 + 0.05), (1.42, 1.95, z1 + 0.05),
                  (1.58, 1.12, z1 + 0.05), (1.58, 1.95, z1 + 0.05), 1.0)


def offset_of(items):
    pts = []
    for x, z, y, _k, _p in items:
        for dx, dy, dz in ((0, 0, 0), (1, 1, 1)):
            pts.append(rv.project(x + dx, y + dy, z + dz))
    cx = (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2
    cy = (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2
    return W / 2 - cx, H / 2 - cy + 8


def render(items, tex, origin):
    canvas = np.zeros((H, W, 3), np.float32)
    canvas[:] = rv.BG
    ox, oy = origin

    def P(x, y, z):
        sx, sy = rv.project(x, y, z)
        return sx + ox, sy + oy

    ordered = sorted(items, key=lambda it: rv.depth_of(it[0], it[2], it[1]))
    draw(canvas, ordered, tex, P)
    return np.clip(canvas, 0, 255).astype(np.uint8)


def main():
    preview_only = "preview" in sys.argv
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tex = load()
    items = placements()
    origin = offset_of(items)
    print(f"blocks={len(items)}")
    if preview_only:
        img = render(items, tex, origin)
        Image.fromarray(img).save(PREVIEW_PNG)
        print("preview", PREVIEW_PNG)
        return

    writer = cv2.VideoWriter(str(OUT_MP4), cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
    visible = []
    last = None
    for x, z, y, kind, phase in items:
        if last is not None and phase != last:
            frame = render(visible, tex, origin)
            bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            for _ in range(PAUSE):
                writer.write(bgr)
        visible.append((x, z, y, kind, phase))
        frame = render(visible, tex, origin)
        bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        for _ in range(HOLD):
            writer.write(bgr)
        last = phase
    end = render(visible, tex, origin)
    Image.fromarray(end).save(PREVIEW_PNG)
    bgr = cv2.cvtColor(end, cv2.COLOR_RGB2BGR)
    for _ in range(HOLD_END):
        writer.write(bgr)
    writer.release()
    print("done", OUT_MP4, OUT_MP4.stat().st_size)


if __name__ == "__main__":
    main()
