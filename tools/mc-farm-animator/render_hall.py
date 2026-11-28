"""Trading-hall build video: fixed isometric camera, real block and villager textures.

Villagers use the plains body plus the librarian overlay, so they are not the
black silhouettes from the source recording.
"""

from __future__ import annotations

import io
import zipfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from render_video import (
    BG,
    FPS,
    H,
    HOLD_END,
    JAR,
    PAUSE_AFTER_LAYER,
    SECONDS_PER_BLOCK,
    W,
    blit_quad,
    depth_of,
    frame_offset,
    load_tex,
    project,
)

ROOT = Path(__file__).resolve().parents[2]
OUT_MP4 = ROOT / "output" / "trading-hall-clean.mp4"
PREVIEW = ROOT / "output" / "trading-hall-preview.png"

OPAQUE = {"quartz", "stone_bricks", "dark_oak_planks", "lectern", "oak_planks"}


def composite(base: np.ndarray, overlay: np.ndarray) -> np.ndarray:
    out = base.astype(np.float32).copy()
    a = overlay[:, :, 3:4].astype(np.float32) / 255.0
    out[:, :, :3] = overlay[:, :, :3] * a + out[:, :, :3] * (1.0 - a)
    out[:, :, 3] = np.maximum(base[:, :, 3], overlay[:, :, 3])
    return out.astype(np.uint8)


def cuboid_face(tex: np.ndarray, u: int, v: int, sx: int, sy: int, sz: int, face: str) -> np.ndarray:
    """Minecraft box-UV face. u,v is the cuboid's texture offset."""
    if face == "top":
        return tex[v : v + sz, u + sz : u + sz + sx]
    if face == "bottom":
        return tex[v : v + sz, u + sz + sx : u + sz + sx + sx]
    if face == "right":
        return tex[v + sz : v + sz + sy, u : u + sz]
    if face == "front":
        return tex[v + sz : v + sz + sy, u + sz : u + sz + sx]
    if face == "left":
        return tex[v + sz : v + sz + sy, u + sz + sx : u + sz + sx + sz]
    if face == "back":
        return tex[v + sz : v + sz + sy, u + sz + sx + sz : u + sz + sx + sz + sx]
    raise ValueError(face)


def build_textures():
    z = zipfile.ZipFile(JAR)
    quartz_top = load_tex(z, "quartz_block_top.png")
    quartz_side = load_tex(z, "quartz_block_side.png")
    bricks = load_tex(z, "stone_bricks.png")
    planks = load_tex(z, "dark_oak_planks.png")
    oak = load_tex(z, "oak_planks.png")
    lectern_top = load_tex(z, "lectern_top.png")
    lectern_front = load_tex(z, "lectern_front.png")
    lectern_side = load_tex(z, "lectern_sides.png")

    base = np.array(Image.open(io.BytesIO(z.read(
        "assets/minecraft/textures/entity/villager/villager.png"))).convert("RGBA"))
    plains = np.array(Image.open(io.BytesIO(z.read(
        "assets/minecraft/textures/entity/villager/type/plains.png"))).convert("RGBA"))
    lib = np.array(Image.open(io.BytesIO(z.read(
        "assets/minecraft/textures/entity/villager/profession/librarian.png"))).convert("RGBA"))
    z.close()
    skin = composite(composite(base, plains), lib)

    def box(top, side, front=None):
        return {"top": top, "side": side, "front": front if front is not None else side, "back": side}

    textures = {
        "quartz": box(quartz_top, quartz_side),
        "stone_bricks": box(bricks, bricks),
        "dark_oak_planks": box(planks, planks),
        "oak_planks": box(oak, oak),
        "lectern": box(lectern_top, lectern_side, lectern_front),
        "villager": {"skin": skin},
    }
    return textures


