"""Iron farm from the Bloxelizer prefab, sugar-cane video style.

Layer by layer, fixed camera, real Minecraft textures. No villagers.
Outer water blocks are sources. The rest flows toward the center.
"""

from __future__ import annotations

import io
import json
import math
import sys
import zipfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

import render_video as rv

ROOT = Path(__file__).resolve().parents[2]
PREFAB = Path(r"c:\Users\samet\Downloads\Iron_Farm_3_4kh_Bloxelizer.prefab.json")
OUT_DIR = ROOT / "output"
OUT_MP4 = OUT_DIR / "iron-farm-clean.mp4"
PREVIEW_PNG = OUT_DIR / "iron-farm-preview.png"

rv.W, rv.H = 1920, 1080
rv.YAW = 0.52
rv.SCALE = 23.0
rv.BLOCK_H = 13.0
rv.V_SQUASH = 0.44

W, H = rv.W, rv.H
FPS = rv.FPS
HOLD = 1
PAUSE = 12
HOLD_END = 66

# Full cubes hide the faces they touch. Partial shapes do not.
FULL = {"stone_bricks", "iron", "stone", "soul_sand", "chest"}
FLUID = {"water", "water_source", "lava"}


def load_entity(z: zipfile.ZipFile, name: str) -> np.ndarray:
    im = Image.open(io.BytesIO(z.read(name))).convert("RGBA")
    return np.array(im)


def closed_gate_texture(planks: np.ndarray, log: np.ndarray) -> np.ndarray:
    """A shut fence gate: posts and rails across the opening."""
    tex = np.zeros((16, 16, 4), np.uint8)
    tex[:, 0:3] = log[:, 0:3]
    tex[:, 13:16] = log[:, 13:16]
    for row0, row1 in ((1, 5), (6, 10), (11, 15)):
        tex[row0:row1, 2:14] = planks[row0:row1, 2:14]
    return tex


def build_textures():
    z = zipfile.ZipFile(rv.JAR)
    bricks = rv.load_tex(z, "stone_bricks.png")
    iron = rv.load_tex(z, "iron_block.png")
    soul = rv.load_tex(z, "soul_sand.png")
    stone = rv.load_tex(z, "stone.png")
    glass = rv.load_tex(z, "glass.png")
    oak = rv.load_tex(z, "oak_planks.png")
    log = rv.load_tex(z, "oak_log.png")
    bed_top = rv.load_tex(z, "red_bed_head_up.png")
    bed_side = rv.load_tex(z, "red_bed_head_east.png")
    fire = rv.load_tex(z, "campfire_log_lit.png")

    still = rv.load_tex(z, "water_still.png")[:16, :16]
    flow = rv.load_tex(z, "water_flow.png")[:32, :32].astype(np.float32)
    # The raw flow frame is a faint gray. Stretch it so the current reads clearly.
    band = flow[:, :, 0:1]
    flow[:, :, 0:3] = np.clip((band - 150.0) * 3.0 + 150.0, 0, 255)
    flow = flow.astype(np.uint8)
    water = rv.tint_gray(still, rv.WATER_TINT, alpha=np.full((16, 16, 1), 235, np.uint8))
    flow_t = rv.tint_gray(flow, rv.WATER_TINT, alpha=np.full((32, 32, 1), 230, np.uint8))
    lava = rv.load_tex(z, "lava_still.png")[:16, :16]
    if lava[:, :, 0].mean() <= lava[:, :, 2].mean() + 25:
        lava = rv.tint_gray(lava, np.array([255, 118, 24], np.float32))

    chest = load_entity(z, "assets/minecraft/textures/entity/chest/normal.png")
    chest_front = chest[33:43, 14:28]
    chest_top = chest[14:19, 14:28]
    z.close()

    def box(top, side):
        return {"top": top, "side": side, "front": side, "back": side}

    stair_upper = {"top": bricks, "side": bricks[:8], "front": bricks[:8], "back": bricks[:8]}
    stair_lower = {"top": bricks, "side": bricks[8:], "front": bricks[8:], "back": bricks[8:]}
    gate = closed_gate_texture(oak, log)

    return {
        "stone_bricks": box(bricks, bricks),
        "wall": box(bricks, bricks),
        "stair_upper": stair_upper,
        "stair_lower": stair_lower,
        "slab": box(bricks, bricks),
        "iron": box(iron, iron),
        "stone": box(stone, stone),
        "soul_sand": box(soul, soul),
        "glass": box(glass, glass),
        "gate": box(gate, gate),
        "bed": {"top": bed_top, "side": bed_side, "front": bed_side, "back": bed_side},
        "brazier": box(fire, oak),
        "chest": {"top": chest_top, "side": chest_front, "front": chest_front, "back": chest_front},
        "water_source": box(water, water),
        "water": box(flow_t, water),
        "lava": box(lava, lava),
    }


