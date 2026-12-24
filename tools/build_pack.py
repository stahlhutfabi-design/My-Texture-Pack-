#!/usr/bin/env python3
"""Generate the small custom UI textures and package the Bedrock resource pack."""

from __future__ import annotations

import argparse
import binascii
import json
import struct
import zlib
import subprocess
from PIL import Image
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


def write_rain_and_sound_overrides() -> None:
    ui = PACK / "textures" / "ui"
    rain = []
    for y in range(17):
        for x in range(17):
            distance = min(
                abs(x - 2) + abs(y - 8),
                abs(x - 7) + abs(y - 4),
                abs(x - 12) + abs(y - 10),
                abs(x - 15) + abs(y - 6),
            )
            if distance <= 2:
                rain.append((190, 205, 220, 42))
            else:
                rain.append((0, 0, 0, 0))
    (ui / "weather_rain.png").write_bytes(png_bytes(17, 17, rain))

    sound_dir = PACK / "sounds"
    sound_dir.mkdir(parents=True, exist_ok=True)
    sound_definitions = {
        "format_version": "1.14.0",
        "sound_definitions": {
            "ambient.weather.rain": {
                "category": "weather",
                "sounds": [
                    {"name": "sounds/ambient/weather/rain1", "volume": 0.004, "load_on_low_memory": True},
                    {"name": "sounds/ambient/weather/rain2", "volume": 0.004},
                    {"name": "sounds/ambient/weather/rain3", "volume": 0.004},
                    {"name": "sounds/ambient/weather/rain4", "volume": 0.004},
                ],
                "subtitle": "subtitles.weather.rain",
            }
        },
    }
    (sound_dir / "sound_definitions.json").write_text(
        json.dumps(sound_definitions, indent=2) + "\n",
        encoding="utf-8",
    )


ORE_PATHS = {
    "coal_ore": ("coal_ore", (38, 38, 38)),
    "copper_ore": ("copper_ore", (166, 120, 92)),
    "diamond_ore": ("diamond_ore", (93, 230, 210)),
    "emerald_ore": ("emerald_ore", (22, 214, 75)),
    "gold_ore": ("gold_ore", (245, 190, 40)),
    "iron_ore": ("iron_ore", (211, 172, 132)),
    "lapis_ore": ("lapis_ore", (44, 92, 202)),
    "redstone_ore": ("redstone_ore", (195, 32, 32)),
    "nether_gold_ore": ("nether_gold_ore", (245, 190, 40)),
    "quartz_ore": ("quartz_ore", (226, 211, 190)),
    "ancient_debris": ("ancient_debris_side", (101, 65, 63)),
    "deepslate_coal_ore": ("deepslate/deepslate_coal_ore", (38, 38, 38)),
    "deepslate_copper_ore": ("deepslate/deepslate_copper_ore", (166, 120, 92)),
    "deepslate_diamond_ore": ("deepslate/deepslate_diamond_ore", (93, 230, 210)),
    "deepslate_emerald_ore": ("deepslate/deepslate_emerald_ore", (22, 214, 75)),
    "deepslate_gold_ore": ("deepslate/deepslate_gold_ore", (245, 190, 40)),
    "deepslate_iron_ore": ("deepslate/deepslate_iron_ore", (211, 172, 132)),
    "deepslate_lapis_ore": ("deepslate/deepslate_lapis_ore", (44, 92, 202)),
    "deepslate_redstone_ore": ("deepslate/deepslate_redstone_ore", (195, 32, 32)),
}


def write_glowing_ore_maps() -> None:
    blocks = PACK / "textures" / "blocks"
    blocks.mkdir(parents=True, exist_ok=True)
    for name, (vanilla_relative, target_color) in ORE_PATHS.items():
        sample_path = subprocess.check_output(
            ["git", "-C", "/tmp/bedrock-samples", "show", f"HEAD:resource_pack/textures/blocks/{vanilla_relative}.png"],
        )
        import io
        source = Image.open(io.BytesIO(sample_path)).convert("RGBA")
        blocks.mkdir(parents=True, exist_ok=True)
        target = blocks / (vanilla_relative + ".png")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(sample_path)

        mers = Image.new("RGBA", source.size, (0, 0, 0, 255))
        pixels = mers.load()
        source_pixels = source.load()
        tr, tg, tb = target_color
        threshold = 72 if name.startswith("deepslate") else 82
        for y in range(source.height):
            for x in range(source.width):
                r, g, b, a = source_pixels[x, y]
                if a == 0:
                    continue
                distance = ((r - tr) ** 2 + (g - tg) ** 2 + (b - tb) ** 2) ** 0.5
                if distance < threshold:
                    strength = max(0, min(255, int((threshold - distance) * 3.5)))
                    pixels[x, y] = (0, strength, 255, 255)
                else:
                    pixels[x, y] = (0, 0, 255, 255)
        mers_path = blocks / (vanilla_relative + "_mers.tga")
        mers.save(mers_path, format="TGA")
        set_path = blocks / (vanilla_relative + ".texture_set.json")
        set_path.write_text(
            json.dumps({
                "format_version": "1.16.100",
                "minecraft:texture_set": {
                    "color": vanilla_relative,
                    "metalness_emissive_roughness_subsurface": vanilla_relative + "_mers",
                },
            }, indent=2) + "\n",
            encoding="utf-8",
        )


def write_glowing_trim_maps() -> None:
    trim_paths = subprocess.check_output(
        ["git", "-C", "/tmp/bedrock-samples", "ls-tree", "-r", "--name-only", "HEAD"],
        text=True,
    ).splitlines()
    for remote_path in trim_paths:
        prefix = "resource_pack/textures/trims/"
        if not remote_path.startswith(prefix) or not remote_path.endswith(".png"):
            continue
        relative = remote_path[len(prefix):]
        source_data = subprocess.check_output(
            ["git", "-C", "/tmp/bedrock-samples", "show", f"HEAD:{remote_path}"],
        )
        import io
        source = Image.open(io.BytesIO(source_data)).convert("RGBA")
        destination = PACK / "textures" / "trims" / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(source_data)

        mers = Image.new("RGBA", source.size, (0, 0, 0, 255))
        mers_pixels = mers.load()
        source_pixels = source.load()
        for y in range(source.height):
            for x in range(source.width):
                r, g, b, a = source_pixels[x, y]
                if a > 0:
                    luminance = max(r, g, b)
                    strength = max(96, min(255, luminance))
                    mers_pixels[x, y] = (0, strength, 255, 255)
        base = destination.with_suffix("")
        mers.save(str(base) + "_mers.tga", format="TGA")
        set_path = destination.with_suffix(".texture_set.json")
        set_relative = relative.removesuffix(".png")
        set_base = set_relative.rsplit("/", 1)[-1]
        set_path.write_text(
            json.dumps({
                "format_version": "1.16.100",
                "minecraft:texture_set": {
                    "color": set_base,
                    "metalness_emissive_roughness_subsurface": set_base + "_mers",
                },
            }, indent=2) + "\n",
            encoding="utf-8",
        )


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
    write_rain_and_sound_overrides()
    write_glowing_ore_maps()
    write_glowing_trim_maps()
    package(args.output)
    print(f"Built {args.output} ({args.output.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
