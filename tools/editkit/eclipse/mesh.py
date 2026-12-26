import numpy as np, trimesh as tr


def load():
    cars = tr.load("car.glb").dump()
    G = []
    for idx, g in enumerate(cars):
        mat = g.visual.material
        i = next(
            i
            for i, s in enumerate(
                [
                    "Wheel",
                    "Brake",
                    "Hub",
                    "Disk",
                    "Paint",
                    "Glass",
                    "Lights",
                    "EXT",
                    "MAT1",
                    "Carbon",
                    "Grid",
                    "INT",
                ]
            )
            if s in mat.name
        )
        if i == 11:
            continue
        G.append((idx, i, g))
    return G


if __name__ == "__main__":
    from embreex import rtcore_scene
    from embreex.mesh_construction import TriangleMesh

    G = load()
    mesh = tr.util.concatenate([g for idx, i, g in G])
    V = (mesh.vertices * 100).astype("f4")
    N = mesh.vertex_normals.astype("f4")
    # use stored glTF normals
    N = np.vstack([g.vertex_normals for idx, i, g in G]).astype("f4")
    print(len(V), len(N), flush=True)
    scene = rtcore_scene.EmbreeScene()
    model = TriangleMesh(scene, V, mesh.faces.astype("i4"))
    rng = np.random.default_rng(16)
    a = np.zeros(len(V))
    for j in range(80):
        d = rng.standard_normal(V.shape, dtype="f4")
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        d += N
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        dist = scene.run(V + 0.002 * N, d, query="DISTANCE")
        a += np.clip(dist / 0.52, 0, 1) ** 0.42
    np.save("ao", np.float32(a / 80))
    print(a.min(), a.mean(), a.max())