def hall_blocks():
    """7x7 hall: fence posts, quartz floor, stone rim, wood floor, lecterns, librarians."""
    items = []

    def add(x, y, z, block, phase):
        items.append((x, y, z, block, phase))

    for z in range(7):
        for x in range(7):
            if x % 2 == 0 and z % 2 == 0:
                add(x, 0, z, "oak_planks", 0)
            add(x, 1, z, "quartz", 1)
            edge = x in (0, 6) or z in (0, 6)
            if edge:
                add(x, 2, z, "stone_bricks", 2)
            else:
                add(x, 2, z, "dark_oak_planks", 3)
                add(x, 3, z, "lectern", 4)
                add(x, 4, z, "villager", 5)
    items.sort(key=lambda t: (t[4], t[2], t[0]))
    return items


def draw_block(canvas, textures, occupied, P, x, y, z, block):
    tex = textures[block]
    y1 = y + (0.55 if block == "oak_planks" else 1.0)
    # Posts are slim so the quartz floor reads as sitting on legs.
    inset = 0.28 if block == "oak_planks" else 0.0
    x0, x1 = x + inset, x + 1 - inset
    z0, z1 = z + inset, z + 1 - inset

    def hidden(pos):
        return occupied.get(pos) in OPAQUE and block != "oak_planks"

    specs = []
    if not hidden((x, y, z + 1)):
        specs.append((tex["front"], [(x0, y1, z1), (x1, y1, z1), (x1, y, z1), (x0, y, z1)], 0.9))
    if not hidden((x + 1, y, z)):
        specs.append((tex["side"], [(x1, y1, z1), (x1, y1, z0), (x1, y, z0), (x1, y, z1)], 0.66))
    if not hidden((x - 1, y, z)):
        specs.append((tex["side"], [(x0, y1, z0), (x0, y1, z1), (x0, y, z1), (x0, y, z0)], 0.78))
    if not hidden((x, y, z - 1)):
        specs.append((tex["back"], [(x1, y1, z0), (x0, y1, z0), (x0, y, z0), (x1, y, z0)], 0.72))
    if not hidden((x, y + 1, z)):
        specs.append((tex["top"], [(x0, y1, z0), (x1, y1, z0), (x0, y1, z1), (x1, y1, z1)], 1.0))
        # fix winding: TL TR BR BL
        specs[-1] = (tex["top"], [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], 1.0)
    for face, corners, shade in specs:
        blit_quad(canvas, face, [P(*c) for c in corners], shade)


