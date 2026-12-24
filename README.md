# Vanilla PvP Visibility Pack

A lightweight Bedrock resource-pack overlay that leaves vanilla block, mob, item, and environment textures untouched except for the listed UI override. It does not change gameplay, include a behavior pack, or claim to increase FPS.

## Included

- **Fog reduction:** overrides the vanilla biome fog settings to push air and weather fog to the edge of the render distance. Lava fog is extended so visibility while submerged is improved; lava still appears normal from outside.
- **Darkness overlay:** replaces the Darkness screen overlay image with a transparent image. The status effect itself is not removed; other Darkness behavior may still be game-controlled.
- **Golden hunger icons:** supplies compact gold drumstick sprites in the vanilla 9×9 UI slots.
- **Smaller, lowered shield:** adjusts the shield's first-person resource-pack animation. Third-person shield appearance is left unchanged.
- **Low-overhead packaging:** only the custom resources and fog overrides are included. Untouched vanilla assets continue to come from the game.
- **Transparent rain:** replaces the rain particle texture with a lightly visible, highly transparent sprite.
- **Quieter rain:** overrides the native rain sound definition to 0.004 volume.
- **Glowing ores:** adds emissive PBR maps to vanilla ore textures, including deepslate ores and Nether ores.
- **Glowing armor trims:** adds emissive PBR maps to all vanilla trim patterns and trim palettes.

## Resource-pack-only limitations

Bedrock resource packs cannot reliably provide all requested features without replacing many vanilla assets or adding game logic:

- **Fullbright:** resource packs cannot set the player's gamma or disable the world's lighting. This pack does not fake fullbright by flattening or recoloring all block textures.
- **Durability values in the inventory:** the normal resource-pack UI does not expose a dependable live numeric durability binding for the offhand and all four armor slots. Exact values and updating bars need scripting or other game-side logic, which is intentionally excluded.
- **Totem and fire positioning:** these are controlled by engine item/first-person overlays rather than a stable per-item resource-pack transform in all Bedrock versions.
- **Rain and lava:** rain is visually transparent and rain audio is quieter; thunder, splash effects, and unrelated weather sounds remain unchanged. Lava visibility is improved through fog settings while the normal outside texture is preserved.
- **Glowing ores and armor trims:** PBR emissive maps improve visibility but do not emit block light or change the underlying vanilla mineral/pattern colors.
- **Performance:** a resource pack cannot change the renderer's graphics settings or guarantee an FPS gain. This pack avoids extra animations and assets where possible, but actual performance depends on the device, world, and game settings.

## Build and install

Run `python3 tools/build_pack.py` to regenerate the custom PNGs and create `Vanilla-PvP-Visibility.mcpack`. Open the `.mcpack` with Minecraft Bedrock to import it, then activate it in the world's **Resource Packs** settings. The pack targets Bedrock 1.21.90 or later.