def stair_parts(rotation: int, inverted: bool):
    """Two boxes. The vertical texture half matches a full stone-brick face."""
    rot = int(rotation or 0) % 4
    if inverted:
        parts = [((0.0, 1.0, 0.5, 1.0, 0.0, 1.0), "upper")]
        y0, y1, half = 0.0, 0.5, "lower"
    else:
        parts = [((0.0, 1.0, 0.0, 0.5, 0.0, 1.0), "lower")]
        y0, y1, half = 0.5, 1.0, "upper"
    step = {
        0: (0.0, 1.0, y0, y1, 0.0, 0.5),
        1: (0.5, 1.0, y0, y1, 0.0, 1.0),
        2: (0.0, 1.0, y0, y1, 0.5, 1.0),
        3: (0.0, 0.5, y0, y1, 0.0, 1.0),
    }[rot]
    parts.append((step, half))
    return parts


def classify(block: dict) -> tuple:
    name = block["name"]
    rot = int(block.get("rotation") or 0)
    if "Stairs" in name:
        return ("stair", rot, "Inverted" in name)
    if "Half" in name:
        return ("slab", rot == 8)
    if "Fence_Gate" in name or "Gate" in name:
        return ("gate",)
    if "Bed" in name:
        return ("bed", rot % 4)
    if "Brazier" in name:
        return ("brazier",)
    if "Chest" in name:
        return ("chest",)
    if "Brick_Wall" in name:
        return ("wall",)
    if "Brick_Smooth" in name or "Concrete" in name:
        return ("stone_bricks",)
    if "Permafrost" in name or "Ice" in name:
        return ("glass",)
    if "Iron" in name:
        return ("iron",)
    if "Sand" in name:
        return ("soul_sand",)
    return ("stone",)


