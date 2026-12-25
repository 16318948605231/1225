"""Static design examples for field-diagnostics.md. Never invokes HALCON."""
from __future__ import annotations
import csv
import json
from decimal import Decimal as D
from collections import defaultdict
from itertools import product
import math
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def table(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

# All numbers below belong to the small, explicit fixtures. No production defaults.
def finite(value):
    try:
        return type(value) in (int,float,D) and math.isfinite(value)
    except (OverflowError, ValueError):
        return False


def signed_angle(rad):
    if not finite(rad):
        raise ValueError("Angle")
    theta = math.remainder(rad, math.tau)
    return -math.pi if theta == math.pi else theta


def rigid_pair(data, case):
    profile = data["guardExamples"]
    pts = {**data["nominal"], **data["measured"], **case}
    p1, p2, q1, q2 = [pts[k] for k in ("P1", "P2", "Q1", "Q2")]
    points = (p1,p2,q1,q2,data["query"])
    if not all(isinstance(pair,(list,tuple)) and len(pair) == 2 for pair in points):
        raise ValueError("PointDimension")
    if not all(finite(x) for pair in points for x in pair):
        raise ValueError("NonFinite")
    bounds = ("minimumBaselineMm","maxDistanceErrorMm","maxAbsAngleDeg","maxHoldoutErrorMm")
    holdout = case.get("holdoutErrorMm",0)
    if not all(finite(profile.get(k)) and profile[k] >= 0 for k in bounds):
        raise ValueError("InvalidLimit")
    if profile["minimumBaselineMm"] == 0 or profile["maxAbsAngleDeg"] > 180:
        raise ValueError("InvalidLimit")
    if not finite(holdout) or holdout < 0:
        raise ValueError("Holdout")
    if case.get("orderVerified", True) is not True:
        raise ValueError("Order")
    nominal, measured = math.dist(p1, p2), math.dist(q1, q2)
    if not finite(nominal) or not finite(measured):
        raise ValueError("NonFinite")
    if min(nominal, measured) < profile["minimumBaselineMm"]:
        raise ValueError("Baseline")
    if abs(nominal - measured) > profile["maxDistanceErrorMm"]:
        raise ValueError("Distance")
    a = math.atan2(p2[1]-p1[1], p2[0]-p1[0])
    b = math.atan2(q2[1]-q1[1], q2[0]-q1[0])
    theta = signed_angle(b-a)
    if abs(math.degrees(theta)) > profile["maxAbsAngleDeg"]:
        raise ValueError("Angle")
    if holdout > profile["maxHoldoutErrorMm"]:
        raise ValueError("Holdout")
    x, y = data["query"]
    dx, dy = x-p1[0], y-p1[1]
    mapped = (math.degrees(theta), q1[0]+math.cos(theta)*dx-math.sin(theta)*dy,
            q1[1]+math.sin(theta)*dx+math.cos(theta)*dy)
    if not all(finite(component) for component in mapped):
        raise ValueError("NonFinite")
    return mapped


def mark_pair(a, b=("Valid", "Valid"), *, complete=True, a_consistent=True,
              b_consistent=True, signed=True):
    """Return selected group and count of backup searches, never individual mixed points."""
    if not complete or not a_consistent:
        return None, 0
    pair = ("Valid", "Valid")
    if a == pair:
        return "A", 0
    allowed = {"Valid", "NoCandidate", "SingleCandidateBelowScore"}
    if not signed or len(a) != 2 or not set(a) <= allowed:
        return None, 0
    return ("B" if b == pair and b_consistent else None), 1


def presence(p, e, empty, *, observable=True, quality=True, dnp=False):
    """D02 ratio example. The empty flag includes the approved full search."""
    if any(v is not None and (not finite(v) or not 0 <= v <= 1) for v in (p,e)):
        raise ValueError("InvalidRatio")
    if not observable:
        return "NotObservable", "NotObservable"
    if not quality or p is None or e is None:
        return "CounterEvidenceInsufficient", "Uncertain"
    present = p >= D("0.7")
    exposed = e >= D("0.8")
    if present and (exposed or empty):
        return "Conflict", "Uncertain"
    if present:
        return "PresentConfirmed", "NG" if dnp else "OK"
    if empty and exposed:
        return "EmptyConfirmed", "OK" if dnp else "NG"
    return "CounterEvidenceInsufficient", "Uncertain"


def fixture_output(key, sample):
    """Evaluate the specified sample dimensions only. Inputs are already measured."""
    def check_finite(obj):
        if isinstance(obj, dict):
            for value in obj.values():
                check_finite(value)
        elif isinstance(obj, list):
            for value in obj:
                check_finite(value)
        elif isinstance(obj, (float, D)) and not finite(obj):
            raise ValueError("NonFinite")

    check_finite(sample)
    x = sample
    for k in ("p", "e", "overlap", "sat", "confidence", "s", "support"):
        if k in x and x[k] is not None:
            if not finite(x[k]) or not 0 <= x[k] <= 1:
                raise ValueError("InvalidRatio")
    if key == "D01" and any(not finite(v) or not 0 <= v <= 1 for v in x["peaks"]):
        raise ValueError("InvalidScore")
    for k in ("gray","pins","observations"):
        if k in x and len(x[k]) != 3:
            raise ValueError("MissingZone")
    if key == "D07" and any(not finite(v) or not 0 <= v <= 255 for v in x["gray"]):
        raise ValueError("InvalidDN")
    if key == "Z03" and (type(x["n"]) is not int or not 0 <= x["n"] <= 200):
        raise ValueError("InvalidGrid")
    if key == "Z05" and len(x["h"]) != 2:
        raise ValueError("MissingEnd")
    if key == "D14" and x["grade"] is not None and x["grade"] > 4:
        raise ValueError("InvalidGrade")

    def result(pass_rule):
        return "OK" if pass_rule else "NG"

    u, n = "Uncertain", "NotObservable"
    if key == "D01":
        peaks = x["peaks"]
        return "OK" if len(peaks) == 1 and peaks[0] >= D(".65") else u
    if key == "D02":
        return presence(**x)[1]
    if key == "D03":
        return result(abs(x["x"]-D(".12")) <= D(".04") and x["overlap"] >= D(".60"))
    if key == "D04":
        a = x["anchors"]
        if not a:
            return n
        return result(a[0] % 360 == 0) if len(a) == 1 else u
    if key == "D05":
        if x["library"] is None:
            return n
        return result(x["library"] == "A" or (x["library"] == "B" and x["valid"]))
    if key == "D06":
        return u if "blocked" in x["pins"] else result(x["pins"] == ["pair"] * 3)
    if key == "D07":
        return u if x["sat"] > D(".1") else result(all(50 <= i <= 180 for i in x["gray"]))
    if key == "D08":
        if x["raw"] == "none":
            return "OK"
        return "NG" if x["raw"] == "path" and x["width"] >= D(".04") else u
    if key in ("D09", "D16"):
        if key == "D16" and not x["ends"]:
            return n
        limit = D(".03") if key == "D09" else D(".01")
        return u if x["gap"] is None else result(x["gap"] <= limit)
    if key == "D10":
        count = len({item for item, area in x["items"] if area >= D(".02")})
        return f"{result(count == 0)}:{count}"
    if key == "D11":
        return u if x["drift"] else result(x["length"] <= D(".2"))
    if key == "D12":
        return u if x["confidence"] < D(".9") else result(x["text"] == "A10")
    if key == "D13":
        return u if x["s"] < D(".15") else result(x["gap"] <= D(".05"))
    if key == "D14":
        if not x["judge"]:
            return "OK:NotRated"
        grade = x["grade"]
        return u if grade is None or grade < 0 else result(grade >= 2)
    if key == "D15":
        return {"cross":"ApplyExclusion", "blank":"KeepUnit", "ambiguous":u}[x["evidence"]]
    if key == "D17":
        if x["dx"] is None or x["dy"] is None:
            return u
        return result(x["dx"]**2+x["dy"]**2 <= D(".05")**2)
    if key == "D18":
        return u if not x["agree"] else result(x["clearance"] >= D(".08"))
    if key == "Z01":
        return u if x["support"] < D(".8") else result(D(".8") <= x["h"] <= D("1.2"))
    if key == "Z02":
        h = sorted(x["h"])
        return u if len(h) < 3 else result(D(".10") <= sum(h[-3:-1])/D(2) <= D(".20"))
    if key == "Z03":
        area = x["n"]*D(".0002")
        volume = area*max(x["h"], 0)
        return u if x["hole"] else result(D(".03") <= area <= D(".04") and
                                          D(".004") <= volume <= D(".006"))
    if key == "Z04":
        return {(0,0,0):"OK", (-1,-1,-1):"NG"}.get(tuple(x["observations"]), u)
    if key == "Z05":
        a, b = x["h"]
        return result(max(a,b) <= D(".1") and abs(a-b) <= D(".04"))
    if key == "Z06":
        r = x["r"]
        return u if None in r or len(r) != 4 else result(max(r)-min(r) <= D(".15"))
    if key == "Z07":
        if x["pairs"] != 1:
            return u
        return "Rise" if x["h"] >= D(".04") else "Flat"
    if key == "Z08":
        if x["v"] == 0:
            return "NG:UndefinedCentroid"
        return result(D(".8") <= x["v"]/D(".01") <= D("1.2"))
    raise ValueError(key)


class DesignExamples(unittest.TestCase):
    def test_every_registered_route_has_exactly_one_field_card(self):
        ids = {r["algorithmId"] for r in table("vision/algorithm-authority.csv")}
        source = (ROOT / "vision/field-diagnostics.md").read_text(encoding="utf-8")
        labels = re.findall(r"^\|((?:D|Z)\d\d) ", source, re.M)
        self.assertEqual(ids, set(labels))
        self.assertEqual(len(ids), len(labels))

    def test_route_fixtures_match_parameters_actions_and_78_outputs(self):
        samples = table("vision/route-verdicts.csv")
        self.assertEqual(len(samples), 26)
        ids = {r["algorithmId"] for r in samples}
        self.assertEqual(len(ids), 26)
        fields = defaultdict(list)
        for p in table("vision/parameter-schemas.csv"):
            fields[p["algorithmId"]].append(p["parameterId"])
        self.assertEqual(set(fields), ids)
        for name in ("vision/algorithm-authority.csv", "vision/route-performance.csv",
                     "ui/inspection-recipes.csv"):
            routes = table(name)
            self.assertCountEqual([(r["algorithmId"],r["routeId"]) for r in routes],
                                  [(r["algorithmId"],r["routeId"]) for r in samples])
        actions = {r["algorithmId"]: r["operation"] for r in table("ui/inspection-recipes.csv")}
        for bad in [float("nan"), D("Infinity"), -math.inf]:
            with self.assertRaisesRegex(ValueError, "NonFinite"):
                fixture_output("D01", {"peaks":[bad]})
            with self.assertRaisesRegex(ValueError, "InvalidRatio"):
                presence(bad, D(".1"), False)
        for key,bad in [("D01",{"peaks":[1.01]}), ("D03",{"overlap":-1}),
                        ("D07",{"gray":[128,128]}), ("D07",{"gray":[128,128,256]}),
                        ("D14",{"grade":5}), ("Z03",{"n":201}), ("Z05",{"h":[0]})]:
            with self.assertRaises(ValueError):
                fixture_output(key, bad)
        for row in samples:
            key = row["algorithmId"]
            self.assertTrue(all(value and value.strip() for value in row.values()), key)
            self.assertEqual(row["parameterKeys"].split(), fields[key])
            self.assertEqual(row["operation"], actions[key])
            self.assertEqual(len({row[t+"Input"] for t in ("normal","boundary","abnormal")}), 3)
            for t in ("normal", "boundary", "abnormal"):
                with self.subTest(route=key, case=t):
                    data = json.loads(row[t+"Input"], parse_float=D)
                    self.assertEqual(fixture_output(key, data), row[t+"Expected"])

    def test_point_pair_maps_locally_then_rotates_about_first_point(self):
        source = "vision/fixtures/mark-point-pair.json"
        data = json.loads((ROOT / source).read_text(encoding="utf-8-sig"))
        self.assertEqual(data["coordinateSystem"], "CartesianXY_mm_y_up")
        self.assertEqual(data["pointOrder"], "P1_then_P2")
        self.assertEqual(data["model"], "two_point_rigid_no_scale")
        self.assertEqual(data["sourceOfTruth"], source)
        self.assertEqual(len(data["orientationCases"]), 4)
        self.assertEqual(len(data["negativeCases"]), 6)
        for name in ("vision/geometry.md", "product/benchmark.md"):
            source_text = (ROOT / name).read_text(encoding="utf-8-sig")
            self.assertIn(source, source_text)
            self.assertNotRegex(source_text, r"(?:Q1|A′)\s*=\s*\(\d")
        for case in [data["expected"], *data["orientationCases"]]:
            self.assertEqual(len(case["mapped"]),2)
            self.assertTrue(all(finite(v) for v in [case["thetaDeg"],*case["mapped"]]))
            observed = rigid_pair(data, case)
            for actual, target in zip(observed, [case["thetaDeg"], *case["mapped"]], strict=True):
                self.assertAlmostEqual(actual, target)
        for case in [*data["negativeCases"], {"Q1":[math.nan,0],"reason":"NonFinite"}]:
            with self.assertRaisesRegex(ValueError, "^"+case["reason"]+"$"):
                rigid_pair(data, case)
        for pt in ([],[1],[1,2,3],[1,None],[True,1],[1,-math.inf]):
            with self.assertRaises(ValueError):
                rigid_pair(data, {"P2":pt})
            with self.assertRaises(ValueError):
                rigid_pair({**data,"query":pt}, {})
        for k,v in [("minimumBaselineMm",0),("minimumBaselineMm",math.nan),
                    ("maxAbsAngleDeg",181),("maxDistanceErrorMm",-1),
                    ("maxHoldoutErrorMm",math.inf)]:
            with self.assertRaisesRegex(ValueError, "InvalidLimit"):
                rigid_pair({**data,"guardExamples":{**data["guardExamples"], k:v}}, {})
        for bad in (math.nan,math.inf,-1):
            with self.assertRaisesRegex(ValueError, "Holdout"):
                rigid_pair(data, {"holdoutErrorMm":bad})
        for angle in (180,-180,540,-540):
            self.assertEqual(math.degrees(signed_angle(math.radians(angle))), -180)
        self.assertAlmostEqual(math.degrees(signed_angle(math.radians(-358))),2)
        self.assertAlmostEqual(math.degrees(signed_angle(math.radians(358))),-2)
        self.assertEqual(math.degrees(signed_angle(0)),0)
        flipped = {**data, "guardExamples":{**data["guardExamples"],"maxAbsAngleDeg":180}}
        q1 = data["measured"]["Q1"]
        offset = data["nominal"]["P2"][0]-data["nominal"]["P1"][0]
        self.assertEqual(rigid_pair(flipped, {"Q2":[q1[0]-offset,q1[1]]})[0],-180)
        for bad in (math.nan, -math.inf, math.inf):
            with self.assertRaises(ValueError):
                signed_angle(bad)
        # Collinearity only applies when fitting affine coordinates or a height plane.
        def full_rank(a,b,c):
            return (b[0]-a[0])*(c[1]-a[1]) != (c[0]-a[0])*(b[1]-a[1])
        self.assertFalse(full_rank((1,2),(2,2),(3,2)))
        self.assertTrue(full_rank((1,2),(2,2),(3,3)))

    def test_mark_backup_is_one_complete_group_only(self):
        allowed = ("Valid", "NoCandidate", "SingleCandidateBelowScore")
        blocked = ("Ambiguous","WrongOrder","CrossSide","RefinementFailed","FrameMissing",
                   "CalibrationInvalid","Timeout","SearchTruncated","Unknown")
        self.assertEqual(mark_pair(("NoCandidate",)), (None,0))
        self.assertEqual(mark_pair(("Valid","Valid","NoCandidate")), (None,0))
        for a in product(allowed+blocked, repeat=2):
            if any(point in blocked for point in a):
                self.assertEqual(mark_pair(a), (None,0))
            elif a == ("Valid","Valid"):
                self.assertEqual(mark_pair(a), ("A",0))
            else:
                self.assertEqual(mark_pair(a), ("B",1))
                self.assertEqual(mark_pair(a, ("Valid","NoCandidate")), (None,1))
                self.assertEqual(mark_pair(a, b_consistent=False), (None,1))
                self.assertEqual(mark_pair(a, signed=False), (None,0))
            self.assertEqual(mark_pair(a, complete=False), (None,0))
            self.assertEqual(mark_pair(a, a_consistent=False), (None,0))

    def test_presence_not_measured_is_distinct_from_measured_low(self):
        rows = [
            (D(".7"),D(".1"),False,True,True,"PresentConfirmed","OK","NG"),
            (D(".1"),D(".8"),True,True,True,"EmptyConfirmed","NG","OK"),
            (D(".7"),D(".8"),False,True,True,"Conflict","Uncertain","Uncertain"),
            (D(".8"),None,False,True,True,"CounterEvidenceInsufficient","Uncertain","Uncertain"),
            (D(".1"),D(".9"),False,True,True,"CounterEvidenceInsufficient","Uncertain","Uncertain"),
            (D(".1"),D(".2"),True,True,True,"CounterEvidenceInsufficient","Uncertain","Uncertain"),
            (D(".7"),D(".1"),False,True,False,"CounterEvidenceInsufficient","Uncertain","Uncertain"),
            (None,None,False,False,False,"NotObservable","NotObservable","NotObservable"),
        ]
        for bad in (D("-0.001"), D("1.001")):
            with self.assertRaisesRegex(ValueError,"InvalidRatio"):
                presence(D(".7"),bad,False)
        truth = (ROOT / "vision/two-d.md").read_text(encoding="utf-8-sig")
        for p,e,empty,observable,quality,state,fitted,dnp in rows:
            self.assertIn(f"|{state}|{fitted}|{dnp}|", truth)
            for flag, verdict in [(False,fitted),(True,dnp)]:
                self.assertEqual(presence(p,e,empty,observable=observable,quality=quality,dnp=flag),
                                 (state,verdict))

    def test_stitch_union_excludes_holes_and_counts_owned_instances(self):
        required, left, right = set(range(6)), set(range(4)), set(range(2,6))
        self.assertEqual(left | right, required)
        self.assertEqual(len(left & right), 2)
        self.assertEqual(required - ((left-{2}) | (right-{2})), {2})
        self.assertEqual(len((left-{2}) | (right-{2})), 5)
        self.assertEqual(fixture_output("D10", {"items":[["A",1],["A",1]]}), "NG:1")
        self.assertEqual(fixture_output("D10", {"items":[["A",1],["B",1]]}), "NG:2")

    def test_half_pixel_return_example_is_single_inverse(self):
        # The signed centre convention is a design example pending HALCON verification.
        def restore(crop_start, p, source, resized):
            if not all(finite(x) for x in (crop_start,p,source,resized)):
                raise ValueError("NonFinite")
            if not 0 < resized <= source or crop_start < 0 or not 0 <= p <= resized-1:
                raise ValueError("SampleDomain")
            return crop_start+(p+0.5)*source/resized-0.5
        original = (restore(100,10,100,50),restore(200,20,158,79))
        for size in (101,159):
            for w in (size//2, size//2+1):
                for p in (0, w/3, w-1):
                    restored = restore(100,p,size,w)
                    self.assertAlmostEqual((restored-100+0.5)*w/size-0.5,p)
        for p in (-1,50,math.nan):
            with self.assertRaises(ValueError):
                restore(100,p,100,50)
        self.assertEqual(original, (120.5, 240.5))

    def test_equal_weight_fusion_accepts_only_within_agreement_gate(self):
        heights = [.120, .126]
        self.assertAlmostEqual(sum(heights)/len(heights), .123)
        heights.append(.160)
        self.assertGreater(max(heights)-min(heights), .020)

    def test_grid_observed_volume_never_fills_missing_cells(self):
        full_area, unit_area, height, missing = .01 * .02 * 200, .01 * .02, .15, 20
        observed_area = full_area - missing*unit_area
        observed_volume = observed_area*height
        self.assertAlmostEqual(observed_area, .036)
        self.assertAlmostEqual(observed_volume, .0054)
        self.assertAlmostEqual(observed_area/full_area, .9)

    def test_operators_remain_unmeasured_and_statuses_distinct(self):
        text = (ROOT / "vision/field-diagnostics.md").read_text(encoding="utf-8")
        for token in ("Incomplete", "NotObservable", "Uncertain", "批准 Skip",
                      "未调用原生 HALCON", "不能把缺证"):
            self.assertIn(token, text)

if __name__ == "__main__":
    unittest.main(verbosity=2)
