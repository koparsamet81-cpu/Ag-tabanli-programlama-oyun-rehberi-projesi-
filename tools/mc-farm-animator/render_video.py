"""Clean isometric sugar-cane farm video.

Front camera (sugar cane / glass face), real Minecraft textures,
layer-by-layer at a constant pace. No HUD, crosshair, or labels.
Lower layers are not dimmed when a new layer starts.
"""

from __future__ import annotations

import io
import math
import zipfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "output"
OUT_MP4 = OUT_DIR / "sugarcane-farm-clean.mp4"
PREVIEW_PNG = OUT_DIR / "sugarcane-farm-preview.png"
JAR = Path(r"C:\Users\samet\AppData\Roaming\.minecraft\versions\26.2\26.2.jar")

W, H = 1280, 720
BG = np.array([246, 246, 246], np.float32)
FPS = 30
SECONDS_PER_BLOCK = 0.09
PAUSE_AFTER_LAYER = 0.40
HOLD_END = 2.2

# More front-on than a 45-degree corner, so the cane face is the main view.
YAW = 0.52
SCALE = 44.0
BLOCK_H = 46.0
V_SQUASH = 0.78

GRASS_TINT = np.array([145, 189, 89], np.float32)
WATER_TINT = np.array([72, 138, 235], np.float32)

OPAQUE = {"dirt", "grass", "stone", "piston", "observer"}
REDSTONE_TINT = np.array([230, 28, 28], np.float32)


def load_tex(z: zipfile.ZipFile, name: str) -> np.ndarray:
    raw = z.read(f"assets/minecraft/textures/block/{name}")
    im = Image.open(io.BytesIO(raw)).convert("RGBA")
    return np.array(im)


def tint_gray(img: np.ndarray, color: np.ndarray, alpha: np.ndarray | None = None) -> np.ndarray:
    gray = img[:, :, 0:1].astype(np.float32) / 255.0
    rgb = np.clip(gray * color, 0, 255)
    if alpha is None:
        a = img[:, :, 3:4]
    else:
        a = alpha
    return np.concatenate([rgb, a.astype(np.float32)], axis=2).astype(np.uint8)


def build_textures() -> dict[str, dict[str, np.ndarray]]:
    z = zipfile.ZipFile(JAR)
    stone = load_tex(z, "stone.png")
    dirt = load_tex(z, "dirt.png")
    glass = load_tex(z, "glass.png")
    piston_top = load_tex(z, "piston_top.png")
    piston_side = load_tex(z, "piston_side.png")
    piston_bottom = load_tex(z, "piston_bottom.png")
    # Head of piston_side sits on the top rows. Rotate so that head can sit on a side edge.
    piston_side_head_left = np.rot90(piston_side, 1)
    piston_side_head_right = np.rot90(piston_side, 3)
    obs_front = load_tex(z, "observer_front.png")
    obs_side = load_tex(z, "observer_side.png")
    obs_top = load_tex(z, "observer_top.png")
    obs_back = load_tex(z, "observer_back.png")

    grass_top = tint_gray(load_tex(z, "grass_block_top.png"), GRASS_TINT)
    side = load_tex(z, "grass_block_side.png").astype(np.float32)
    overlay = load_tex(z, "grass_block_side_overlay.png").astype(np.float32)
    ov_a = overlay[:, :, 3:4] / 255.0
    ov_rgb = (overlay[:, :, 0:1] / 255.0) * GRASS_TINT
    grass_side = np.concatenate([
        ov_rgb * ov_a + side[:, :, :3] * (1 - ov_a),
        np.full_like(ov_a, 255),
    ], axis=2).astype(np.uint8)

    water_frame = load_tex(z, "water_still.png")[:16]
    water = tint_gray(water_frame, WATER_TINT, alpha=np.full((16, 16, 1), 210, np.uint8))

    cane = load_tex(z, "sugar_cane.png")
    dust_src = np.rot90(load_tex(z, "redstone_dust_line0.png"), 1)
    dust = tint_gray(dust_src, REDSTONE_TINT)
    z.close()

    def box(top, side, front=None, back=None):
        return {
            "top": top,
            "side": side,
            "front": front if front is not None else side,
            "back": back if back is not None else side,
        }

    return {
        "dirt": box(dirt, dirt),
        "grass": box(grass_top, grass_side),
        "stone": box(stone, stone),
        "glass": box(glass, glass),
        "water": box(water, water),
        "piston": {
            "front": piston_top,
            "back": piston_bottom,
            "top": piston_side,
            "head_left": piston_side_head_left,
            "head_right": piston_side_head_right,
        },
        "observer": box(obs_top, obs_side, front=obs_front, back=obs_back),
        "sugar_cane": {"cross": cane},
        "redstone": {"dust": dust},
    }