def placements(data: dict) -> list:
    blocks = data["blocks"]
    fluids = data["fluids"]
    gate_pos = {(b["x"], b["y"], b["z"]) for b in blocks if "Gate" in b["name"]}

    items = []
    for b in blocks:
        kind = classify(b)
        x, y, z = int(b["x"]), int(b["y"]), int(b["z"])
        items.append([y, z, x, kind, None, None])

    sheets: dict[int, list[tuple[int, int]]] = {}
    for f in fluids:
        if str(f["name"]).startswith("Water"):
            sheets.setdefault(int(f["y"]), []).append((int(f["x"]), int(f["z"])))
    centers = {}
    maxdist = {}
    for y, pts in sheets.items():
        cx = sum(p[0] for p in pts) / len(pts)
        cz = sum(p[1] for p in pts) / len(pts)
        centers[y] = (cx, cz)
        maxdist[y] = max(abs(px - cx) + abs(pz - cz) for px, pz in pts) or 1.0

    for f in fluids:
        x, y, z = int(f["x"]), int(f["y"]), int(f["z"])
        if f["name"] == "Water_Source":
            items.append([y, z, x, ("water_source",), None, 0.94])
        elif f["name"] == "Water":
            cx, cz = centers[y]
            dist = abs(x - cx) + abs(z - cz)
            t = dist / maxdist[y]
            # Sources stay high. Flowing water drops toward the middle of the sheet.
            height = 0.36 + 0.48 * t
            items.append([y, z, x, ("water",), (cx - x, cz - z), height])
        elif f["name"] in ("Lava_Source", "Lava"):
            items.append([y, z, x, ("lava",), None, 0.85])

    def gate_axis(x, y, z):
        nx = (x + 1, y, z) in gate_pos or (x - 1, y, z) in gate_pos
        nz = (x, y, z + 1) in gate_pos or (x, y, z - 1) in gate_pos
        if nx and nz:
            return "both"
        if nx:
            return "x"
        if nz:
            return "z"
        return "x"

    for it in items:
        if it[3][0] == "gate":
            it[3] = ("gate", gate_axis(it[2], it[0], it[1]))

    # The prefab leaves the four corners of each gate run empty, so the ring
    # looks open. A closed corner panel joins the two ends.
    by_y = {}
    for it in items:
        if it[3][0] == "gate":
            by_y.setdefault(it[0], set()).add((it[2], it[1]))
    for y, cells in by_y.items():
        seen = set()
        for x, z in cells:
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                seen.add((x + dx, z + dz))
        for x, z in seen:
            if (x, z) in cells:
                continue
            nx = int((x + 1, z) in cells) + int((x - 1, z) in cells)
            nz = int((x, z + 1) in cells) + int((x, z - 1) in cells)
            if nx == 1 and nz == 1:
                items.append([y, z, x, ("gate", "both"), None, None])

    sin_y, cos_y = math.sin(rv.YAW), math.cos(rv.YAW)
    items.sort(key=lambda it: (it[0], sin_y * it[2] + cos_y * it[1], it[2]))
    return items


def wall_boxes(x, y, z, walls: set):
    # Same thickness and full height, so neighbouring walls meet with no gap.
    post = (x + 0.25, x + 0.75, y, y + 1.0, z + 0.25, z + 0.75)
    boxes = [post]
    arms = {
        (1, 0): (x + 0.75, x + 1.0, y, y + 1.0, z + 0.25, z + 0.75),
        (-1, 0): (x, x + 0.25, y, y + 1.0, z + 0.25, z + 0.75),
        (0, 1): (x + 0.25, x + 0.75, y, y + 1.0, z + 0.75, z + 1.0),
        (0, -1): (x + 0.25, x + 0.75, y, y + 1.0, z, z + 0.25),
    }
    for (dx, dz), box in arms.items():
        if (x + dx, y, z + dz) in walls:
            boxes.append(box)
    return boxes


def bounds_for(kind, x, y, z, walls, height) -> list[tuple]:
    name = kind[0]
    if name == "slab":
        upper = kind[1]
        return [(x, x + 1, y + (0.5 if upper else 0.0), y + (1.0 if upper else 0.5), z, z + 1, "slab")]
    if name == "stair":
        out = []
        for (a, b, c, d, e, f), half in stair_parts(kind[1], kind[2]):
            out.append((x + a, x + b, y + c, y + d, z + e, z + f, half))
        return out
    if name == "gate":
        axis = kind[1]
        boxes = []
        if axis in ("x", "both"):
            boxes.append((x - 0.02, x + 1.02, y, y + 1.0, z + 0.375, z + 0.625, "gate"))
        if axis in ("z", "both"):
            boxes.append((x + 0.375, x + 0.625, y, y + 1.0, z - 0.02, z + 1.02, "gate"))
        return boxes
    if name == "bed":
        return [(x, x + 1, y, y + 0.5625, z, z + 1, "bed")]
    if name == "brazier":
        return [(x + 0.15, x + 0.85, y, y + 0.45, z + 0.15, z + 0.85, "brazier")]
    if name == "wall":
        return [(*box, "wall") for box in wall_boxes(x, y, z, walls)]
    if name in FLUID:
        h = height if height is not None else 0.9
        return [(x, x + 1, y, y + h, z, z + 1, name)]
    return [(x, x + 1, y, y + 1, z, z + 1, name)]


