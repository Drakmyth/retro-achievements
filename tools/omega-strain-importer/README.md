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

Imports store the level’s disc presets without changing the scene’s compositor. Select the **Cycles** render engine, then open the 3D Viewport sidebar (**N → Omega Strain → Environment Fog**) to choose a preset by group/record ID, distance range, and RGB. This applies a depth-based render compositor effect, not the game’s fog algorithm. It leaves imported skies and the world backdrop unchanged, does not replace an existing compositor, and can be removed from the same panel. The game’s automatic area selection and transitions are not reproduced. **Match Fog to Sky** is optional and only offered when the visible sky has an identifiable solid fill. It replaces the fog color for this render setup, not the disc preset; **Restore Disc Fog Color** reverses it.

Sky materials preserve the disc’s encoded RGB tint, including shade values above 1×. If a camera cuts off the dome, choose **Fit Sky to Active Camera** in the same sidebar. It centers the sky on the active camera and extends that camera’s far clip only as needed. Repeat after switching cameras.

### Known coverage gaps

All 18 NTSC-U mission directories open in Blender 5.1.2. The current coverage sweep found:

- **Terrain:** every listed terrain section imports or has no render faces. Automated texture decoder tests (`python test_textures.py`) cover packed RGB24 and direct 4-bit and 8-bit indexed uploads.
- **Sky:** all disc-listed sky assets import. Only the first supported base sky is shown by default; layered sky compositing is not reproduced. `python test_positions.py` checks saturated position decoding.
- **Props:** Minsk skips 21 `LGT_INSIDEGLOW` placements because the mounted disc archives do not supply their referenced `INSIDEGLOW.TDX`. Ukraine’s `INVIS_WALL` and Yemen 2’s `GOBJ_INVISBARRIER` have no render faces and are counted separately from unsupported placements.

The smoke test checks whole-level import, sky and prop collections, packed textures, and imported mesh attributes. Verified with Blender 5.1.2 on the mounted NTSC-U disc. Extension source is GPL-3.0-or-later.
