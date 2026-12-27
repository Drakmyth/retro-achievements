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

### Repeatable screenshots

In **N → Omega Strain → Environment Fog**, use **Save Shot** or **Apply Shot** for one freshly imported mission. Recipes store the active camera, crop, exposure, render engine, fog preset, sky option, and optional selected mesh transforms. Replay from a clean import. They do not store custom compositors, lights, modifiers (including custom pose modifiers), or runtime actors. Save a `.blend` for those.

```sh
blender -b --factory-startup --python-exit-code 1 --python replay.py -- E:/GAMEDATA seed.json --output review --geometry
python fit_camera.py seed.json review/seed.geometry.json review/match --gs frame.gs.zst --zstd-library F:/Emulation/PCSX2/zstd.dll
blender -b --factory-startup --python-exit-code 1 --python replay.py -- E:/GAMEDATA review/match.shot.json --output review
python review_shot.py gameplay.png review/match.shot.png review/comparison.png --fit review/match.fit.json --gap "Runtime actor not imported"
```

Pass multiple recipe paths for a batch. Fitting uses NumPy/SciPy; comparison sheets use Pillow. GS fitting refines a **nearby** seed, not a camera search from scratch; it matches packed XYZF/STQ vertices using screen position, depth, and UV. Adjust `--viewport X Y WIDTH HEIGHT` or `--frame` for a different capture. Use uncropped 100% perspective renders for fitting. Rejected fits write diagnostics but no replacement camera.

For artwork, pass `--pick marks.json` to `replay.py` to ray-cast marks from the seed image. Each mark is `{"label":"vault rim","seed_pixel":[180,72],"pixel":[153,74],"holdout":false}` with top-left pixel coordinates. Mark at least six fit points across multiple depths and three independent holdouts. Use the exported `.landmarks.json` with `fit_camera.py --landmarks` in place of `--gs`. Once the camera passes, document remaining render differences rather than fitting them away.

### Environment fog

Fog is applied automatically when all disc presets agree. If the active area is ambiguous, choose a disc preset in **3D Viewport → N → Omega Strain → Environment Fog**; the preset selects the shading method. Fog can be disabled there. Imported terrain and props use the reciprocal camera-depth fade before or after texture modulation as directed by the `ENV:` record. This is a per-surface approximation to the game’s quantized per-vertex fog. It leaves skies, unverified blend modes, and existing compositors unchanged. Area selection and transitions are not reproduced. Run `blender --background --python-exit-code 1 --python test_fog_render.py` to check both shader paths at known depths. Reimport older levels to replace compositor fog; remove any old fog compositor before reimporting to avoid applying fog twice.

An opaque static base sky can be baked from disc geometry, UVs, texture, and vertex shade into a packed camera-only World. It activates automatically in a fresh scene with no custom World or compositor. Otherwise use **Use World Sky**, or **Restore Sky Dome and Previous World** to undo it. This background is not a light source and does not depend on camera clipping. Open directions use the solid base fill when available, or keep the prior World background there. Skies that use transparency or additive passes retain the dome; consult the import report. For a retained dome, **Fit Sky to Active Camera** centers it and extends that camera’s far clip only as needed. Layered or animated skies are not baked.

### Framebuffer blend approximations

The importer reads GS additive draw states and uses either the disc’s `FIX / 128` strength or the decoded source texture’s alpha, as specified by the draw state. The blend uses Blender’s linear render space, not exact PS2 framebuffer arithmetic. Other blend modes do not become additive, and this does not add bloom or Blender light objects. Run `python test_blends.py` to test the decoder.

Fixed source-over (`0x64`) uses `FIX / 128` independently of texture alpha when the weight is in 0–1. The source is fogged before Blender mixes it with the surface behind it. This is a linear-light approximation, not GS alpha-test, depth-write, or draw-order emulation. Run `blender -b --factory-startup --python-exit-code 1 --python test_fixed_render.py` to check four weights and fog ordering.

### Known coverage gaps

All 18 NTSC-U mission directories open in Blender 5.1.2. The current coverage sweep found:

- **Terrain:** every listed terrain section imports or has no render faces. Automated texture decoder tests (`python test_textures.py`) cover packed RGB24 and direct 4-bit and 8-bit indexed uploads.
- **Sky:** all disc-listed sky assets import. Only the first supported base sky is shown by default; layered sky compositing is not reproduced. `python test_positions.py` checks saturated position decoding.
- **Lamp halos:** Use the active perspective camera in the Cycles **Rendered** viewport. **Live Lamp Halos** is enabled for a fresh interactive import with halo sources and can be toggled in the Omega Strain sidebar. Halos update shortly after camera or geometry edits settle and are checked again before rendering. Free orbit does not move the active camera. The toggle enables Blender's **Lock Interface** for safe render-time updates and restores the previous unlocked state when turned off. For headless replay, pass `--halos`. The preview uses disc-authored type 4 positions and textures with visibility rays and additive sprites. Transparent geometry can obscure halos differently from the PS2, and type 6 retains its static mesh. No compositor changes or global bloom are applied.
- **Props:** Minsk skips 21 `LGT_INSIDEGLOW` placements because the mounted disc archives do not supply their referenced `INSIDEGLOW.TDX`. Ukraine’s `INVIS_WALL` and Yemen 2’s `GOBJ_INVISBARRIER` have no render faces and are counted separately from unsupported placements.

The smoke test checks whole-level import, sky and prop collections, packed textures, and imported mesh attributes. Verified with Blender 5.1.2 on the mounted NTSC-U disc. Extension source is GPL-3.0-or-later.