def blit_quad(canvas, tex, quad, shade):
    if tex is None or tex.size == 0 or len(quad) != 4:
        return
    xs = [p[0] for p in quad]
    ys = [p[1] for p in quad]
    minx = max(0, int(math.floor(min(xs))) - 1)
    miny = max(0, int(math.floor(min(ys))) - 1)
    maxx = min(W, int(math.ceil(max(xs))) + 1)
    maxy = min(H, int(math.ceil(max(ys))) + 1)
    bw, bh = maxx - minx, maxy - miny
    if bw <= 1 or bh <= 1:
        return

    th, tw = tex.shape[:2]
    src = np.array([[0, 0], [tw - 1, 0], [tw - 1, th - 1]], np.float32)
    dst = np.array([[quad[i][0] - minx, quad[i][1] - miny] for i in (0, 1, 2)], np.float32)
    matrix = cv2.getAffineTransform(src, dst)
    warped = cv2.warpAffine(
        tex, matrix, (bw, bh),
        flags=cv2.INTER_NEAREST,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(0, 0, 0, 0),
    )
    if warped.ndim != 3 or warped.shape[2] < 4:
        return
    poly = np.array([[p[0] - minx, p[1] - miny] for p in quad], np.int32)
    mask = np.zeros((bh, bw), np.uint8)
    cv2.fillConvexPoly(mask, poly, 255)
    alpha = (warped[:, :, 3:4] / 255.0) * (mask[:, :, None] / 255.0)
    rgb = warped[:, :, :3] * shade
    region = canvas[miny:maxy, minx:maxx]
    canvas[miny:maxy, minx:maxx] = rgb * alpha + region * (1.0 - alpha)


def flow_top(tex, flow):
    if flow is None:
        return tex
    dx, dz = flow
    # Texture-down points toward +z. Turn that edge toward the center.
    if abs(dx) > abs(dz):
        return np.rot90(tex, 1 if dx > 0 else 3)
    if dz < 0:
        return np.rot90(tex, 2)
    return tex


