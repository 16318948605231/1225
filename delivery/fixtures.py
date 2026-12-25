"""Portable synthetic AOI fixtures, Python 3.10+. See fixtures.md."""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import tempfile
import zlib
from pathlib import Path

VERSION = "aoi-fixtures/1"
DEFAULT_SEED = 20261224
W, H = 192, 128
FORMATS = {"RGB8": (8, 2, 3), "Gray8": (8, 0, 1), "Gray16": (16, 0, 2)}
SIGNATURE = b"\x89PNG\r\n\x1a\n"
METAL, BODY, INK, WHITE = (192, 177, 131), (51, 40, 41), (6, 8, 7), (230, 231, 229)


def check(ok, message):
    if not ok:
        raise ValueError(message)


def chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data
            + struct.pack(">I", zlib.crc32(kind + data)))


def encode_png(width, height, fmt, pixels):
    depth, color, size = FORMATS[fmt]
    stride = width * size
    check(len(pixels) == stride * height, "wrong image size")
    header = struct.pack(">IIBBBBB", width, height, depth, color, 0, 0, 0)
    raw = b"".join(b"\0" + pixels[i:i+stride] for i in range(0, len(pixels), stride))
    # Stored DEFLATE blocks avoid compressor-dependent bit streams.
    body = bytearray(b"\x78\x01")
    for i in range(0, len(raw), 65535):
        part = raw[i:i+65535]
        body += struct.pack("<BHH", i + len(part) == len(raw), len(part), len(part) ^ 65535)
        body += part
    body += struct.pack(">I", zlib.adler32(raw))
    return SIGNATURE + chunk(b"IHDR", header) + chunk(b"IDAT", body) + chunk(b"IEND", b"")


def background(seed):
    pixels = bytearray()
    state = seed
    for _ in range(W * H):
        state = (1664525 * state + 1013904223) & 0xFFFFFFFF
        noise = (state >> 29) - 4
        pixels.extend((34 + noise, 104 + noise, 61 + noise))
    return pixels


def pixel(image, x, y, color):
    check(0 <= x < W and 0 <= y < H, "drawing outside frame")
    start = 3 * (y * W + x)
    image[start:start+3] = bytes(color)


def disc(image, x, y, radius, color):
    for yy in range(-radius, radius + 1):
        for xx in range(-radius, radius + 1):
            if xx * xx + yy * yy <= radius * radius:
                pixel(image, x + xx, y + yy, color)