def farm_blocks() -> list[tuple[int, int, int, str, int]]:
    """Return (x, y, z, block, phase). z grows toward the camera."""
    cells: dict[tuple[int, int, int], str] = {}

    def put(x, y, z, block):
        cells[(x, y, z)] = block

    # 3 dirt blocks the cane sits on, and 1 water directly in front of each.
    cane_x = (1, 2, 3)
    for z in range(7):
        for x in range(5):
            put(x, 0, z, "dirt")
            put(x, 1, z, "grass")
    for x in cane_x:
        put(x, 1, 5, "dirt")
        put(x, 1, 6, "water")

    # Housing is stone only — no black concrete.
    for z in range(0, 4):
        for x in range(5):
            put(x, 2, z, "stone")
    for x in cane_x:
        put(x, 2, 4, "stone")

    # Stone housing — this is stone, not dirt.
    for y in (3, 4, 5):
        for z in range(0, 3):
            for x in range(5):
                put(x, y, z, "stone")
    for x in range(5):
        put(x, 3, 3, "stone")
    put(0, 4, 3, "stone")
    put(4, 4, 3, "stone")
    put(0, 3, 4, "stone")
    put(4, 3, 4, "stone")
    put(0, 4, 4, "stone")
    put(4, 4, 4, "stone")
    for x in range(5):
        put(x, 5, 2, "stone")
        put(x, 5, 3, "stone")

    # Pistons face the cane. Dust is drawn on top of the stone behind each piston.
    redstone = []
    for x in cane_x:
        put(x, 3, 4, "piston")
        put(x, 4, 4, "observer")
        redstone.append((x, 3, 3, "redstone", 7))

    for x in cane_x:
        put(x, 2, 5, "sugar_cane")
        put(x, 3, 5, "sugar_cane")

    # Glass cage in front of and around the cane.
    for y in (2, 3, 4, 5):
        for x in (1, 2, 3):
            put(x, y, 6, "glass")
        put(0, y, 5, "glass")
        put(4, y, 5, "glass")
        put(0, y, 6, "glass")
        put(4, y, 6, "glass")
    for x in (1, 2, 3):
        put(x, 5, 5, "glass")

    def phase(x: int, y: int, z: int, block: str) -> int:
        if block == "dirt" and y == 0:
            return 0
        if block == "dirt":
            return 1
        if block == "water":
            return 2
        if block == "grass":
            return 3
        if block == "stone" and y == 2:
            return 4
        # Piston layer body, including the stones the pistons back into.
        if block == "stone" and y == 3 and not (z == 4 and x in (0, 4)):
            return 5
        if block == "piston":
            return 6
        if block == "redstone":
            return 7
        # Remaining blocks of the piston layer, after the dust is visible.
        if block == "stone" and y == 3:
            return 8
        if block == "observer" or (block == "stone" and y == 4):
            return 9
        if block == "stone":
            return 10
        if block == "sugar_cane":
            return 11
        return 12  # glass

    items = [(x, y, z, b, phase(x, y, z, b)) for (x, y, z), b in cells.items()]
    items.extend(redstone)
    items.sort(key=lambda t: (t[4], t[2], t[0], t[1]))
    return items


