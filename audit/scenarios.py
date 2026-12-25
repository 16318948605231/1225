"""Independent acceptance vectors. No GUI, controller, HALCON or production data."""
from pathlib import Path
from itertools import permutations, product
import csv, json, math, unittest, hashlib, runpy
ROOT = Path(__file__).resolve().parents[1]

def table(name):
    with (ROOT/name).open(encoding="utf-8-sig",newline="") as fh:
        return list(csv.DictReader(fh))

def digest(data):
    # Deterministic illustration, not the production artifact serializer.
    return hashlib.sha256(json.dumps(data,sort_keys=True,allow_nan=False).encode()).hexdigest()

class Scenarios(unittest.TestCase):
    def test_role_audit(self):
        jobs=table("delivery/operator-cases.csv")
        sims=table("audit/role-audit.csv")
        pages={x["pageId"]:set(x["roles"].split("|")) for x in table("ui/pages.csv")}
        walks=table("ui/walkthroughs.csv")
        self.assertEqual(len(sims),21)
        self.assertEqual({w["walkId"] for w in walks},set(" ".join(s["walks"] for s in sims).split()))
        for job,sim in zip(jobs,sims,strict=True):
            for k in ("id","manual","role","pages"):
                self.assertEqual(sim[k],job[k],job["id"])
            self.assertTrue(all(s.strip() for s in sim.values()))
            self.assertEqual(sim["status"],"文档推演，岗位未测")
        for row in jobs+walks:
            for k in row["pages"].split():
                self.assertIn(row["role"],pages[k],k)
        self.assertNotIn("Maintenance",pages["UI076"])

    def test_assignment_paths_and_api(self):
        schedule=runpy.run_path(str(ROOT/"delivery/schedule.py"))
        for skip,want,exclude in [
                ({"KH","K3","KM","KX"},{"APP2","G1","U01-2D"},{"G2","G3","P06-B"}),
                ({"K3","KM","KX"},{"G2","LIVE2"},{"G3","P04-B","P06-B"})]:
            plan=schedule["waves"](4,skip)
            schedule["check"](plan,4,skip)
            actual=set(sum(plan,[]))
            self.assertTrue(want<=actual and not actual&exclude)
        deps={x["id"]:set(x["deps"].split()) for x in table("design/modules.csv")}
        for caller,allowed,blocked in [("U01",{"P03","P04","P06"},{"V01","H01","V02","V03"}),
                                       ("P06",{"P04","V01"},{"P03","H01"}),
                                       ("P04",{"P03","P05"},{"V01","H01","V02"})]:
            self.assertTrue(allowed<=deps[caller] and not blocked&deps[caller],caller)

    def test_preview_order_and_source(self):
        # Every token belongs to the current work session and immutable input.
        key=("session","panel1","unit1","Top","CR7","D04","src-1","frames-1","draft-1","alg-1","param-1")
        for order in permutations((1,2,3)):
            current=(*key,3)
            state="ExpiredByEdit"
            for seq in order:
                if (*key,seq)==current:
                    state="CurrentPreview-3"
            self.assertEqual(state,"CurrentPreview-3")
            for i in range(len(key)):
                token=list(current)
                token[i]="changed"
                self.assertNotEqual(tuple(token),current)
        # A newer failure must not bring back the previous green result.
        display=(2,"MissingFrame")
        for late in [(1,"OK"),(1,"NG")]:
            if late[0]==display[0]:display=late
        self.assertEqual(display,(2,"MissingFrame"))

    def test_startup_is_not_production(self):
        def state(hardware,writable,backlog,central,policy,mes):
            db=("StorageFailed" if not writable else "Online" if central else
                "Buffered" if backlog else "UsingLocal")
            return hardware,hardware and writable and (policy!="Required" or mes),db
        for h,w,b,c,m in product((True,False),repeat=5):
            for policy in ["Disabled","Optional","Required"]:
                login,accept,db=state(h,w,b,c,policy,m)
                self.assertEqual(login,h)
                self.assertEqual(accept,all((h,w,policy in ("Disabled","Optional") or m)))
                self.assertEqual(db=="Buffered",w and b and not c)

    def test_slot_reuse(self):
        # Equal physical requirements, all eligible for reuse in one visit.
        base=dict(side="T",camera="A",visit="v",mode="Mono8",lights=(40,0),exposure=300,gain=1,
                  phase=None,cycle=1,calibration="c",trigger="hardware")
        group=[base,base,dict(base,lights=(0,55),exposure=500),dict(base,exposure=350)]
        self.assertEqual(len({digest(x) for x in group}),3)
        for k in base:self.assertNotEqual(digest(base),digest(dict(base,**{k:"changed"})),k)
        self.assertNotEqual(digest(dict(base,phase=1)),digest(dict(base,phase=2)))

    def test_paths(self):
        # 2 x 2 mm grid. No obstacles, fixed start, one visit at a time.
        pts={"a":(0,0),"b":(10,0),"c":(0,8),"d":(10,8)}
        def validate(order,fly=False,qualified=False):
            if sorted(order)!=sorted(pts) or order[0]!="a" or (fly and not qualified):
                raise ValueError("blocked")
            return sum(math.dist(pts[a],pts[b]) for a,b in zip(order,order[1:]))
        self.assertAlmostEqual(validate("abcd"),20+math.sqrt(164))
        self.assertEqual(validate("abdc"),28)
        path="a"
        while len(path)<4:
            path+=min(set(pts)-set(path),key=lambda x:(math.dist(pts[path[-1]],pts[x]),x))
        self.assertEqual((path,validate(path)),("acdb",26))
        self.assertEqual(validate("acdb",True,True),26)
        for x in ["abc","aabd","abcdc","bacd","abcX"]:
            self.assertRaises(ValueError,validate,x)
        self.assertRaises(ValueError,validate,"abcd",True)
        fields={r["parameterId"]:r["legalDomain"] for r in table("vision/profile-parameters.csv") if r["profileId"]=="Capture"}
        self.assertEqual(fields["PathMode"],"Raster|Serpentine|Optimized|Manual")
        self.assertEqual(fields["MotionMode"],"StopAndGo|Fly")

    def test_stable_profile_and_clamp(self):
        plan={"caps":["T:2449:3712","B:4096:8192"],"order":["t1","b1"],"lights":[40,0]}
        def pack(n,p):
            pd=digest(p)
            profile=digest(dict(planDigest=pd,hardware="lab",recipe="rev31",scope="TwoHead"))
            return dict(planDigest=pd,profile=profile,run=n,expectedClampEpoch=n+30,session=3,trigger=n*2)
        a,b=pack(1,plan),pack(2,plan)
        self.assertEqual(a["profile"],b["profile"])
        self.assertNotEqual(a["profile"],pack(1,dict(plan,lights=[41,0]))["profile"])
        def linked(ticket,obs):
            return obs is not None and obs.get("fresh") and obs.get("clamped") and all(
                ticket[k]==obs.get(k) for k in ("run","expectedClampEpoch","session"))
        receipt=dict(a,fresh=True,clamped=True)
        self.assertTrue(linked(a,receipt))
        for obs in [None,receipt,dict(receipt,run=2),dict(b,fresh=False,clamped=True),dict(b,fresh=True,clamped=False)]:
            self.assertFalse(linked(b,obs))

    def test_next_unbound_board(self):
        for order in permutations(("enable","accept2")):
            active=31
            board={1:(31,31)}
            for event in (*order,"accept3"):
                if event=="enable":active=32
                else:board[int(event[-1])]=(active,active)
            first=2 if order[0]=="enable" else 3
            self.assertEqual(board,{n:((31,31) if n<first else (32,32)) for n in (1,2,3)})
        def update(objects,observed):
            if any(objects[k]!=v for k,v in observed.items()):return objects
            return {k:v+int(k in observed) for k,v in objects.items()}
        original={"T/A":4,"T/B":2,"B/A":1}
        self.assertEqual(update(original,{"T/A":4,"T/B":1}),original)
        self.assertEqual(update(original,{"T/A":4}),{"T/A":5,"T/B":2,"B/A":1})

    def test_pattern_provenance(self):
        planned=[(head,i,"P"+str(i),100+i+10*d) for d,head in enumerate("LR") for i in range(3)]
        def complete(items):
            # Compare by actual trigger sequence, never by callback arrival.
            return sorted(items,key=lambda x:x[-1])==planned
        self.assertTrue(complete(list(reversed(planned))))
        self.assertFalse(complete(planned[:-1]))
        for col,value in enumerate(("R",2,"scaled",99)):
            altered=list(planned)
            r=list(altered[0])
            r[col]=value
            altered[0]=tuple(r)
            self.assertFalse(complete(altered))

    def test_register_references(self):
        log=table("audit/issues.csv")
        src={s["sourceId"]:s["requirementIds"].split() for s in table("00-Requirements/sources.csv")}
        requirements={s["id"]:s for s in table("product/requirements.csv")}
        tasks={s["id"]:s for s in table("delivery/tasks.csv")}
        pages={s["pageId"] for s in table("ui/pages.csv")}
        routes={s["algorithmId"] for s in table("vision/algorithm-authority.csv")}
        self.assertEqual(len({x["issueId"] for x in log}),len(log))
        for x in log:
            rid=x["requirementId"]
            self.assertIn(rid,src[x["sourceId"]])
            self.assertIn(x["task"],requirements[rid]["tasks"].split())
            # A related page can sit outside the primary requirement's page list.
            for ref in x["pageOrRoute"].split():
                self.assertTrue(ref in pages or ref in routes or ref==x["task"], (x["issueId"],ref))
            self.assertEqual(x["owner"],tasks[x["task"]]["owner"])
            self.assertTrue(all(v.strip() for v in x.values()))
            self.assertTrue((ROOT/x["file"]).is_file())
            self.assertIn(x["location"],(ROOT/x["file"]).read_text(encoding="utf-8-sig"),x["issueId"])
            self.assertIn(x["severity"],("阻断","高","中","低"))
        self.assertTrue({"C001","C003","H01","U01","X01","X02","X03","X04"}<={x["issueId"] for x in log})

if __name__=="__main__":
    unittest.main(verbosity=2)