def draw_part(canvas, skin, P, origin, size, uv, shade_front=0.95):
    """Draw one model cuboid. origin/size are in block units, y up, +z toward camera."""
    ox, oy, oz = origin
    sx, sy, sz = size
    u, v, tu, tv, td = uv
    x0, x1 = ox, ox + sx
    y0, y1 = oy, oy + sy
    z0, z1 = oz, oz + sz
    faces = {
        "front": (cuboid_face(skin, u, v, tu, tv, td, "front"),
                  [(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], shade_front),
        "right": (cuboid_face(skin, u, v, tu, tv, td, "right"),
                  [(x1, y1, z1), (x1, y1, z0), (x1, y0, z0), (x1, y0, z1)], 0.7),
        "left": (cuboid_face(skin, u, v, tu, tv, td, "left"),
                 [(x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x0, y0, z0)], 0.82),
        "top": (cuboid_face(skin, u, v, tu, tv, td, "top"),
                [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], 1.0),
        "back": (cuboid_face(skin, u, v, tu, tv, td, "back"),
                 [(x1, y1, z0), (x0, y1, z0), (x0, y0, z0), (x1, y0, z0)], 0.6),
    }
    for _name, (face_tex, corners, shade) in faces.items():
        if face_tex.size == 0 or face_tex[:, :, 3].max() == 0:
            continue
        blit_quad(canvas, face_tex, [P(*c) for c in corners], shade)


def draw_villager(canvas, skin, P, x, y, z):
    """Librarian standing on the block (x, y, z), facing the camera."""
    s = 1 / 16
    # Feet centered on the block top.
    cx = x + 0.5 - 4 * s
    feet = y
    cz = z + 0.5 - 3 * s

    # Legs (4x12x4), body (8x12x6), head (8x10x8), nose (2x4x2), hat (8x10x8 slightly bigger).
    draw_part(canvas, skin, P, (cx + 0 * s, feet, z + 0.5 - 2 * s), (4 * s, 12 * s, 4 * s), (0, 22, 4, 12, 4))
    draw_part(canvas, skin, P, (cx + 4 * s, feet, z + 0.5 - 2 * s), (4 * s, 12 * s, 4 * s), (0, 22, 4, 12, 4))
    draw_part(canvas, skin, P, (cx, feet + 12 * s, cz), (8 * s, 12 * s, 6 * s), (16, 20, 8, 12, 6))
    # Long robe from the biome/profession sheet.
    draw_part(canvas, skin, P, (cx - 0.5 * s, feet + 6 * s, cz - 0.5 * s), (9 * s, 18 * s, 7 * s), (0, 38, 8, 18, 6), 0.98)
    draw_part(canvas, skin, P, (cx, feet + 24 * s, z + 0.5 - 4 * s), (8 * s, 10 * s, 8 * s), (0, 0, 8, 10, 8))
    draw_part(canvas, skin, P, (cx + 3 * s, feet + 26 * s, z + 0.5 + 4 * s), (2 * s, 4 * s, 2 * s), (24, 0, 2, 4, 2))
    # Profession hat, a little larger than the head.
    draw_part(canvas, skin, P, (cx - 0.5 * s, feet + 23.5 * s, z + 0.5 - 4.5 * s), (9 * s, 11 * s, 9 * s), (32, 0, 8, 10, 8))


def render(blocks, textures, offset):
    canvas = np.zeros((H, W, 3), np.float32)
    canvas[:] = BG
    if not blocks:
        return canvas.astype(np.uint8)
    ox, oy = offset

    def P(x, y, z):
        sx, sy = project(x, y, z)
        return sx + ox, sy + oy

    occupied = {(x, y, z): b for x, y, z, b, _ in blocks if b in OPAQUE}
    drawables = []
    for x, y, z, block, _p in blocks:
        d = depth_of(x + 0.5, y + 0.5, z + 0.5)
        rank = 1 if block == "villager" else 0
        drawables.append((d, rank, x, y, z, block))
    drawables.sort()

    skin = textures["villager"]["skin"]
    for _d, _r, x, y, z, block in drawables:
        if block == "villager":
            # Feet rest on the lectern below.
            draw_villager(canvas, skin, P, x, y, z)
        else:
            draw_block(canvas, textures, occupied, P, x, y, z, block)
    return np.clip(canvas, 0, 255).astype(np.uint8)


def main():
    out = OUT_MP4.parent
    out.mkdir(parents=True, exist_ok=True)
    print("loading textures")
    textures = build_textures()
    placements = hall_blocks()
    print(f"blocks={len(placements)}")
    ox, oy = frame_offset(placements)
    offset = (ox, oy - 36)

    frames = []
    visible = []
    last = None
    hold = max(1, int(round(SECONDS_PER_BLOCK * FPS)))
    pause = max(1, int(round(PAUSE_AFTER_LAYER * FPS)))
    for i, item in enumerate(placements):
        phase = item[4]
        if last is not None and phase != last and visible:
            frame = render(visible, textures, offset)
            frames.extend([frame] * pause)
        visible.append(item)
        frame = render(visible, textures, offset)
        frames.extend([frame] * hold)
        last = phase
        if (i + 1) % 30 == 0:
            print(f"placed {i + 1}/{len(placements)} frames={len(frames)}")

    end = render(visible, textures, offset)
    Image.fromarray(end).save(PREVIEW)
    frames.extend([end] * int(HOLD_END * FPS))
    print(f"encoding {len(frames)} -> {OUT_MP4}")
    writer = cv2.VideoWriter(str(OUT_MP4), cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
    for fr in frames:
        writer.write(cv2.cvtColor(fr, cv2.COLOR_RGB2BGR))
    writer.release()
    print("done", OUT_MP4.stat().st_size)


if __name__ == "__main__":
    main()