def project(x: float, y: float, z: float) -> tuple[float, float]:
    rx = math.cos(YAW) * x - math.sin(YAW) * z
    rz = math.sin(YAW) * x + math.cos(YAW) * z
    return rx * SCALE, rz * SCALE * V_SQUASH - y * BLOCK_H


def depth_of(x: float, y: float, z: float) -> float:
    return math.sin(YAW) * x + math.cos(YAW) * z + y * 0.02


def blit_quad(canvas: np.ndarray, tex: np.ndarray, quad: list[tuple[float, float]], shade: float):
    if tex is None or len(quad) != 4:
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
    src = np.array([[0, 0], [tw - 1, 0], [tw - 1, th - 1], [0, th - 1]], np.float32)
    dst = np.array([[p[0] - minx, p[1] - miny] for p in quad], np.float32)

    acc = np.zeros((bh, bw, 4), np.float32)
    for idxs in ((0, 1, 2), (0, 2, 3)):
        matrix = cv2.getAffineTransform(src[list(idxs)], dst[list(idxs)])
        warped = cv2.warpAffine(
            tex, matrix, (bw, bh),
            flags=cv2.INTER_NEAREST,
            borderMode=cv2.BORDER_CONSTANT,
            borderValue=(0, 0, 0, 0),
        )
        if warped.ndim == 2:
            return
        acc = np.maximum(acc, warped.astype(np.float32))

    alpha = (acc[:, :, 3:4] / 255.0) * 1.0
    rgb = acc[:, :, :3] * shade
    region = canvas[miny:maxy, minx:maxx]
    canvas[miny:maxy, minx:maxx] = rgb * alpha + region * (1.0 - alpha)


def orient_quad(a, top_a, b, top_b) -> list[tuple[float, float]]:
    """Bottom corners a/b and the corners above them. Texture stays upright."""
    sa, sb = project(*a), project(*b)
    if sa[0] <= sb[0]:
        tl, tr, br, bl = project(*top_a), project(*top_b), project(*b), project(*a)
    else:
        tl, tr, br, bl = project(*top_b), project(*top_a), project(*a), project(*b)
    return [tl, tr, br, bl]


def draw_cube(canvas, texset, x, y, z, y1, neighbors):
    faces = []
    # +z front (toward camera / sugar cane)
    if neighbors.get((x, y, z + 1)) not in OPAQUE:
        quad = orient_quad((x, y, z + 1), (x, y1, z + 1), (x + 1, y, z + 1), (x + 1, y1, z + 1))
        faces.append((texset["front"], quad, 0.86))
    # +x side
    if neighbors.get((x + 1, y, z)) not in OPAQUE:
        quad = orient_quad((x + 1, y, z), (x + 1, y1, z), (x + 1, y, z + 1), (x + 1, y1, z + 1))
        faces.append((texset["side"], quad, 0.62))
    # -z / -x only if they face the camera enough — yaw keeps +x/+z visible,
    # but the outer -x edge of the platform should still show.
    if neighbors.get((x - 1, y, z)) not in OPAQUE:
        quad = orient_quad((x, y, z), (x, y1, z), (x, y, z + 1), (x, y1, z + 1))
        faces.append((texset["side"], quad, 0.74))
    if neighbors.get((x, y, z - 1)) not in OPAQUE:
        quad = orient_quad((x, y, z), (x, y1, z), (x + 1, y, z), (x + 1, y1, z))
        faces.append((texset["back"], quad, 0.70))
    if neighbors.get((x, y + 1, z)) not in OPAQUE:
        tl = project(x, y1, z)
        tr = project(x + 1, y1, z)
        br = project(x + 1, y1, z + 1)
        bl = project(x, y1, z + 1)
        faces.append((texset["top"], [tl, tr, br, bl], 1.0))

    # Painter: farther faces first (smaller screen-y of center is farther only roughly).
    # Draw sides before top.
    for tex, quad, shade in faces:
        blit_quad(canvas, tex, quad, shade)


