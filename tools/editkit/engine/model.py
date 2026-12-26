"""Static 3D assets. Preserve scene transformations; normalize scale, up and pivot."""

from pathlib import Path
import numpy as np
import trimesh as tr


def meshes(path, up="Y", yaw=0):
    p = Path(path).resolve()
    if p.suffix.lower() not in {".gltf", ".glb", ".obj", ".stl", ".ply"}:
        raise ValueError("Erwartet GLB, glTF, OBJ, PLY oder STL.")
    scene = tr.load_scene(p, allow_remote=False)
    parts = [g for g in scene.dump() if isinstance(g, tr.Trimesh) and len(g.faces)]
    if not parts:
        raise ValueError("Keine Dreiecksnetze im Modell.")
    axis = up.upper().replace("+", "")
    if axis not in ["Y", "Z", "X", "-X", "-Y", "-Z"]:
        raise ValueError("up muss X, Y, Z, -X, -Y oder -Z sein.")
    a = np.eye(3)["XYZ".index(axis[-1])] * (-1 if axis[0] == "-" else 1)
    T = tr.transformations.rotation_matrix(
        np.radians(yaw), [0, 1, 0]
    ) @ tr.geometry.align_vectors(a, [0, 1, 0])
    for g in parts:
        g.apply_transform(T)
    B = np.stack([g.bounds for g in parts])
    lo = B[:, 0].min(0)
    hi = B[:, 1].max(0)
    if not np.all(np.isfinite(B)) or max(hi - lo) < 1.0e-12:
        raise ValueError("Ausdehnung des Modells ist ungültig.")
    center = (hi + lo) / 2
    center[1] = lo[1]
    scale = min(4.85 / max(hi - lo), 2.95 / max(hi[1] - lo[1], 1e-12))
    for g in parts:
        g.apply_translation(-center)
        g.apply_scale(scale)
    info = {
        "file": p.name,
        "meshes": len(parts),
        "triangles": sum(len(g.faces) for g in parts),
        "up": axis,
        "yaw_degrees": yaw,
        "source_dimensions_after_rotation": (hi - lo).round(7).tolist(),
        "render_dimensions": ((hi - lo) * scale).round(6).tolist(),
        "materials": sorted(
            {
                str(
                    getattr(getattr(g.visual, "material", None), "name", None)
                    or "default"
                )
                for g in parts
            }
        )[:60],
        "multi_part": len(parts) > 1,
    }
    return parts, info
