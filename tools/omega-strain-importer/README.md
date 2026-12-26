# Omega Strain Level Importer

Blender 5.1 extension for *Syphon Filter: The Omega Strain* (NTSC-U, SCUS-97264). It reads the mounted disc directly. No game assets are included in the extension.

## Install and use

1. In Blender, open **Edit → Preferences → Get Extensions → Install from Disk** and choose the built extension ZIP.
2. Choose **File → Import → Omega Strain Level (DATA.HOG)**, then select a mission’s `DATA.HOG`, for example `E:\GAMEDATA\ZURICH\DATA.HOG`. Leave `TEX.HOG`, `OBJECTS.HOG`, and `DATA.POP` beside it on the disc.
3. The import adds a collection for the whole level without clearing the scene. Terrain, placed props, and skies are grouped separately. Set a camera and save the `.blend`; textures are packed into it.
4. Open the mission’s **import report** in Blender’s Text Editor for counts and skipped assets. Terrain entries without render faces are counted separately. Only the first disc-listed sky is visible by default. If a camera already exists at import, that sky follows its position.

The importer decodes render geometry, UVs, vertex colors, textures, and static transforms. It implements ordinary alpha blending and the observed additive draw mode. Gameplay actors, animation, dynamic lighting, reflection passes, and layered sky rendering are outside this version. Visibility and exposure in Blender may differ from the game. No UV or mesh adjustments are fitted to screenshots.

## Build and verify

From this directory, with the Blender executable on your path:

```sh
blender --command extension validate omega_strain_importer
blender --command extension build --source-dir omega_strain_importer
blender -b --python-exit-code 1 --python smoke.py -- E:/GAMEDATA/ZURICH
blender -b --python-exit-code 1 --python smoke.py -- E:/GAMEDATA/TOKYO
```

The smoke test checks whole-level import, sky and prop collections, packed textures, and imported mesh attributes. Verified with Blender 5.1.2 on the mounted NTSC-U disc. Extension source is GPL-3.0-or-later.