def draw_cane(canvas, tex, x, y, z):
    cross = tex["cross"]
    planes = (
        ((x + 0.15, y, z + 0.5), (x + 0.15, y + 1, z + 0.5),
         (x + 0.85, y, z + 0.5), (x + 0.85, y + 1, z + 0.5)),
        ((x + 0.5, y, z + 0.15), (x + 0.5, y + 1, z + 0.15),
         (x + 0.5, y, z + 0.85), (x + 0.5, y + 1, z + 0.85)),
    )
    for a, top_a, b, top_b in planes:
        blit_quad(canvas, cross, orient_quad(a, top_a, b, top_b), 1.0)


def frame_offset(blocks) -> tuple[float, float]:
    pts = [project(x + 0.5, y + 0.5, z + 0.5) for x, y, z, _b, _p in blocks]
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    return W / 2 - cx, H * 0.58 - cy


def render(blocks, textures, offset: tuple[float, float]) -> np.ndarray:
    canvas = np.zeros((H, W, 3), np.float32)
    canvas[:] = BG
    if not blocks:
        return canvas.astype(np.uint8)
    ox, oy = offset

    # Shift is applied by wrapping project via a closure-like offset inside blit.
    # Easier: temporarily monkeypatch by translating quads. We'll add offset in a local project.
    # Re-project with offset by adjusting a global used below through a nested function.
    def P(x, y, z):
        sx, sy = project(x, y, z)
        return sx + ox, sy + oy

    occupied = {(x, y, z): b for x, y, z, b, _ in blocks if b in OPAQUE or b in ("glass", "water")}
    drawables = []
    for x, y, z, block, _phase in blocks:
        d = depth_of(x + 0.5, y + 0.5, z + 0.5)
        if block == "redstone":
            rank = 2
            d += 0.35
        elif block in OPAQUE:
            rank = 0
        else:
            rank = 1
        drawables.append((d, rank, x, y, z, block))
    drawables.sort()

    # Local versions of drawers using P
    def oquad(a, top_a, b, top_b):
        sa, sb = P(*a), P(*b)
        if sa[0] <= sb[0]:
            return [P(*top_a), P(*top_b), P(*b), P(*a)]
        return [P(*top_b), P(*top_a), P(*a), P(*b)]

    def neighbors_ok(occ, pos):
        return occ.get(pos) not in OPAQUE

    def q(corners):
        return [P(*c) for c in corners]

    for _d, _r, x, y, z, block in drawables:
        if block == "redstone":
            y1 = y + 1.04
            blit_quad(
                canvas,
                textures["redstone"]["dust"],
                q([(x, y1, z), (x + 1, y1, z), (x + 1, y1, z + 1), (x, y1, z + 1)]),
                1.0,
            )
            continue
        if block == "piston":
            tex = textures["piston"]
            y1 = y + 1
            # Head points toward +z (the sugar cane / camera).
            specs = []
            if neighbors_ok(occupied, (x, y, z + 1)):
                specs.append((tex["front"], [(x, y1, z + 1), (x + 1, y1, z + 1), (x + 1, y, z + 1), (x, y, z + 1)], 0.9))
            if neighbors_ok(occupied, (x, y, z - 1)):
                specs.append((tex["back"], [(x + 1, y1, z), (x, y1, z), (x, y, z), (x + 1, y, z)], 0.7))
            if neighbors_ok(occupied, (x, y + 1, z)):
                specs.append((tex["top"], [(x, y1, z + 1), (x + 1, y1, z + 1), (x + 1, y1, z), (x, y1, z)], 1.0))
            if neighbors_ok(occupied, (x + 1, y, z)):
                specs.append((tex["head_left"], [(x + 1, y1, z + 1), (x + 1, y1, z), (x + 1, y, z), (x + 1, y, z + 1)], 0.64))
            if neighbors_ok(occupied, (x - 1, y, z)):
                specs.append((tex["head_right"], [(x, y1, z), (x, y1, z + 1), (x, y, z + 1), (x, y, z)], 0.76))
            for face_tex, corners, shade in specs:
                blit_quad(canvas, face_tex, q(corners), shade)
            continue
        if block == "sugar_cane":
            cross = textures[block]["cross"]
            planes = (
                ((x + 0.12, y, z + 0.5), (x + 0.12, y + 1, z + 0.5),
                 (x + 0.88, y, z + 0.5), (x + 0.88, y + 1, z + 0.5)),
                ((x + 0.5, y, z + 0.12), (x + 0.5, y + 1, z + 0.12),
                 (x + 0.5, y, z + 0.88), (x + 0.5, y + 1, z + 0.88)),
            )
            for a, top_a, b, top_b in planes:
                blit_quad(canvas, cross, oquad(a, top_a, b, top_b), 1.0)
            continue

        y1 = y + (0.86 if block == "water" else 1.0)
        texset = textures[block]
        neighbors = occupied
        specs = []
        if neighbors.get((x, y, z + 1)) not in OPAQUE:
            specs.append((texset["front"], oquad((x, y, z + 1), (x, y1, z + 1), (x + 1, y, z + 1), (x + 1, y1, z + 1)), 0.88))
        if neighbors.get((x + 1, int(y), z)) not in OPAQUE:
            specs.append((texset["side"], oquad((x + 1, y, z), (x + 1, y1, z), (x + 1, y, z + 1), (x + 1, y1, z + 1)), 0.64))
        if neighbors.get((x - 1, int(y), z)) not in OPAQUE:
            specs.append((texset["side"], oquad((x, y, z), (x, y1, z), (x, y, z + 1), (x, y1, z + 1)), 0.76))
        if neighbors.get((x, int(y), z - 1)) not in OPAQUE:
            specs.append((texset["back"], oquad((x, y, z), (x, y1, z), (x + 1, y, z), (x + 1, y1, z)), 0.72))
        above = neighbors.get((x, y + 1, z))
        if above not in OPAQUE:
            specs.append((texset["top"], [P(x, y1, z), P(x + 1, y1, z), P(x + 1, y1, z + 1), P(x, y1, z + 1)], 1.0))
        for tex, quad, shade in specs:
            blit_quad(canvas, tex, quad, shade)

    return np.clip(canvas, 0, 255).astype(np.uint8)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print("loading textures")
    textures = build_textures()
    placements = farm_blocks()
    print(f"blocks={len(placements)}")

    frames: list[np.ndarray] = []
    visible: list = []
    last_phase = None
    hold = max(1, int(round(SECONDS_PER_BLOCK * FPS)))
    pause = max(1, int(round(PAUSE_AFTER_LAYER * FPS)))
    offset = frame_offset(placements)

    for i, item in enumerate(placements):
        phase = item[4]
        if last_phase is not None and phase != last_phase and visible:
            frame = render(visible, textures, offset)
            # Hold after the redstone dust so it can be seen before the layer continues.
            gap = pause * 3 if last_phase == 7 else pause
            frames.extend([frame] * gap)
        visible.append(item)
        frame = render(visible, textures, offset)
        frames.extend([frame] * hold)
        last_phase = phase
        if (i + 1) % 25 == 0:
            print(f"placed {i + 1}/{len(placements)} frames={len(frames)}")

    end = render(visible, textures, offset)
    Image.fromarray(end).save(PREVIEW_PNG)
    frames.extend([end] * int(HOLD_END * FPS))

    print(f"encoding {len(frames)} frames -> {OUT_MP4}")
    writer = cv2.VideoWriter(str(OUT_MP4), cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
    for fr in frames:
        writer.write(cv2.cvtColor(fr, cv2.COLOR_RGB2BGR))
    writer.release()
    print("done", OUT_MP4, OUT_MP4.stat().st_size)


if __name__ == "__main__":
    main()
