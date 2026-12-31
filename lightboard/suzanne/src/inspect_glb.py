"""out/*.glb を Blender 無しで読み、数える（python3 の標準だけ）: byte・sha256・三角・頂点・材質・絵（大きさ）・skin と骨・animation（長さ・channel）。

流し方: python3 -I src/inspect_glb.py out/suzanne-shape.glb out/suzanne-material.glb out/suzanne-animated.glb
"""
import hashlib
import json
import struct
import sys


def read_glb(path):
    data = open(path, "rb").read()
    magic, version, length = struct.unpack_from("<III", data, 0)
    assert magic == 0x46546C67 and version == 2 and length == len(data), "glTF 2.0 の binary でない"
    off, js, binc = 12, None, b""
    while off < length:
        clen, ctype = struct.unpack_from("<II", data, off)
        chunk = data[off + 8: off + 8 + clen]
        if ctype == 0x4E4F534A:
            js = json.loads(chunk)
        elif ctype == 0x004E4942:
            binc = chunk
        off += 8 + clen
    return data, js, binc


def png_size(b):
    assert b[:8] == b"\x89PNG\r\n\x1a\n"
    return struct.unpack(">II", b[16:24])


for path in sys.argv[1:]:
    data, g, binc = read_glb(path)
    tris = verts = 0
    for m in g.get("meshes", []):
        for p in m["primitives"]:
            assert p.get("mode", 4) == 4
            acc = g["accessors"]
            tris += (acc[p["indices"]]["count"] if "indices" in p else acc[p["attributes"]["POSITION"]]["count"]) // 3
            verts += acc[p["attributes"]["POSITION"]]["count"]
            attrs = sorted(p["attributes"].keys())
    pos = g["accessors"][g["meshes"][0]["primitives"][0]["attributes"]["POSITION"]]
    images = []
    for im in g.get("images", []):
        bv = g["bufferViews"][im["bufferView"]]
        b = binc[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv["byteLength"]]
        images.append({"name": im.get("name"), "mime": im.get("mimeType"), "size": png_size(b) if im.get("mimeType") == "image/png" else None, "bytes": bv["byteLength"]})
    mats = []
    for mt in g.get("materials", []):
        pbr = mt.get("pbrMetallicRoughness", {})
        mats.append({"name": mt.get("name"), "baseColorTexture": "baseColorTexture" in pbr,
                     "metallic": pbr.get("metallicFactor", 1.0), "roughness": pbr.get("roughnessFactor", 1.0)})
    skins = [{"name": s.get("name"), "joints": [g["nodes"][j].get("name") for j in s["joints"]]} for s in g.get("skins", [])]
    anims = []
    for a in g.get("animations", []):
        tmax = max(g["accessors"][s["input"]]["max"][0] for s in a["samplers"])
        chans = sorted({(g["nodes"][c["target"]["node"]].get("name"), c["target"]["path"]) for c in a["channels"]})
        anims.append({"name": a.get("name"), "seconds": round(tmax, 3), "channels": [f"{n}.{p}" for n, p in chans]})
    print(json.dumps({
        "file": path.split("/")[-1], "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
        "generator": g["asset"].get("generator"), "triangles": tris, "vertices": verts, "attributes": attrs,
        "bounds_m(glTF +Y up)": {"min": [round(v, 3) for v in pos["min"]], "max": [round(v, 3) for v in pos["max"]]},
        "nodes": [n.get("name") for n in g["nodes"]], "materials": mats, "images": images,
        "skins": skins, "animations": anims,
    }, ensure_ascii=False, indent=1))