def write_json(path, value):
    path.write_bytes((json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2,
                                 allow_nan=False) + "\n").encode("utf-8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def generate(out, seed):
    check(0 <= seed <= 0xFFFFFFFF, "seed must be in 0..4294967295")
    out = out.resolve()
    guide = Path(__file__).resolve().parent.parent
    check(not out.is_relative_to(guide), "choose an output directory outside the guide")
    out.mkdir(parents=True, exist_ok=True)
    check(not any(out.iterdir()), "output directory must be empty")
    images = out / "images"
    images.mkdir()
    files, cases, truth = {}, {}, {}

    def save(key, data, w=W, h=H, fmt="RGB8"):
        check(key not in files, "duplicate image")
        path = images / (key + ".png")
        path.write_bytes(encode_png(w, h, fmt, data))
        files[key] = dict(path=path.relative_to(out).as_posix(), width=w, height=h, format=fmt)
        return key

    def case(key, task, source, expected):
        check(key not in cases, "duplicate case")
        cases[key] = dict(task=task, **source)
        truth[key] = expected

    base = background(seed)
    nominal = dict(A=[24, 22], B=[164, 22], C=[24, 102], D=[164, 102])
    for name, hidden, group in (("M1", "", "AB"), ("M2", "A", "CD"),
                                ("M3", "AD", None), ("M4", "", "AB")):
        image = base.copy()
        diag = name == "M4"
        design = dict(A=[22, 24], B=[142, 94]) if diag else nominal
        centers = (dict(A=[25, 26], B=[153, 80]) if diag
                   else {k: [x + 3, y + 2] for k, (x, y) in design.items()})
        for k, pt in centers.items():
            if k in hidden:
                centers[k] = None
            else:
                disc(image, *pt, 5, WHITE)
        inputs = dict(frame=save(name, image), nominal=design, radiusPx=5,
                      halfWindowPx=20, groups=["AB"] if diag else ["AB", "CD"])
        case(name, "V02", inputs, dict(measured=centers, selectedGroup=group,
             transformAvailable=bool(group), cosSinDenominator=([19140, -2480, 19300]
             if diag else [1, 0, 1]) if group else None))

    units = dict(U1=[48, 32], U2=[144, 32], U3=[48, 96], U4=[144, 96])
    windows = {k: [x-28, y-16] for k, (x, y) in units.items()}
    for name in ("P1", "P2", "P3"):
        top = base.copy()
        for unit, (x, y) in units.items():
            for at in (x-10, x+10):
                for yy in range(y-5, y+6):
                    for xx in range(at-3, at+4):
                        pixel(top, xx, yy, METAL)
            if name != "P1" and unit == "U3":
                continue
            if name != "P1" and unit == "U4":
                x, y = x+5, y-3
            for yy in range(y-4, y+5):
                for xx in range(x-9, x+10):
                    pixel(top, xx, yy, BODY)
        if name == "P1":
            bottom = bytearray()
            for row in range(H):
                for col in reversed(range(W)):
                    idx = 3 * (row * W + col)
                    bottom += top[idx:idx+3]
            # Physical U2 has a unique bottom landmark, so a double flip is visible.
            disc(bottom, 26, 18, 3, (231, 51, 172))
            save("back", bottom)
        else:
            x, y = windows["U2"]
            for i in range(-6, 7):
                pixel(top, x+i, y+i, INK)
                if name == "P2":
                    pixel(top, x+i, y-i, INK)
        source = dict(panel=name, Top=save(name, top), Bottom="back", nominal=units,
                      bottomMirrorX=True, bottomLandmarkPanelPx=[165, 18],
                      badMarkTop=windows, badMarkHalfWindowPx=8,
                      requiredSymbol="X", maxAbsOffsetPx=[2, 2])
        case(name, "D02/D03/D15", source, dict(
            badMarkU2={"P1": "Blank", "P2": "Marked", "P3": "Uncertain"}[name],
            skipBothSides=["U2"] if name == "P2" else [],
            missingTop=[] if name == "P1" else ["U3"],
            topOffsetU4Px=[0, 0] if name == "P1" else [5, -3],
            bottomLandmarkImagePx=[26, 18],
            bottomCenters={k: [W-1-x, y] for k, (x, y) in units.items()}))
    incomplete = {k: v for k, v in cases["P2"].items() if k != "task"}
    case("P4", "D02/D03/D15", dict(incomplete, panel="P4", Bottom=None),
         dict(result="Incomplete", missingSlots=["Bottom"]))

    colors = [(200, 80, 40), (20, 80, 60), (0, 0, 0), (255, 255, 255)]
    strip = b"".join(bytes(c) * 8 for c in colors) * 8
    case("C1", "V03", dict(frame=save("C1", strip, 32, 8), patchWidth=8,
         expressions=["R+G+B", "R*G*B", "2*R-G-B", "(R-G)/(R+G)"], scale="raw"),
         dict(rows=[[320, 640000, 280, 3/7], [160, 96000, -100, -0.6],
                    [0, 0, 0, None], [765, 16581375, 0, 0]]))

    scene = base.copy()
    disc(scene, 96, 64, 4, (196, 24, 25))
    for name, start in (("L", 0), ("R", 80)):
        tile = b"".join(scene[3*(W*y+start):3*(W*y+start+112)] for y in range(H))
        save(name, tile, 112, H)
    for name, arrivals, expected in (
        ("F1", ["R", "L"], dict(overlapWidthPx=32, centers=[[96, 64]], areaPx=49)),
        ("F2", ["L", "L"], dict(result="Incomplete", missingSlots=["R"], duplicate=["L"]))):
        case(name, "V01/V02", dict(slots={"L": [0, 0], "R": [80, 0]}, arrivals=arrivals,
             requiredSize=[W, H]), expected)

    for name in ("Z1", "Z2", "Z3"):
        heights, mask = bytearray(), bytearray()
        for y in range(16):
            for x in range(32):
                roi = 8 <= x < 24 and 4 <= y < 12
                invalid = roi and (name == "Z3" or
                          (name == "Z2" and 12 <= x < 16 and 6 <= y < 10))
                heights += struct.pack(">H", 65535 if invalid else 200 if roi else 0)
                mask.append(0 if invalid else 255)
        inputs = dict(height=save(name, heights, 32, 16, "Gray16"),
                      valid=save(name+"v", mask, 32, 16, "Gray8"), roiXYWH=[8, 4, 16, 8],
                      scaleMmPerCode=0.001, pitchMm=[0.05, 0.05], invalidCode=65535)
        n, vol = {"Z1": (128, 0.064), "Z2": (112, 0.056), "Z3": (0, None)}[name]
        case(name, "Z03", inputs, dict(validCount=n, missingCount=128-n,
             observedVolumeMm3=vol, validFraction=n/128, fullCoverage=n == 128))

    write_json(out / "inputs.json", dict(schema=VERSION, seed=seed, mode="Synthetic",
               coordinates="integer pixel centers, col/right then row/down", images=files, cases=cases))
    write_json(out / "truth.json", dict(schema=VERSION, seed=seed, expected=truth))
    write_json(out / "sha256.json", {p.relative_to(out).as_posix(): digest(p)
               for p in sorted(out.rglob("*")) if p.is_file()})


def read_png(path, meta):
    data = path.read_bytes()
    check(data.startswith(SIGNATURE), "bad PNG signature")
    pos, chunks = 8, {}
    for k in (b"IHDR", b"IDAT", b"IEND"):
        n, kind = struct.unpack_from(">I4s", data, pos)
        pos += 8
        value = data[pos:pos+n]
        check(kind == k and struct.unpack_from(">I", data, pos+n)[0] == zlib.crc32(k + value),
              "bad PNG chunk")
        chunks[kind] = value
        pos += n + 4
    check(pos == len(data), "trailing bytes")
    width, height = meta["width"], meta["height"]
    depth, color, size = FORMATS[meta["format"]]
    check(struct.unpack(">IIBBBBB", chunks[b"IHDR"]) == (width, height, depth, color, 0, 0, 0),
          "wrong dimensions or pixel type")
    raw = zlib.decompress(chunks[b"IDAT"])
    stride = 1 + width * size
    check(len(raw) == stride * height and not any(raw[::stride]), "wrong length or filter")
    fmt = {1: "B", 2: ">H", 3: "3B"}[size]
    rows = []
    for y in range(height):
        line = raw[y*stride+1:(y+1)*stride]
        rows.append([list(t) if size == 3 else t[0] for t in struct.iter_unpack(fmt, line)])
    return rows


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def validate(out):
    index, oracle = load(out / "inputs.json"), load(out / "truth.json")
    check(index["schema"] == oracle["schema"] == VERSION and index["seed"] == oracle["seed"],
          "version mismatch")
    cases, truth = index["cases"], oracle["expected"]
    check(set(cases) == set(truth) == set("M1 M2 M3 M4 P1 P2 P3 P4 C1 F1 F2 Z1 Z2 Z3".split()),
          "case list mismatch")
    images = {k: read_png(out / meta["path"], meta) for k, meta in index["images"].items()}
    for name in ("M1", "M2", "M3", "M4"):
        src, ans = cases[name], truth[name]
        image = images[src["frame"]]
        centers = {}
        for key, (cx, cy) in src["nominal"].items():
            r = src["halfWindowPx"]
            pts = [(x, y) for y in range(cy-r, cy+r+1) for x in range(cx-r, cx+r+1)
                   if image[y][x][0] > 220]
            check(len(pts) in (0, 81), name + " mark area")
            centers[key] = [sum(v)/len(pts) for v in zip(*pts)] if pts else None
        selected = next((pair for pair in src["groups"] if all(centers[p] for p in pair)), None)
        check(centers == ans["measured"] and selected == ans["selectedGroup"]
              and bool(selected) == ans["transformAvailable"], name + " group")
        if selected:
            a, b = selected
            dx, dy = [v-u for u, v in zip(src["nominal"][a], src["nominal"][b])]
            co, si, den = ans["cosSinDenominator"]
            check(co*co + si*si == den*den and
                  [centers[b][i] - centers[a][i] for i in range(2)] ==
                  [(co*dx-si*dy)/den, (si*dx+co*dy)/den], name + " rotation")
    for name in ("P1", "P2", "P3"):
        src, ans = cases[name], truth[name]
        top, back = images[src["Top"]], images[src["Bottom"]]
        lx, ly = ans["bottomLandmarkImagePx"]
        check([W-1-lx, ly] == src["bottomLandmarkPanelPx"] and
              back[ly][lx] == [231, 51, 172] and back[ly][W-1-lx] != back[ly][lx], "bottom landmark")
        missing = []
        for key, (cx, cy) in src["nominal"].items():
            pts = [(x, y) for y in range(cy-10, cy+11) for x in range(cx-18, cx+19)
                   if top[y][x] == list(BODY)]
            if not pts:
                missing.append(key)
                check(top[cy][cx-10] == list(METAL), "absent pad")
            else:
                shift = [sum(v)/len(pts)-ref for v, ref in zip(zip(*pts), (cx, cy))]
                check(shift == (ans["topOffsetU4Px"] if key == "U4" else [0, 0]), "offset")
            px, py = ans["bottomCenters"][key]
            check(px == W-1-cx and py == cy and back[py][px] == list(BODY), "mirror")
        check(missing == ans["missingTop"], "missing part")
        x, y = src["badMarkTop"]["U2"]
        ink = sum(top[j][i][0] < 10 for j in range(y-8, y+9) for i in range(x-8, x+9))
        check({0: "Blank", 13: "Uncertain", 25: "Marked"}[ink] == ans["badMarkU2"] and
              ans["skipBothSides"] == (["U2"] if ink == 25 else []), "bad mark")
    check(cases["P4"]["Bottom"] is None and truth["P4"]["result"] == "Incomplete", "missing head")
    for n, expected in enumerate(truth["C1"]["rows"]):
        r, g, b = images["C1"][4][8*n+4]
        check([r+g+b, r*g*b, 2*r-g-b, (r-g)/(r+g) if r+g else None] == expected, "channels")
    points = set()
    for y, (left, right) in enumerate(zip(images["L"], images["R"])):
        check(left[80:] == right[:32], "FOV overlap")
        points.update((x, y) for x, c in enumerate(left+right[32:]) if c[0] > 160)
    check(len(points) == truth["F1"]["areaPx"] and
          [[sum(p)/len(points) for p in zip(*points)]] == truth["F1"]["centers"], "FOV area")
    check(sorted(set(cases["F2"]["slots"]) - set(cases["F2"]["arrivals"])) ==
          truth["F2"]["missingSlots"], "frame slot")
    for k in ("Z1", "Z2", "Z3"):
        src, ans = cases[k], truth[k]
        height, mask = images[src["height"]], images[src["valid"]]
        check(height[0][0] == 0 and mask[0][0] == 255, "valid zero")
        values = []
        for y in range(4, 12):
            for x in range(8, 24):
                z = height[y][x]
                check((z, mask[y][x]) in ((200, 255), (65535, 0)), "height code")
                if mask[y][x]:
                    values.append(z)
        volume = sum(values)/400000 if values else None
        check(len(values) == ans["validCount"] and len(values)/128 == ans["validFraction"]
              and volume == ans["observedVolumeMm3"], "observed volume")
    sums = load(out / "sha256.json")
    check(sums == {p.relative_to(out).as_posix(): digest(p) for p in out.rglob("*")
                   if p.is_file() and p.name != "sha256.json"}, "manifest mismatch")
    return len(cases), len(images)


def self_test(seed):
    with tempfile.TemporaryDirectory(prefix="aoi-fixtures-") as tmp:
        a, b, c = (Path(tmp) / s for s in "abc")
        generate(a, seed)
        counts = validate(a)
        generate(b, seed)
        check((a/"sha256.json").read_bytes() == (b/"sha256.json").read_bytes() and
              all(p.read_bytes() == (b/p.relative_to(a)).read_bytes() for p in a.rglob("*")
                  if p.is_file()), "same seed changed bytes")
        generate(c, seed ^ 1)
        check((a/"images/M1.png").read_bytes() != (c/"images/M1.png").read_bytes(),
              "seed not applied")
        check(validate(c) == counts, "seed changed case set")
        try:
            generate(a, seed)
        except ValueError as err:
            check("empty" in str(err), "unexpected output refusal")
        else:
            raise ValueError("nonempty directory accepted")
        print(f"PASS {counts[0]} cases, {counts[1]} PNG files, seed {seed}, "
              "pixels, truth, hashes, reproducibility, output guard")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--self-test", action="store_true")
    action.add_argument("--out", type=Path, metavar="EMPTY_DIR")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = parser.parse_args()
    try:
        if args.self_test:
            self_test(args.seed)
        else:
            generate(args.out, args.seed)
            cases, images = validate(args.out)
            print(f"Generated {cases} cases and {images} PNG files in {args.out.resolve()}")
    except (ValueError, OSError) as err:
        parser.error(str(err))


if __name__ == "__main__":
    main()
