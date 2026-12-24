#!/usr/bin/env python3
"""Generate the small custom UI textures and package the Bedrock resource pack."""

from __future__ import annotations

import argparse
import binascii
import json
import struct
import zlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "resource_pack"
FOG_IDS = """
bamboo_jungle bamboo_jungle_hills basalt_deltas beach birch_forest birch_forest_hills
cherry_grove cold_beach cold_ocean cold_taiga cold_taiga_hills cold_taiga_mutated
crimson_forest dappled_forest deep_cold_ocean deep_frozen_ocean deep_lukewarm_ocean
deep_ocean deep_warm_ocean default desert desert_hills dry extreme_hills extreme_hills_edge
extreme_hills_mutated extreme_hills_plus_trees extreme_hills_plus_trees_mutated flower_forest
forest forest_hills frozen_ocean frozen_river hell humid ice_caves ice_mountains ice_plains
ice_plains_spikes jungle jungle_edge jungle_hills jungle_mutated lukewarm_ocean lush_caves
mangrove_swamp mega_spruce_taiga mega_spruce_taiga_mutated mega_taiga mega_taiga_hills
mega_taiga_mutated mesa mesa_bryce mesa_mutated mesa_plateau mesa_plateau_stone mushroom_island
mushroom_island_shore ocean pale_garden plains powder_snow river roofed_forest
roofed_forest_mutated savanna savanna_mutated savanna_plateau semi_humid soulsand_valley
stone_beach sulfur_caves sunflower_plains swampland swampland_mutated taiga taiga_hills
taiga_mutated the_end warm_ocean warped_forest
""".split()

DRUMSTICK = (
    ".........",
    "...####..",
    "..#HHHH#.",
    ".#HHHHHH#",
    ".#HHHHHH#",
    "..#HHHH#.",
    "...####..",
    "..##.....",
    ".#..#....",
)
COLORS = {
    ".": (0, 0, 0, 0),
    "#": (92, 48, 16, 255),
    "H": (239, 157, 38, 255),
}
HIGHLIGHTS = {(3, 2), (4, 2), (2, 3), (3, 3), (4, 3), (5, 3), (2, 4)}


def png_bytes(width: int, height: int, pixels: list[tuple[int, int, int, int]]) -> bytes:
    rows = bytearray()
    for y in range(height):
        rows.append(0)
        for r, g, b, a in pixels[y * width : (y + 1) * width]:
            rows.extend((r, g, b, a))

    def chunk(tag: bytes, data: bytes) -> bytes:
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", binascii.crc32(body) & 0xFFFFFFFF)

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">2I5B", width, height, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(bytes(rows), 9))
        + chunk(b"IEND", b"")
    )


def hunger_icon(half: bool = False, bright: bool = False) -> bytes:
    pixels = []
    for y, row in enumerate(DRUMSTICK):
        for x, cell in enumerate(row):
            color = COLORS[cell]
            if cell == "H" and (x, y) in HIGHLIGHTS:
                color = (255, 213, 87, 255)
            if bright and color[3]:
                color = (min(color[0] + 10, 255), min(color[1] + 10, 255), color[2], color[3])
            if half and x > 4:
                color = (0, 0, 0, 0)
            pixels.append(color)
    return png_bytes(9, 9, pixels)


def write_generated_textures() -> None:
    ui = PACK / "textures" / "ui"
    ui.mkdir(parents=True, exist_ok=True)
    for name in (
        "hunger_full.png",
        "hunger_effect_full.png",
    ):
        (ui / name).write_bytes(hunger_icon())
    for name in (
        "hunger_half.png",
        "hunger_effect_half.png",
    ):
        (ui / name).write_bytes(hunger_icon(half=True))
    for name in ("hunger_blink.png", "hunger_flash_full.png", "hunger_effect_flash_full.png"):
        (ui / name).write_bytes(hunger_icon(bright=True))
    for name in ("hunger_flash_half.png", "hunger_effect_flash_half.png"):
        (ui / name).write_bytes(hunger_icon(half=True, bright=True))

    (ui / "darkness_effect.png").write_bytes(png_bytes(18, 18, [(0, 0, 0, 0)] * 324))

    icon = [(23, 26, 31, 255)] * (64 * 64)
    for y in range(10, 55):
        for x in range(12, 52):
            if 12 <= x <= 51 and 10 <= y <= 53 and (x < 17 or x > 46 or y < 15 or y > 48):
                icon[y * 64 + x] = (109, 117, 125, 255)
    for y in range(15, 50):
        for x in range(18, 46):
            icon[y * 64 + x] = (44, 49, 56, 255)
    for y, x1, x2 in ((21, 25, 38), (22, 23, 40), (23, 21, 42), (24, 20, 43), (25, 19, 44),
                      (26, 19, 44), (27, 20, 43), (28, 21, 42), (29, 23, 40), (30, 25, 38)):
        for x in range(x1, x2 + 1):
            icon[y * 64 + x] = (231, 173, 66, 255)
    for i in range(14):
        x = 25 + i
        y = 33 + i
        if x < 42 and y < 51:
            icon[y * 64 + x] = (185, 197, 208, 255)
    for x, y in ((24, 32), (25, 31), (39, 46), (40, 45)):
        icon[y * 64 + x] = (225, 232, 238, 255)
    (PACK / "pack_icon.png").write_bytes(png_bytes(64, 64, icon))


def write_fog_overrides() -> None:
    fog_dir = PACK / "fogs"
    fog_dir.mkdir(parents=True, exist_ok=True)
    for suffix in FOG_IDS:
        filename_suffix = {
            "mega_spruce_taiga_mutated": "mega_spruse_taiga_mutated",
            "sulfur_caves": "sulfur_cave",
        }.get(suffix, suffix)
        settings = {
            "format_version": "1.16.100",
            "minecraft:fog_settings": {
                "description": {"identifier": f"minecraft:fog_{suffix}"},
                "distance": {
                    "air": {
                        "fog_start": 0.999,
                        "fog_end": 1.0,
                        "fog_color": "#FFFFFF",
                        "render_distance_type": "render",
                    },
                    "water": {
                        "fog_start": 0.0,
                        "fog_end": 60.0,
                        "fog_color": "#44AFF5",
                        "render_distance_type": "fixed",
                    },
                    "weather": {
                        "fog_start": 0.999,
                        "fog_end": 1.0,
                        "fog_color": "#FFFFFF",
                        "render_distance_type": "render",
                    },
                    "lava": {
                        "fog_start": 0.0,
                        "fog_end": 10000.0,
                        "fog_color": "#991A00",
                        "render_distance_type": "fixed",
                    },
                    "lava_resistance": {
                        "fog_start": 0.0,
                        "fog_end": 10000.0,
                        "fog_color": "#991A00",
                        "render_distance_type": "fixed",
                    },
                },
            },
        }
        path = fog_dir / f"{filename_suffix}_fog_setting.json"
        path.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")


def package(output: Path) -> None:
    with ZipFile(output, "w", ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(PACK.rglob("*")):
            if path.is_file():
                info = ZipInfo(path.relative_to(PACK).as_posix(), date_time=(2020, 1, 1, 0, 0, 0))
                info.compress_type = ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                archive.writestr(info, path.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "Vanilla-PvP-Visibility.mcpack")
    args = parser.parse_args()
    write_generated_textures()
    write_fog_overrides()
    package(args.output)
    print(f"Built {args.output} ({args.output.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
