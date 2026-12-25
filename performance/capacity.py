"""Offline arithmetic fixture. No SDK, measurement or production approval."""
import argparse
import hashlib
import json
from copy import deepcopy
from pathlib import Path

DEFAULT = Path(__file__).with_name("camera-cases.json")
MAX_BYTES = (1 << 63) - 1
# Explicit demo encodings. Mono12pRow pads to a whole byte at each row end.
BITS = {"Mono8": 8, "Mono12pRow": 12, "Mono12In16": 16, "Mono16": 16, "RGB8": 24}


def number(value, label, minimum=1):
    if type(value) is not int or not minimum <= value <= MAX_BYTES:
        raise ValueError(label)
    return value


def ceil_ratio(a, b):
    return (a + b - 1) // b


def estimate(case):
    """Estimate one group of concurrent bursts, including shared link demand."""
    window = number(case["windowUs"], "windowUs")
    cycle = number(case["cycleUs"], "cycleUs")
    if cycle < window or not case["heads"]:
        raise ValueError("window/heads")
    peak = number(case["workspaceBytes"], "workspaceBytes", 0)
    limit = number(case["hostLimitBytes"], "hostLimitBytes")
    links, heads, reasons = {}, {}, []
    for h in case["heads"]:
        side, link, fmt = h["side"], h["link"], h["pixelType"]
        if side not in ("Top", "Bottom") or side in heads or fmt not in BITS:
            raise ValueError("head/format")
        if not link or link not in case["linksBps"]:
            raise ValueError("link")
        width, height, stride, wire, slots, resident, fps = (
            number(h[k], k) for k in ("width", "height", "stride", "wireFrameBytes",
                                      "slots", "resident", "maxFps"))
        # The native implementation needs checked 64-bit totals and wide intermediates.
        row = number(ceil_ratio(width * BITS[fmt], 8), "minRowBytes")
        if stride < row or wire < row * height:
            raise ValueError("stride/payload")
        frame = number(stride * height, "frameBytes")
        unpack = number(width * height * 2, "unpackBytes") if fmt == "Mono12pRow" else 0
        pool = number((frame + unpack) * resident, "poolBytes")
        peak = number(peak + pool, "peakBytes")
        links[link] = number(links.get(link, 0) + slots * wire, "burstBytes")
        heads[side] = dict(minRowBytes=row, frameBytes=frame, unpackBytes=unpack, poolBytes=pool)
        if slots * 1_000_000 > fps * cycle:
            reasons.append("rate/" + side)
    if peak > limit:
        reasons.append("memory")
    demands = {}
    for key, burst in sorted(links.items()):
        bps = number(case["linksBps"][key], "linkBytesPerSecond")
        time_us = number(ceil_ratio(burst * 1_000_000, bps), "linkUs")
        need_bps = number(ceil_ratio(burst * 1_000_000, window), "requiredBytesPerSecond")
        if time_us > window:
            reasons.append("link/" + key)
        demands[key] = dict(burstBytes=burst, minUs=time_us, requiredBytesPerSecond=need_bps)
    content = {k: v for k, v in case.items() if k != "id"}
    canonical = json.dumps(content, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return dict(id=case["id"], source="synthetic", qualification="unmeasured",
                inputKey=hashlib.sha256(canonical.encode()).hexdigest(), heads=heads,
                links=demands, peakBytes=peak, overBudget=reasons)


def binding_status(bound, observed):
    if observed["inputKey"] != bound["inputKey"]:
        return "hold-and-recheck"
    return "same-input-only"


def examples(path):
    rows = json.loads(path.read_text(encoding="utf-8-sig"))
    if not rows or len({x["id"] for x in rows}) != len(rows):
        raise ValueError("case ids")
    return rows


def check(ok, message):
    if not ok:
        raise AssertionError(message)


def self_test():
    a, odd, mixed, large = examples(DEFAULT)
    base, packed, dual, seq = map(estimate, (a, odd, mixed, large))
    check(base["links"]["camera-bus"]["minUs"] == 30000 and base["peakBytes"] == 106000000, "A")
    check(packed["heads"]["Top"] == dict(minRowBytes=3674, frameBytes=7602176,
                                         unpackBytes=10031104, poolBytes=35266560), "packed")
    check(dual["links"]["shared"]["burstBytes"] == 66874368 and
          dual["overBudget"] == ["link/shared"] and dual["peakBytes"] == 232525952, "mixed")
    check(seq["overBudget"] == ["memory"] and seq["peakBytes"] == 1407959552, "large")
    split = deepcopy(mixed)
    split["heads"][1]["link"] = "separate"
    split["linksBps"]["separate"] = 1000000000
    check(estimate(split)["overBudget"] == [], "split bus")
    check(estimate(dict(a, hostLimitBytes=base["peakBytes"]))["overBudget"] == [], "memory boundary")
    check(estimate(dict(a, hostLimitBytes=base["peakBytes"] - 1))["overBudget"] == ["memory"], "memory -1")
    check(estimate(dict(a, linksBps={"camera-bus": 125000000}))["links"]["camera-bus"]["minUs"]
          == 96000, "payload lower bound")
    check(estimate(dict(large, cycleUs=1000000))["overBudget"] == ["rate/Top", "memory"], "rate")
    for patch, reason in [
        ({"stride": 3673}, "stride/payload"), ({"wireFrameBytes": 7524351}, "stride/payload"),
        ({"width": 0}, "width"), ({"slots": True}, "slots"),
        ({"stride": MAX_BYTES}, "frameBytes"), ({"resident": MAX_BYTES}, "poolBytes"),
        ({"slots": MAX_BYTES}, "burstBytes"), ({"pixelType": "unknown"}, "head/format")
    ]:
        bad = deepcopy(odd)
        bad["heads"][0].update(patch)
        try:
            estimate(bad)
        except ValueError as e:
            check(str(e) == reason, (patch, str(e)))
        else:
            raise AssertionError(patch)
    change = deepcopy(a)
    change["heads"][0]["stride"] += 64
    check(binding_status(base, estimate(change)) == "hold-and-recheck", "drift")
    check(binding_status(base, estimate(dict(a, id="new label"))) == "same-input-only", "label")
    check(all(x["qualification"] == "unmeasured" for x in (base, packed, dual, seq)), "qualification")
    print("capacity self-test passed (synthetic only)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("file", type=Path, nargs="?", default=DEFAULT)
    args = parser.parse_args()
    if args.self_test:
        self_test()
    else:
        print(json.dumps([estimate(x) for x in examples(args.file)], indent=2, ensure_ascii=False))
