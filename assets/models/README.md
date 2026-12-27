# 3D Models

## bmw-m5-f90-2018.glb

- **Title:** 2018 BMW M5 F90
- **Author:** Res1n (https://sketchfab.com/Resinnnn)
- **Source:** https://sketchfab.com/3d-models/2018-bmw-m5-f90-5478e978bd634337adc8e3dc413fbfa3
- **Web-compressed copy from:** https://github.com/instinct-m5-3d/bmw-m5-3d (`model.glb`)
- **License:** Creative Commons Attribution 4.0 International (CC BY 4.0) - https://creativecommons.org/licenses/by/4.0/
- **Changes:** compressed for the web with glTF Transform (meshopt geometry compression, WebP textures up to 1536 px); geometry and materials unchanged.
- **Attribution required:** "2018 BMW M5 F90" by Res1n, licensed under CC BY 4.0.
- **Local copy:** `assets/models/bmw-m5-f90-2018.glb` (9.3 MB), full credit text in `bmw-m5-f90-2018.CREDITS.md`.
- **Used in:** `OUTPUT/bmw-m5-edit-v2.mp4` and `OUTPUT/bmw-m5-edit-v3.mp4` (rotating 3D hero shot during the slow-motion breakdown), `OUTPUT/bmw-m5-edit-v4.mp4` (3D breath shot), `OUTPUT/bmw-m5-edit-v5.mp4` (X-ray/cutaway turntable, 15.48-16.92 s; `runs/m5-edit-v5/xray.webm`), `OUTPUT/bmw-m5-edit-v6.mp4` and `OUTPUT/bmw-m5-edit-v7.mp4` (gentle 44° hero sweep from a 3/4 view over a darkened backdrop, 15.80-17.16 s; `runs/m5-edit-v6/car3d.webm` reused in v7 under `runs/m5-edit-v7/car3d.webm`, no x-ray/HUD, no camera rush), and `OUTPUT/bmw-m5-edit-v8.mp4` (**exploded/cutaway overlay integrated over a continuing driving clip**, 15.80-17.52 s: translucent blue body panels, red engine, cyan wheels/brakes/chassis, parts displaced outward while the real car drives beneath; pre-rendered as `runs/m5-edit-v8/exploded.webm`, no separate 3D clip, no camera rush/HUD).

Unofficial; not affiliated with BMW AG. "BMW" and "M5" are trademarks of BMW AG.

## EditKit demo model (`tools/editkit/eclipse/car.glb`)

- **Title:** 2025 Mercedes-Benz G-Class AMG G 63
- **Author:** Ddiaz Design (https://sketchfab.com/ddiaz-design)
- **Source:** https://sketchfab.com/3d-models/2025-mercedes-benz-g-class-amg-g-63-f583b5bfc17346c08573dc4f1edebefe
- **License:** CC BY-NC-SA 4.0 (non-commercial only) - https://creativecommons.org/licenses/by-nc-sa/4.0/
- **Local copy:** `tools/editkit/eclipse/car.glb` (bundled with EditKit, 5.5 MB), plus the kit's example previews in `tools/editkit/examples/`.
- **Used in:** EditKit demo/starter renders only (no `OUTPUT/` edit). Replace with your own or licensed model for other subjects; not for commercial use. Full credit text is in `tools/editkit/docs/SOURCES.md`.


## mclaren-3d-supercar.glb

- **Title:** Sports Car
- **Author:** Quaternius (https://poly.pizza/u/Quaternius)
- **Source:** https://poly.pizza/m/OyqKvX9xNh (downloaded 2026-12-27; GLB: https://static.poly.pizza/e6410e19-a88f-4158-bc91-c19fccf85028.glb)
- **License:** CC0 1.0 Public Domain (Public Domain / CC0 on Poly Pizza)
- **Local copy:** `assets/models/mclaren-3d-supercar.glb` (12 meshes, 3066 triangles, orange supercar; uncompressed GLB)
- **Used in:** EditKit 3D test/example render `runs/mclaren-3d/job.json` + `runs/mclaren-3d/templates/mclaren-3d.json` (7 s, 1080x1920, 30 fps, light-ring/tunnel/fog stages). The resulting low-poly 3D clips were removed again from the final `OUTPUT/mclaren-720s-papaya-edit.mp4` (user feedback 2026-12-27: too blocky) and replaced with real footage; the model and render files are kept as an EditKit workflow reference only. Non-commercial fan edit.

## FlightGear Concorde (Eclipse Seeker remake)

- **Title:** FGADDONS Concorde for FlightGear, retextured and debugged by BAWV12
- **Author:** BAWV12 (https://github.com/BAWV12/Concorde); original FGADDONS Concorde author unknown; 3D instruments based on https://github.com/godarklight/concorde
- **Source:** https://github.com/BAWV12/Concorde (downloaded 2026-12-27: `Models/concorde.ac`, textures `Models/concorde.png`, `common.png`, `concorde-window.png`, `flaps.png`, `black.png`, `ramps.png`, `refmap.png`, `fx.png`, `Models/Liveries/AF.png`)
- **License:** FlightGear/FGADDONS open aircraft model; the repository has no explicit license file, treated as GPL-2.0-or-later (FlightGear convention) for non-commercial fan use only. Credit: "FlightGear FGADDONS Concorde, retextured by BAWV12".
- **Local copy:** `assets/models/concorde-fg/` (AC3D `.ac` + textures, Air France livery)
- **Used in:** `OUTPUT/concorde-eclipse-seeker-remake.mp4` - all 3D Concorde shots rendered locally with OpenGL 3.3 (moderngl) in `runs/concorde-remake/gl/`; landing gear and cockpit interior hidden for in-flight shots; non-commercial fan edit.

## Solar System Scope textures

- **Source:** https://www.solarsystemscope.com/textures/ (`2k_earth_daymap.jpg`, `2k_earth_clouds.jpg`, `2k_moon.jpg`, `2k_stars_milky_way.jpg`)
- **License:** CC BY 4.0 (Solar System Scope)
- **Local copy:** `assets/textures/`
- **Used in:** `OUTPUT/concorde-eclipse-seeker-remake.mp4` (analytic Earth/Moon spheres, stars, horizon/cloud/fog shaders, eclipse-path map, eclipse diagram spheres)
