"""Shapes of real things, CC0 from polyhaven.com, kept in ref/models (never committed): only the geometry is taken, as numbers.   python fetch.py NAME ...   -> ref/models/NAME.npz"""
import sys, json, urllib.request, numpy as np, os
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)) + "/ref/models/"
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
def one(n):
    try:
        f = json.loads(get(f"https://api.polyhaven.com/files/{n}"))["gltf"]; q = f[sorted(f, key=lambda k: int(k[:-1]))[0]]["gltf"]; g = json.loads(get(q["url"])); b = [get(q["include"][x["uri"]]["url"]) for x in g["buffers"]]
        def acc(i): a = g["accessors"][i]; v = g["bufferViews"][a["bufferView"]]; k = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a["type"]]; t = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); s = v.get("byteStride", 0); z = np.dtype(t).itemsize * k; r = b[v["buffer"]]; return np.frombuffer(r, t, a["count"] * k, o).reshape(-1, k) if s in (0, z) else np.stack([np.frombuffer(r, t, k, o + s * j) for j in range(a["count"])])
        V, F, G, names = [], [], [], []
        def walk(i, M):
            d = g["nodes"][i]; T = np.eye(4)
            if "matrix" in d: T = np.array(d["matrix"], float).reshape(4, 4).T
            else:
                x, y, z, w = d.get("rotation", (0, 0, 0, 1)); T[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(d.get("scale", (1, 1, 1))); T[:3, 3] = d.get("translation", (0, 0, 0))
            M = M @ T
            if "mesh" in d:
                for p in g["meshes"][d["mesh"]]["primitives"]: v = acc(p["attributes"]["POSITION"]).astype(float); k = acc(p["indices"]).reshape(-1, 3).astype(int); F.append(k + sum(map(len, V))); V.append((np.c_[v, np.ones(len(v))] @ M.T)[:, :3]); G.append(np.full(len(k), len(names))); names.append(d.get("name", "") + "/" + (g["materials"][p["material"]]["name"] if "material" in p else ""))
            for c in d.get("children", ()): walk(c, M)
        for r in g["scenes"][g.get("scene", 0)]["nodes"]: walk(r, np.eye(4))
        V = np.concatenate(V)[:, [0, 2, 1]] * [1, -1, 1]; u, k = np.unique(V.round(6), axis=0, return_inverse=True); np.savez_compressed(H + n + ".npz", V=u.astype(np.float32), F=k.ravel()[np.concatenate(F)].astype(np.int32), G=np.concatenate(G), names=np.array(names)); return f"{n}: {len(u)} points, {(u.max(0) - u.min(0)).round(3)} m, {names[:6]}"
    except Exception as e: return f"{n}: FAILED {type(e).__name__} {e}"
if __name__ == "__main__": print(*ThreadPoolExecutor(8).map(one, sys.argv[1:]), sep="\n")