def draw_box(canvas, texset, box, occ, heights, flow, P, self_kind, cell):
    x0, x1, y0, y1, z0, z1, _tag = box
    ix, iy, iz = cell
    my_top = y1 - iy

    def hidden(nx, ny, nz) -> bool:
        other = occ.get((nx, ny, nz))
        if other is None:
            return False
        if self_kind in ("water", "water_source"):
            if other in FULL or other == "lava":
                return True
            if other in ("water", "water_source"):
                if ny != iy:
                    return True
                # A shorter neighbour stays visible, so the stream can step down.
                return heights.get((nx, ny, nz), 1.0) + 0.02 >= my_top
            return False
        if self_kind == "lava":
            return other in FULL or other == "lava"
        if self_kind == "glass":
            return other in FULL
        return other in FULL

    specs = []
    if not hidden(ix, iy, iz + 1):
        specs.append((texset["front"], [(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], 0.90))
    if not hidden(ix + 1, iy, iz):
        specs.append((texset["side"], [(x1, y1, z1), (x1, y1, z0), (x1, y0, z0), (x1, y0, z1)], 0.64))
    if not hidden(ix - 1, iy, iz):
        specs.append((texset["side"], [(x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x0, y0, z0)], 0.76))
    if not hidden(ix, iy, iz - 1):
        specs.append((texset["back"], [(x1, y1, z0), (x0, y1, z0), (x0, y0, z0), (x1, y0, z0)], 0.70))
    if not hidden(ix, iy + 1, iz):
        top = flow_top(texset["top"], flow if self_kind == "water" else None)
        specs.append((top, [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], 1.0))
    for face, corners, shade in specs:
        blit_quad(canvas, face, [P(*c) for c in corners], shade)


def tex_for(textures, kind, tag):
    if tag == "upper":
        return textures["stair_upper"]
    if tag == "lower":
        return textures["stair_lower"]
    return textures[kind]


def offset_of(items) -> tuple[float, float]:
    xs = [it[2] for it in items]
    ys = [it[0] for it in items]
    zs = [it[1] for it in items]
    corners = []
    for x in (min(xs), max(xs) + 1):
        for y in (min(ys), max(ys) + 1):
            for z in (min(zs), max(zs) + 1):
                corners.append(rv.project(x, y, z))
    cx = (min(p[0] for p in corners) + max(p[0] for p in corners)) / 2
    cy = (min(p[1] for p in corners) + max(p[1] for p in corners)) / 2
    # The cross sits higher than the empty front corners of the bounding box.
    return W / 2 - cx, H / 2 - cy + 36


def paint(canvas, items, textures, walls, occ, heights, P):
    for y, z, x, kind, flow, height in items:
        name = kind[0]
        tex_kind = name
        for box in bounds_for(kind, x, y, z, walls, height):
            tag = box[6]
            tex = tex_for(textures, tex_kind, tag)
            draw_box(canvas, tex, box, occ, heights, flow, P, name, (x, y, z))


def main():
    preview_only = "preview" in sys.argv
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print("loading")
    data = json.load(open(PREFAB, encoding="utf-8"))
    textures = build_textures()
    items = placements(data)
    walls = {(it[2], it[0], it[1]) for it in items if it[3][0] == "wall"}
    occ = {(it[2], it[0], it[1]): it[3][0] for it in items}
    heights = {
        (it[2], it[0], it[1]): it[5]
        for it in items
        if it[5] is not None
    }
    print(f"cells={len(items)}")
    sources = sum(1 for it in items if it[3][0] == "water_source")
    flowing = sum(1 for it in items if it[3][0] == "water")
    print(f"water sources={sources} flowing={flowing}")
    print(f"glass={sum(1 for it in items if it[3][0]=='glass')} soul={sum(1 for it in items if it[3][0]=='soul_sand')}")

    ox, oy = offset_of(items)

    def P(x, y, z):
        sx, sy = rv.project(x, y, z)
        return sx + ox, sy + oy

    if preview_only:
        canvas = np.zeros((H, W, 3), np.float32)
        canvas[:] = rv.BG
        paint(canvas, items, textures, walls, occ, heights, P)
        img = np.clip(canvas, 0, 255).astype(np.uint8)
        Image.fromarray(img).save(PREVIEW_PNG)
        print("preview", PREVIEW_PNG)
        return

    canvas = np.zeros((H, W, 3), np.float32)
    canvas[:] = rv.BG
    writer = cv2.VideoWriter(str(OUT_MP4), cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))

    def write_canvas(times: int):
        frame = np.clip(canvas, 0, 255).astype(np.uint8)
        bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        for _ in range(times):
            writer.write(bgr)
        return frame

    last_y = None
    for i, (y, z, x, kind, flow, height) in enumerate(items):
        if last_y is not None and y != last_y:
            write_canvas(PAUSE)
        name = kind[0]
        for box in bounds_for(kind, x, y, z, walls, height):
            tex = tex_for(textures, name, box[6])
            draw_box(canvas, tex, box, occ, heights, flow, P, name, (x, y, z))
        write_canvas(HOLD)
        last_y = y
        if (i + 1) % 400 == 0:
            print(f"placed {i + 1}/{len(items)}")

    end = write_canvas(HOLD_END)
    Image.fromarray(end).save(PREVIEW_PNG)
    writer.release()
    print("done", OUT_MP4, OUT_MP4.stat().st_size)


if __name__ == "__main__":
    main()
