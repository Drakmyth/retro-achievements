# Omega Strain Level Importer

Blender 5.1 extension for *Syphon Filter: The Omega Strain* (NTSC-U, SCUS-97264). It reads the mounted disc directly. No game assets are included in the extension.

## Install and use

1. In Blender, open **Edit → Preferences → Get Extensions → Install from Disk** and choose the built extension ZIP.
2. Choose **File → Import → Omega Strain Level (Folder)**, open a mission folder such as `E:\GAMEDATA\ZURICH`, and confirm. The importer finds `DATA.HOG`, `TEX.HOG`, `OBJECTS.HOG`, and `DATA.POP` inside it. The status bar shows the current phase; press **Esc** to discard the unfinished import. Individual disc reads and large assets can still briefly pause the UI.
3. The import adds a collection for the whole level without clearing the scene. Terrain, placed props, and skies are grouped separately. Set a camera and save the `.blend`; textures are packed into it.
4. Open the mission’s **import report** in Blender’s Text Editor for counts and skipped assets. Terrain entries without render faces are counted separately. Only the first supported sky marked as a base sky on disc is visible by default. If a camera already exists at import, that sky follows its position.

The importer decodes render geometry, UVs, vertex colors, textures, and static transforms. It implements ordinary alpha blending and the observed additive draw mode. Gameplay actors, animation, dynamic lighting, reflection passes, and layered sky rendering are outside this version. Visibility and exposure in Blender may differ from the game. No UV or mesh adjustments are fitted to screenshots.

## Build and verify

From this directory, with the Blender executable on your path:

```sh
blender --command extension validate omega_strain_importer
blender --command extension build --source-dir omega_strain_importer
blender -b --python-exit-code 1 --python smoke.py -- E:/GAMEDATA/ZURICH
blender -b --python-exit-code 1 --python smoke.py -- E:/GAMEDATA/TOKYO
blender -b --python-exit-code 1 --python smoke.py -- E:/GAMEDATA/TORONTO1
```

For a coverage sweep, run the same command once for each mission folder containing `DATA.POP`. Compare the rendered asset counts with `Disc entries` in the report, subtracting terrain entries without render faces. This tests import coverage, not visual fidelity.

### Environment fog

Imports store the level’s disc presets. A fresh Cycles scene with no custom World or compositor gets fog automatically when all presets agree. With multiple distinct presets, or in an existing scene, choose explicitly. Select the **Cycles** render engine, then open the 3D Viewport sidebar (**N → Omega Strain → Environment Fog**) to choose a preset by group/record ID, distance range, and RGB. This applies a depth-based render compositor effect, not the game’s fog algorithm. It leaves imported skies and the world backdrop unchanged, does not replace an existing compositor, and can be removed from the same panel. The game’s automatic area selection and transitions are not reproduced. **Match Fog to Sky** is optional and only offered when the visible sky has an identifiable solid fill. It replaces the fog color for this render setup, not the disc preset; **Restore Disc Fog Color** reverses it.

An opaque static base sky can be baked from disc geometry, UVs, texture, and vertex shade into a packed camera-only World. It activates automatically in a fresh scene with no custom World or compositor. Otherwise use **Use World Sky**, or **Restore Sky Dome and Previous World** to undo it. This background is not a light source and does not depend on camera clipping. Open directions use the solid base fill when available, or keep the prior World background there. Skies that use transparency or additive passes retain the dome; consult the import report. For a retained dome, **Fit Sky to Active Camera** centers it and extends that camera’s far clip only as needed. Layered or animated skies are not baked.

### Additive materials

The importer reads the GS fixed-additive draw state and uses its `FIX / 128` strength in Blender. The blend uses Blender’s linear render space, not exact PS2 framebuffer arithmetic. Other blend modes do not become additive, and this does not add bloom or Blender light objects. Run `python test_blends.py` to test the decoder.

### Reflection evidence audit

Run `python audit_reflections.py E:/GAMEDATA` to look for authored horizontal mirror geometry in mission terrain. It requires verified source-over receivers, exact mirrored positions and UVs with matching texture payloads, and connected geometry that meets the receiving mesh. Shared edge spans can extend the receiver; a shared corner is insufficient. Use `--output path.json` for diagnostic mesh and face IDs. This is not an importer feature and does not detect vertical mirrors, cutscene geometry, or reflection textures.

### Known coverage gaps

All 18 NTSC-U mission directories open in Blender 5.1.2. The current coverage sweep found:

- **Terrain:** every listed terrain section imports or has no render faces. Automated texture decoder tests (`python test_textures.py`) cover packed RGB24 and direct 4-bit and 8-bit indexed uploads.
- **Sky:** all disc-listed sky assets import. Only the first supported base sky is shown by default; layered sky compositing is not reproduced. `python test_positions.py` checks saturated position decoding.
- **Props:** Minsk skips 21 `LGT_INSIDEGLOW` placements because the mounted disc archives do not supply their referenced `INSIDEGLOW.TDX`. Ukraine’s `INVIS_WALL` and Yemen 2’s `GOBJ_INVISBARRIER` have no render faces and are counted separately from unsupported placements.

The smoke test checks whole-level import, sky and prop collections, packed textures, and imported mesh attributes. Verified with Blender 5.1.2 on the mounted NTSC-U disc. Extension source is GPL-3.0-or-later.
