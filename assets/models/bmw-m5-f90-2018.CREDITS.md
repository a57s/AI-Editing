# Credits

## 3D model
- **Title:** 2018 BMW M5 F90
- **Author:** Res1n (https://sketchfab.com/Resinnnn)
- **Source:** https://sketchfab.com/3d-models/2018-bmw-m5-f90-5478e978bd634337adc8e3dc413fbfa3
- **License:** Creative Commons Attribution 4.0 International (CC BY 4.0) — https://creativecommons.org/licenses/by/4.0/
- **Verified:** Sketchfab's public API for this model returns `license.fullName = "Creative Commons Attribution"`,
  `license.url = http://creativecommons.org/licenses/by/4.0/`, `isDownloadable = true`, 259,936 faces.
  The GLB's own `asset.extras` carries the same author, source and licence.
- **Changes:** the source GLB (39.8 MB) was compressed for the web with glTF Transform: meshopt geometry
  compression (KHR_mesh_quantization + EXT_meshopt_compression), textures converted to WebP at 1536 px max
  (EXT_texture_webp). Geometry and materials are unchanged; the model is not decimated (259,936 triangles kept).
  At runtime the page scales it to the real F90 length (4.976 m) and tints only the paint material's colour.

## Environment lighting
- **HDRI:** studio_small_09 (1k HDR), Poly Haven — CC0 1.0 Universal, https://polyhaven.com/a/studio_small_09

## Code
- three.js r170 (MIT) — https://threejs.org
- OrbitControls, GLTFLoader, RGBELoader, RoomEnvironment, Reflector, MeshoptDecoder from the three.js examples (MIT)

## Notes
- Spec lines: 600 hp, 4.4 L twin-turbo V8, 8-speed M Steptronic, 0-100 km/h in 3.4 s (BMW F90 M5, 2018).
- The page is unofficial and not affiliated with BMW AG. "BMW" and "M5" are trademarks of BMW AG.
