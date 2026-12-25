"""Read-only guide validation. Python 3.10+, standard library, SQLite >= 3.37."""
from pathlib import Path
import argparse, json, csv, graphlib, re, sqlite3, runpy, hashlib, subprocess
from urllib.parse import unquote
root = Path(__file__).resolve().parents[1]

def require(condition, message):
    if not condition:
        raise ValueError(message)

def rows_of(name):
    with (root/name).open(encoding="utf-8-sig", newline="") as source:
        data=csv.DictReader(source)
        header=data.fieldnames
        require(header and all(header) and len(set(header))==len(header), name+" header")
        rows=list(data)
    require(rows and all(None not in r and None not in r.values() for r in rows), name+" malformed")
    return rows

def table(name, key="id"):
    rows=rows_of(name)
    require(key in rows[0], name+" missing key "+key)
    result={x[key]:x for x in rows}
    require(len(result)==len(rows) and all(k and k==k.strip() for k in result),name+" duplicate or empty key")
    return result

def dag(rows, field):
    graph = {name:set(row[field].split()) for name,row in rows.items()}
    closure = {}
    for key in graphlib.TopologicalSorter(graph).static_order():
        require(key in rows,"unknown dependency "+key)
        closure[key] = graph[key].union(*(closure[p] for p in graph[key]))
    return graph,closure

def file(path):
    resolved = path.resolve()
    require(resolved.is_relative_to(root) and resolved.is_file(), "missing or external "+str(path))

def database():
    db = sqlite3.connect(":memory:")
    db.executescript((root/"design/station.sql").read_text(encoding="utf8"))
    run = db.execute
    count = 0
    def reject(sql, args=()):
        nonlocal count
        run("SAVEPOINT negative")
        try:
            run(sql, args)
        except sqlite3.IntegrityError:
            count+=1
        else:
            raise AssertionError("invalid write accepted "+sql)
        finally:
            run("ROLLBACK TO negative")
            run("RELEASE negative")
    def obj(number):
        digest=f"{number:064x}"
        run("INSERT INTO object_ref VALUES(?,1,'test',null,'now')",(digest,))
        return digest
    digest=obj(0)
    run("INSERT INTO revision VALUES('rev','family','fixture',1,?,'actor','now')",(digest,))
    run("INSERT INTO work_order VALUES('w','s','l','o','lot','rev',7,'Active',1)")
    for key in "12345678":
        run("INSERT INTO passage VALUES(?,'s','L',?,'code','w','now')",(key,key))
        run("INSERT INTO run VALUES(?,?,null,?,?,'rev','rev',?,'now')",
            (key,key,'Replay' if key=='3' else 'Live','Service' if key=='3' else 'Production',digest))
    scope="INSERT INTO run_scope VALUES(?,'rev',?,?,?,1)"
    bind="INSERT INTO head_binding VALUES(?,?,?,?,'rev',?,1)"
    end="INSERT INTO head_receipt VALUES(?,?,?,?,? ,?,?)"
    complete="INSERT INTO result VALUES(?,'Completed','OK',?,null,'now')"
    def top(k):
        run(scope,(k,1,1,1))
        run(bind,(k,1,'H1','AX1',digest))
        run(end,(k,1,'H1',digest,1,'Completed',digest))
    for key in '1234567':
        top(key)
    reject(complete,('8',digest))
    for i,e,q in [(1,1,3),(1,3,1),(3,1,3),(3,0,0),(3,3,0),(0,1,1)]:
        reject(scope,('8',i,e,q))
    run(scope,('8',3,3,3))
    run(bind,('8',1,'H1','AX1',digest))
    reject(bind,('8',2,'H1','AX2',digest))
    reject(bind,('8',2,'H2','AX1',digest))
    reject(bind,('2',2,'H2','AX2',digest))
    run(bind,('8',2,'H2','AX2',digest))
    run(end,('8',2,'H2',digest,1,'Completed',digest))
    reject(complete,('8',digest))
    reject(end,('8',2,'H2',digest,1,'Completed',digest))
    reject(end,('8',1,'H2',digest,1,'Completed',digest))
    reject(end,('8',1,'H1',digest,2,'Completed',digest))
    reject(end,('8',1,'H1',obj(900),1,'Completed',digest))
    run("SAVEPOINT missing")
    run(end,('8',1,'H1',digest,1,'Incomplete',digest))
    reject(complete,('8',digest))
    run("ROLLBACK TO missing")
    run("RELEASE missing")
    run(end,('8',1,'H1',digest,1,'Completed',digest))
    run("INSERT INTO panel_unit VALUES('8','U1',null),('8','U2',null),('7','U1',null)")
    exclude="INSERT INTO unit_exclusion VALUES('8',?,?,1,'rev',?)"
    reject(exclude,('7','U1',digest))
    run(exclude,('8','U1',digest))
    run(complete,('8',digest))
    reject(exclude,('8','U2',digest))
    reject("DELETE FROM head_receipt WHERE run_id='8'")
    reject("UPDATE run_scope SET required=1 WHERE run_id='8'")
    reject("INSERT INTO result VALUES('1','Failed','OK',null,'X','now')")
    run("INSERT INTO result VALUES('1','Failed',null,null,'X','now')")
    for key in '234567':
        run("INSERT INTO result VALUES(?,'Completed',?,?,null,'now')",(key,'NG' if key=='4' else 'OK',digest))
    def route(key,passage,seq):
        return f"INSERT INTO route_action VALUES('a{seq}','{passage}','{key}','dev','E',{seq},'Pass','Requested',null)"
    def permit(seq,key,version=0):
        run("INSERT INTO pass_permit VALUES(?,?,?,?)",('a'+str(seq),str(key),version,obj(100+seq)))
    def reject_permit(seq,key,version):
        reject("INSERT INTO pass_permit VALUES(?,?,?,?)",('a'+str(seq),str(key),version,obj(100+seq)))
    reject(route(1,1,1))
    reject(route(3,3,2))
    reject(route(2,4,3))
    reject(route(2,2,4))
    reject("INSERT INTO review_head(run_id,status) VALUES('1','Pending')")
    finding="INSERT INTO finding VALUES(?,?,?,'rule','high',?,?)"
    reject(finding,('1','1','target',digest,1))
    # A permit without its matching route must never survive a commit.
    db.commit()
    permit(4,2)
    try:
        db.commit()
    except sqlite3.IntegrityError:
        count+=1
        db.rollback()
    else:
        raise AssertionError("orphan permit committed")
    require(not run("SELECT 1 FROM pass_permit").fetchone(),"permit rollback")
    permit(4,2)
    reject(route(2,2,4).replace("'Pass'","'Buffer'"))
    reject_permit(7,4,0)
    reject(route(4,4,7))
    run(route(2,2,4))
    run("SAVEPOINT duplicate_route")
    permit(5,2)
    reject(route(2,2,5))
    run("ROLLBACK TO duplicate_route")
    run("RELEASE duplicate_route")
    reject("UPDATE route_action SET stage='Confirmed'")
    run("UPDATE route_action SET stage='Confirmed',proof=?",(obj(1),))
    run("SAVEPOINT after_confirmed")
    permit(6,2)
    reject(route(2,2,6))
    run("ROLLBACK TO after_confirmed")
    run("RELEASE after_confirmed")
    reject("UPDATE route_action SET stage='Requested'")
    reject("UPDATE result SET verdict='OK' WHERE run_id='4'")
    reject("UPDATE run SET purpose='Service'")
    # One physical occurrence, one check. Two distinct occurrences are allowed.
    run(finding,('3','3','other-run',digest,1))
    run(finding,('4A','4','unit-1/D10/area-a/instance-1',digest,1))
    run(finding,('4B','4','unit-1/D10/area-a/instance-2',digest,1))
    reject(finding,('4C','4','unit-1/D10/area-a/instance-1',digest,1))
    reject("UPDATE finding SET required_review=0 WHERE id='4B'")
    # Claim and submit have different CAS predicates. Duplicate requests cannot overwrite the lease.
    reject("INSERT INTO review_head(run_id,status) VALUES('4','Claimed')")
    run("INSERT INTO review_head(run_id,status) VALUES('4','Pending')")
    claim="""UPDATE review_head SET status='Claimed',owner=?,lease=?,epoch='E',expires_utc='2099'
             WHERE run_id='4' AND version=? AND status='Pending' AND lease IS NULL"""
    require([run(claim,('a','L',0)).rowcount,run(claim,('b','M',0)).rowcount]==[1,0],"double claim")
    reject("UPDATE review_head SET owner='b',lease='M' WHERE run_id='4'")
    cas="""UPDATE review_head SET version=version+1 WHERE run_id='4' AND version=0
           AND owner='a' AND lease='L' AND epoch='E' AND expires_utc>'2026' AND status='Claimed'"""
    # Same disposition version: late release/submit from a previous lease cannot affect a new lease.
    run("SAVEPOINT handoff")
    release="""UPDATE review_head SET status='Pending',owner=NULL,lease=NULL,expires_utc=NULL,epoch=NULL
               WHERE run_id='4' AND status='Claimed' AND owner='a' AND lease='L' AND epoch='E' AND version=0"""
    require(run(release).rowcount==1 and run(claim,('b','M',0)).rowcount==1,"handoff")
    require([run(release).rowcount,run(cas).rowcount]==[0,0],"stale lease at unchanged version")
    run("ROLLBACK TO handoff")
    run("RELEASE handoff")
    require([run(cas).rowcount,run(cas).rowcount]==[1,0],"stale CAS")
    run("INSERT INTO review_event VALUES('r','4',1,'c','a','Hold','partial','now',?)",(digest,))
    reject("UPDATE review_event SET decision='Accept'")
    reject("INSERT INTO review_item VALUES('4','r','3','Reject')")
    run("INSERT INTO review_item VALUES('4','r','4A','Reject')")
    reject("UPDATE review_item SET decision='Accept'")
    clear="""UPDATE review_head SET status='Submitted',owner=NULL,lease=NULL,expires_utc=NULL,epoch=NULL
             WHERE run_id='4'"""
    reject("UPDATE review_head SET status='Submitted' WHERE run_id='4'")
    run(clear)
    reject_permit(8,4,1)
    reject(route(4,4,8))
    # A mistaken Accept summary must not hide an omitted mandatory finding or earlier Reject.
    run("SAVEPOINT incomplete_batch")
    run("UPDATE review_head SET version=2 WHERE run_id='4'")
    run("INSERT INTO review_event VALUES('bad','4',2,'bad','qa','Accept','partial','now',?)",(digest,))
    run("INSERT INTO review_item VALUES('4','bad','4A','Accept')")
    reject_permit(9,4,2)
    run("ROLLBACK TO incomplete_batch")
    run("RELEASE incomplete_batch")
    run("SAVEPOINT wrong_summary")
    run("UPDATE review_head SET version=2 WHERE run_id='4'")
    run("INSERT INTO review_event VALUES('r2','4',2,'c2','qa','Accept','invalid summary','now',?)",(digest,))
    run("INSERT INTO review_item VALUES('4','r2','4B','Accept')")
    reject_permit(10,4,2)
    run("ROLLBACK TO wrong_summary")
    run("RELEASE wrong_summary")
    run("UPDATE review_head SET status='Pending' WHERE run_id='4'")
    require(run(claim,('b','M',1)).rowcount==1,"next authorized subset")
    require(run(cas).rowcount==0,"old ticket cannot submit after handoff")
    run("UPDATE review_head SET version=2 WHERE run_id='4'")
    run("INSERT INTO review_event VALUES('r2','4',2,'c2','b','Reject','retains A','now',?)",(digest,))
    run("INSERT INTO review_item VALUES('4','r2','4B','Accept')")
    run(clear)
    reject_permit(10,4,2)
    # Changing only the rejected item under a new QA decision preserves B's previous Accept.
    run("UPDATE review_head SET status='Pending' WHERE run_id='4'")
    require(run(claim,('qa','Q',2)).rowcount==1,"new claim after release")
    require(run(cas).rowcount==0,"old lease after reassignment")
    run("UPDATE review_head SET version=3 WHERE run_id='4'")
    run("INSERT INTO review_event VALUES('r3','4',3,'c3','qa','Accept','correction','now',?)",(digest,))
    run("INSERT INTO review_item VALUES('4','r3','4A','Accept')")
    run(clear)
    reject_permit(16,4,2)
    permit(11,4,3)
    run(route(4,4,11))
    # Proven non-execution closes this action. The next one needs a fresh permit and physical proof.
    permit(12,5)
    run(route(5,5,12))
    db.commit()
    require(run("SELECT stage FROM route_action WHERE id='a12'").fetchone()==("Requested",),"pending recovery")
    reject("UPDATE route_action SET stage='Held',proof=? WHERE id='a12'",(obj(901),))
    run("UPDATE route_action SET stage='Unknown' WHERE id='a12'")
    retest="INSERT INTO run VALUES(?,?,?,'Live','Production','rev','rev',?,'now')"
    reject(retest,('5R','5','5',digest))
    reject("UPDATE route_action SET stage='Held' WHERE id='a12'")
    run("UPDATE route_action SET stage='Held',proof=? WHERE id='a12'",(obj(2),))
    reject("UPDATE route_action SET stage='Requested',proof=NULL WHERE id='a12'")
    reject("UPDATE pass_permit SET action_id='a13' WHERE action_id='a12'")
    reject(route(5,5,13))
    reject("INSERT INTO pass_permit SELECT 'a13',run_id,review_version,proof FROM pass_permit WHERE action_id='a12'")
    permit(13,5)
    reject(route(5,5,13).replace("'E',13","'E',12"))
    run(route(5,5,13))
    db.commit()
    require(run("SELECT id,stage FROM route_action WHERE passage_id='5' ORDER BY seq").fetchall()==[("a12","Held"),("a13","Requested")],"fresh request")
    reject("UPDATE route_action SET stage='Confirmed',proof=(SELECT proof FROM route_action WHERE id='a12') WHERE id='a13'")
    run("UPDATE route_action SET stage='Confirmed',proof=? WHERE id='a13'",(obj(3),))
    reject(retest,('5R','5','5',digest))
    # Same timestamp; a new production attempt invalidates old eligibility before its result arrives.
    run("SAVEPOINT abandoned_old_request")
    permit(14,6)
    reject(retest,('6other','6',None,digest))
    run(retest,('6R','6','6',digest))
    reject(route(6,6,14))
    reject(retest,('6R2','6','6R',digest))
    top("6R")
    run("INSERT INTO result VALUES('6R','Completed','NG',?,null,'now')",(digest,))
    reject(route(6,6,14))
    reject_permit(17,6,0)
    reject(retest,('6sibling','6','6',digest))
    reject(retest,('8wrong','8','6R',digest))
    run("ROLLBACK TO abandoned_old_request")
    run("RELEASE abandoned_old_request")
    # Dropping the queue head must not bypass a mandatory review on an otherwise OK run.
    run(finding,('7A','7','sample-check',digest,1))
    reject_permit(15,7,0)
    run("INSERT INTO inbox VALUES('s','c','h','r')")
    reject("INSERT INTO inbox VALUES('s','c','h','r')")
    db.commit()
    require(not run('PRAGMA foreign_key_check').fetchall(),"foreign key")
    require(run('PRAGMA integrity_check').fetchone()==('ok',),"integrity")
    db.close()
    print(f"SQLite {sqlite3.sqlite_version}: valid paths, CAS, integrity, {count} rejected writes")

def vectors():
    cases=json.loads((root/"design/cases.json").read_text(encoding="utf8"))
    require((cases["mode"],cases["purpose"])==("Simulation","Service"),"design vectors must stay simulated")
    for group,count in [("inspection",12),("review",6),("submission",4)]:
        require(len(cases[group])==len({r["id"] for r in cases[group]})==count,"vector coverage "+group)
    rank=["OK","Uncertain","NotObservable","NG"]
    for it in cases["inspection"]:
        failure=it.get("failure")
        state={"WorkerCrash":"Failed","MissingFrame":"Incomplete","EvidenceMissing":"Incomplete",None:"Completed"}[failure]
        v=None if failure else max(it["items"],key=rank.index,default="NotObservable")
        require([state,v,v=="OK" and not it.get("blocked")]==it["expected"],it["id"])
    priority=["Accept","Rework","Reject","Hold","Escalate"]
    for it in cases["review"]:
        items=it["groups"]+(["Hold"] if it.get("unresolved") else [])
        require(max(items,key=priority.index)==it["expected"],it["id"])
    version,accepted=4,{}
    for it in cases["submission"]:
        key=it["command"]
        identity=(it["groups"],it["lease"],it["expectedVersion"])
        if key in accepted:
            outcome="Duplicate" if identity==accepted[key] else "KeyConflict"
        elif it["expectedVersion"]!=version or it["lease"]!="v1":
            outcome="Conflict"
        else:
            accepted[key]=identity
            version+=1
            outcome="Committed"
        require([outcome,version,len(accepted)]==it["expected"],it["id"])
    heads=cases["topology"]
    require(len(heads)==16 and {x["id"] for x in heads}=={f"H{i:02}" for i in range(1,17)},"topology vectors")
    for h in heads:
        installed,enabled,required=(set(h[k])-{"-"} for k in ("installed","enabled","required"))
        count=0
        if installed not in ({"T"},{"T","B"}) or not enabled or not enabled<=installed:
            outcome="Invalid"
        elif not required or not required<=enabled:
            outcome="Reject"
        else:
            count=len(required)
            receipts={}
            for code in h["events"]:
                # X is a stale bottom callback, deliberately ignored.
                if code=="X":continue
                side="T" if code=="T" else "B"
                require(side in required and code in "TBNF","foreign event "+h["id"])
                receipts[side]={"N":"NG","F":"Failed"}.get(code,"OK")
            outcome=("Failed" if "Failed" in receipts.values() else
                     "Incomplete" if set(receipts)!=required else
                     "NG" if "NG" in receipts.values() else "OK")
        require([count,outcome]==h["expected"],"topology vector "+h["id"])
    print("Topology test vectors:",len(heads))
    print("Design test vectors:",sum(len(cases[x]) for x in ("inspection","review","submission")))

def intent_examples(routes):
    """Small synthetic counterexamples for signed intents. No product code is called."""
    def key(unit,pins):
        return ("test-revision","reflow",unit,"Top","U1",tuple(sorted(pins)),"bridge")
    def check(expected,bindings):
        # Each binding is a normalized physical intent, one final producer, evidence IDs.
        seen=set()
        for identity,producer,evidence in bindings:
            if identity in seen:
                return "duplicate"
            if producer!="D08" or routes[producer]["routeId"]!="BRIDGE-01":
                return "wrong-producer"
            if len(evidence)!=1 or evidence[0]!="Z07" or routes[evidence[0]]["routeId"]!="EXTRA3D-01":
                return "missing-or-repeated-evidence"
            seen.add(identity)
        return "covered" if seen==expected else "coverage-gap"
    # This particular exercise requires height evidence. It is not a global requirement.
    gaps=[key("A",(i,i+1)) for i in range(1,8)]
    example=[(k,"D08",("Z07",)) for k in gaps]
    other=key("B",(2,3))
    tests=[
        (set(gaps),example,"covered"),
        (set(gaps),example+[(key("A",(3,2)),"D08",("Z07",))],"duplicate"),
        (set(gaps),example[:-1],"coverage-gap"),
        (set(gaps),example[:-1]+[(gaps[-1],"Z07",())],"wrong-producer"),
        (set(gaps),example[:-1]+[(gaps[-1],"D08",())],"missing-or-repeated-evidence"),
        (set(gaps),example[:-1]+[(gaps[-1],"D08",("Z07","Z07"))],"missing-or-repeated-evidence"),
        (set(gaps)|{other},example+[(other,"D08",("Z07",))],"covered")]
    for i,(expected,bindings,outcome) in enumerate(tests,1):
        require(check(expected,bindings)==outcome,"bridge intent example "+str(i))
    print(f"{len(tests)} synthetic bridge intent examples (not product tests)")

def show_route(request,routes):
    matches=[k for k,r in routes.items() if request in (k,r["routeId"])]
    require(len(matches)==1,"unknown or ambiguous route "+request)
    key=matches[0]
    r=routes[key]
    print(f"\n{key}  {r['routeId']}  {r['scope']}")
    print("主链",r["canonicalPipeline"])
    print("输入",r["primaryInputs"]," | 前置",r["preconditions"])
    print("取证或引用",r["evidenceOwner"],r["outputEvidence"])
    print("规则归属",r["decisionOwner"]," | 失败出口",r["failureDisposition"])
    print("绑定约束",r["bindingRule"])
    print("候选集合（非调用顺序，未验证，- 表示无直接算子）",r["candidateHalconOperators"])
    print("验证",r["validation"])
    print("参数条目",r["parameterSchema"]," | 试验候选不可直接签发")
    for p in rows_of(r["parameterSchema"]):
        if p["algorithmId"]==key:
            print(" ·",p["parameterId"]," | "," / ".join(f"{k}={v}" for k,v in p.items() if k not in {"algorithmId","parameterId"}))
    print("联读 vision/decision.md、vision/"+("two-d.md" if key[0]=="D" else "three-d.md")+" 及关联证据卡")

def vision(operators):
    routes=table("vision/algorithm-authority.csv","algorithmId")
    expected={f"D{i:02}" for i in range(1,19)} | {f"Z{i:02}" for i in range(1,9)}
    require(set(routes)==expected, "algorithm coverage "+str(set(routes)^expected))
    require(len({r["routeId"] for r in routes.values()})==len(routes),"duplicate routeId")
    specialist="\n".join((root/"vision"/p).read_text(encoding="utf-8") for p in ("two-d.md","three-d.md"))
    decision=(root/"vision/decision.md").read_text(encoding="utf-8")
    bindings=re.findall(r"^\|([DZ]\d{2})\|([A-Z0-9]+-\d{2})\|",specialist,re.M)
    policies=re.findall(r"^\|([DZ]\d{2}) [^|\n]+\|\x60([A-Z0-9]+-\d{2})\x60",decision,re.M)
    registered=sorted((k,r["routeId"]) for k,r in routes.items())
    require(sorted(bindings)==registered,"2D/3D bindings disagree with route table")
    require(sorted(policies)==registered,"decision bindings disagree with route table")
    # Details shown to a developer must match the machine-readable route, not only its ID.
    for line in decision.splitlines():
        if not re.match(r"^\|[DZ]\d{2} [^|]+\|\x60[A-Z0-9]+-\d{2}\x60",line):
            continue
        cols=line.split("|")
        k=cols[1][:3]
        r=routes[k]
        require(len(cols)==7 and cols[2]=="`"+r["routeId"]+"` "+r["canonicalPipeline"]
                and cols[4]==r["failureDisposition"] and cols[5]==r["bindingRule"],"route instructions disagree "+k)
    schema="vision/parameter-schemas.csv"
    file(root/schema)
    keys=set()
    for p in rows_of(schema):
        key=p["algorithmId"],p["parameterId"].strip().casefold()
        require(key[0] in routes and key[1] and key not in keys,"invalid or duplicate parameter "+str(key))
        require(all(x.strip() for x in p.values()) and p["changePolicy"] in {"版本锁定","工程推导","离线试验","QA锁定"},"incomplete parameter "+str(key))
        keys.add(key)
    require({k for k,_ in keys}==expected and len(keys)>=101,"missing parameter rows")
    require({("Z07","parentintentref"),("D05","textevidenceref"),("D02","placementintent"),
             ("D08","allowednetpairs"),("D12","recognitionref")}<=keys,"missing required binding constraints")
    candidates=set()
    for k,r in routes.items():
        require(all(x.strip() for x in r.values()),"incomplete algorithm row "+k)
        require(any(l.startswith("|"+k+"|"+r["routeId"]+"|"+r["canonicalPipeline"]+"|") for l in specialist.splitlines()),"specialist pipeline drift "+k)
        owner="P05" if k in {"D05","Z04"} else ("V04" if k.startswith("D") else "V05")
        require(r["evidenceOwner"]==owner and r["decisionOwner"]=="P05","wrong algorithm responsibility "+k)
        require(r["parameterSchema"]==schema,"wrong schema "+k)
        ops=r["candidateHalconOperators"].split(";")
        if owner=="P05":
            require(ops==["-"],"unexpected direct operator "+k)
        else:
            require(len(set(ops))==len(ops) and set(ops)<=set(operators),"unregistered or duplicate operator "+k+" "+str(set(ops)-set(operators)))
            candidates.update(ops)
    print(f"{len(routes)} unique routes, {len(keys)} parameters, {len(candidates)} registered candidate operators")
    print(f"Native probes marked 未运行: {sum(r['nativeProbe']=='未运行' for r in operators.values())}/{len(operators)}. Design checks never certify runtime availability.")

    intent_examples(routes)
    return routes

def task_digest(row):
    keys="id functionId task after deliverable acceptance owner writeRoot guide blocker".split()
    data=json.dumps([row[k] for k in keys],ensure_ascii=False,separators=(",",":"))
    return hashlib.sha256(data.encode("utf8")).hexdigest()

def product_evidence(repo,tasks,needs,done):
    """Read submitted evidence without changing the product or the guide."""
    repo=Path(repo).resolve(strict=True)
    require(repo.is_dir() and repo!=root,"expected a separate product root")
    checked=0
    verified={k:r for k,r in tasks.items() if r["status"]==done}
    if verified:
        top=subprocess.check_output(["git","-C",str(repo),"rev-parse","--show-toplevel"],encoding="utf8").strip()
        require(Path(top).resolve()==repo,"expected the exact product repository root")
    def safe_file(folder,rel):
        require(isinstance(rel,str) and all(p not in {"",".",".."} for p in rel.split("/"))
                and not any(x in rel for x in ("\\",":")),"invalid evidence file "+str(rel))
        path=(folder/rel).resolve()
        require(path.is_relative_to(folder) and path.is_file() and path.stat().st_size>0,
                "missing or external evidence "+str(path))
        return path
    def digest(path):
        h=hashlib.sha256()
        with path.open("rb") as f:
            for data in iter(lambda:f.read(1048576),b""):
                h.update(data)
        return h.hexdigest()
    commits,manifests={},{}
    for key in graphlib.TopologicalSorter(needs).static_order():
        if key not in verified:
            continue
        row=verified[key]
        link=row["evidence"]
        require(re.fullmatch("evidence/"+key+r"/[a-zA-Z0-9_-]+/manifest\.json",link),"manifest path "+key)
        path=safe_file(repo,link)
        require(path==repo/link,"do not redirect evidence "+key)
        m=json.loads(path.read_text(encoding="utf-8-sig"))
        require(isinstance(m,dict) and m.get("taskId")==key and m.get("taskDigest")==task_digest(row),"stale task "+key)
        require(m.get("assignee")==row["assignee"] and m.get("reviewer")==row["review"]
                and m.get("conclusion")=="通过","independent review "+key)
        commit=m.get("verifiedCommit")
        require(isinstance(commit,str) and re.fullmatch("[0-9a-f]{40}(?:[0-9a-f]{24})?",commit),"commit ID "+key)
        cmd=["git","-C",str(repo),"merge-base","--is-ancestor",commit,"HEAD"]
        require(subprocess.run(cmd,stdout=subprocess.DEVNULL).returncode==0,"commit missing or not integrated "+key)
        commits[key]=commit
        manifests[key]=dict(path=link,sha256=digest(path))
        require(m.get("prerequisites")=={p:manifests[p] for p in needs[key]},"stale prerequisites "+key)
        for p in needs[key]:
            if commits[p]!=commit:
                ordered=subprocess.run(cmd[:-2]+[commits[p],commit],stdout=subprocess.DEVNULL)
                require(ordered.returncode==0,"prerequisite commit is not an ancestor of dependent "+p+" "+key)
        artifacts=m.get("files")
        require(isinstance(artifacts,dict) and artifacts and "manifest.json" not in artifacts,"no artifacts "+key)
        fields=["resultFile","reviewFile"]+(["clearanceFile"] if row["blocker"].strip() else [])
        for field in fields:
            require(m.get(field) in artifacts,"missing "+field+" "+key)
        require(len({m[f] for f in fields})==len(fields),"separate result, review and clearance evidence "+key)
        seen=set()
        for name,expected in artifacts.items():
            target=safe_file(path.parent,name)
            require(target not in seen and target!=path and digest(target)==expected,"artifact mismatch "+str(target))
            seen.add(target)
            checked+=1
    print(f"Product evidence: {len(verified)} verified tasks, {checked} files. Review content and signatures independently.")

def show_task(key, tasks, needs, authority, mods, refs, cases, done):
    require(key in tasks,"unknown task "+key)
    t=tasks[key]
    reg=authority[t["functionId"]]
    print(f"\n{key}  {t['task']}  [{t['status']}]")
    print("职责",t["functionId"],reg["canonicalOwner"]," | 执行责任",t["owner"]," | 已分派",t["assignee"] or "否")
    print("任务定义摘要 taskDigest",task_digest(t))
    print("入口",reg["canonicalEntry"])
    print("禁止",reg["forbiddenAlternatives"])
    print("任务指引",t["guide"])
    if t["owner"] in {"V09","U01"} or key=="KU":
        print("交互门禁 ui/01 至 10 各篇及 pages.csv、surfaces.csv、layouts.csv、commands.csv、inspection-fields.csv。核对本地手势、只读查询、业务命令及异常恢复。")
    if t["owner"] in {"P02","P03","P04","P05","V03","V04","V05","V07"}:
        print("检测门禁 vision/decision.md。按 --route <algorithmId> 核路线、参数和证据角色。")
    if key in {"BASE","FREEZE"}:
        print("共享文件例外见 delivery/plan.md 第 3 节。逐项登记独占授权，不得将资料目录建成产品仓。")
    for p in sorted(needs[key]):
        print("前置",p,tasks[p]["status"],tasks[p]["evidence"] or "无证据")
    print("未通过前置",*(sorted(p for p in needs[key] if tasks[p]["status"]!=done) or ["无"]))
    print("登记的外部条件",t["blocker"] or "无")
    print("写根",t["writeRoot"]," | 证据",f"evidence/{key}/<attempt>/")
    if t["owner"] in mods:
        owner=t["owner"]
        m=mods[owner]
        print("模块卡", "design/"+m["guide"]," | 专篇",(root/"design"/m["detail"]).resolve().relative_to(root).as_posix())
        print("直接依赖",m["deps"] or "无"," | 直接消费者",*(sorted(k for k in mods if owner in refs[k]) or ["无登记的模块消费者，另查组合根"]))
        print("测试范围",t["writeRoot"].replace("src/","tests/",1))
    print("关联场景（只列贡献关系。按工单阶段验对应切片，完整场景在集成时复验）",*([k for k,r in cases.items() if key in r["tasks"].split()] or ["无直接关联"]))
    print("交付",t["deliverable"])
    print("验收",t["acceptance"])
    print("只读报告。核对证据、分派、阻塞、现场许可和写根锁后才能实施。")

def desktop(mods,routes,args):
    ui=root/"ui"
    pages=table("ui/pages.csv","pageId")
    commands=table("ui/commands.csv","commandKey")
    navigation=(ui/"08-navigation.md").read_text(encoding="utf8")
    menus=(ui/"07-context-menus.md").read_text(encoding="utf8")
    editor=(ui/"05-inspection-editor.md").read_text(encoding="utf8")
    names=set(re.findall(r"\b[A-Za-z]+ViewModel\b",(ui/"02-workspaces.md").read_text(encoding="utf8")))
    names.add("ShellViewModel")
    require({v["viewModel"] for v in pages.values()}==names,"view model coverage")
    require(sorted(re.findall(r"^\|([DZ]\d{2}) \x60([A-Z0-9]+-\d{2})\x60",editor,re.M))==
            sorted((k,r["routeId"]) for k,r in routes.items()),"UI check routes disagree")
    roles=set("Operator Programmer Reviewer QA Maintenance Admin Guest".split())
    parent_seen=set()
    edges=[]
    allowed={}
    for k,r in pages.items():
        require(all(x.strip() for x in r.values()) and re.fullmatch(r"UI\d{3,}",k),"invalid page "+k)
        par=r["parentId"]
        require((k=="UI001" and par=="ROOT" and r["kind"]=="Root") or
                (k!="UI001" and par in parent_seen and r["kind"] in "Page Tab Step Drawer Dialog Overlay Menu".split()),"page parent/kind "+k)
        require(set(r["owner"].split("|"))<=set(mods),"page owner "+k)
        allowed[k]=set(r["roles"].split("|"))
        require(allowed[k]<=roles,"unknown page role "+k)
        require(re.fullmatch(r"views/[a-z0-9-]+\.png|0[1-9]-[a-z0-9-]+\.md",r["reference"]),"page reference "+k)
        file(ui/r["reference"])
        parent_seen.add(k)
        edges.extend((par,k,role) for role in allowed[k])
    require(allowed["UI001"]==roles and len(pages)>=182,"page baseline lost")
    require({k for k,r in allowed.items() if "Guest" in r}==set("UI001 UI002 UI007 UI020 UI171".split()),"unexpected unauthenticated navigation")
    cross=re.findall(r"^\|(UI\d+)\|(UI\d+)\|([A-Za-z]+)\|",navigation,re.M)
    require(cross and len(set(cross))==len(cross),"cross links")
    for a,b,role in cross:
        require(role in allowed.get(a,set()) & allowed.get(b,set()),"cross-page authority "+a+" "+b)
    for role in roles:
        reachable={"ROOT"}
        for _ in range(len(pages)):
            add={b for a,b,r in edges+cross if r==role and a in reachable}-reachable
            if not add:break
            reachable.update(add)
        missing={k for k,v in allowed.items() if role in v}-reachable
        require(not missing,role+" unreachable "+str(missing))
    views={"views/"+f.name for f in (ui/"views").glob("*.png")}
    require(len(views)>=19 and views=={r["reference"] for r in pages.values() if r["reference"].endswith(".png")},"UI picture coverage")
    for name in views:
        with (ui/name).open("rb") as f: head=f.read(24)
        require(head[:8]==b"\x89PNG\r\n\x1a\n" and head[16:24]==(1920).to_bytes(4,"big")+(1080).to_bytes(4,"big"),"design view size "+name)
    by_context={}
    writes={"Program.Replay.Local":("P04","ProgramRoi ProgramPart ProgramMany ParameterRow ProgramTree CheckRow CheckMany"),
            "Review.Queue.Claim":("V08","QueueRow"),"Alarm.Acknowledge":("P06","AlarmRow"),
            **{"Program.Draft."+a:("P03","DraftChanges") for a in ("Save","Undo","Redo")}}
    require({k for k,r in commands.items() if r["kind"]=="Write"}==set(writes),"menu write operations changed")
    for k,r in commands.items():
        require(all(x.strip() for x in r.values()) and re.fullmatch(r"[A-Za-z][A-Za-z0-9]*(\.[A-Za-z][A-Za-z0-9]*)+",k),"command fields "+k)
        require(r["owner"] in mods and r["kind"] in {"Read","Write","Local"},"command owner or kind "+k)
        if k in writes:
            own,contexts=writes[k]
            require(r["owner"]==own and set(r["contexts"].split())==set(contexts.split()),"unsafe write context "+k)
        for c in r["contexts"].split():
            require(re.search(r"(?<![a-zA-Z])"+re.escape(c)+r"(?![a-zA-Z])",menus),"undocumented menu context "+c)
            group=by_context.setdefault(c,[])
            for old in group:
                require(old["label"]!=r["label"] and (r["shortcut"]=="-" or r["shortcut"].casefold()!=old["shortcut"].casefold()),"menu collision "+c+" "+k)
            group.append(r)
    view=runpy.run_path(str(root/"delivery/refresh-ui.py"))
    catalog=view["source"](root)
    require({"UI060","UI059","UI161","UI163","UI162"}<=set(pages),"missing inspection editing page")
    require({"UI060","UI062"}<={a for a,b,role in cross if b=="UI069" and role=="Programmer"}
            and ("UI097","UI056","Programmer") in cross,"missing evidence link")
    require(set(catalog["names"])==set(routes),"missing route titles")
    require([(v["origin"],v["dest"],v["role"]) for v in catalog["cross"]]==cross,"missing cross links in catalog")
    layouts=table("ui/layouts.csv","pageId")
    require(set(layouts)=={k for k,r in pages.items() if r["kind"]=="Page"} and len(layouts)>=41,"missing main page layout")
    required_fields="context left center right footer focus compact".split()
    for k,l in layouts.items():
        require(all(l.get(f,"").strip() for f in required_fields),"empty layout field "+k)
    print(f"{len(layouts)} main page layouts including focus and compact mode")
    walks=table("ui/walkthroughs.csv","walkId")
    require(set(walks)=={f"W{i:02}" for i in range(1,29)} and {v["role"] for v in walks.values()}==roles-{"Guest"},"walk coverage")
    for key,w in walks.items():
        steps=w["pages"].split()
        require(all(v.strip() for v in w.values()) and len(steps)==len(set(steps)) and 3<=len(steps)<=10,"walk steps "+key)
        require(all(w["role"] in allowed.get(k,set()) for k in steps),"invalid walk role or page "+key)
    if args.walk:
        require(args.walk in walks,"unknown walk "+args.walk)
        w=walks[args.walk]
        print(args.walk,w["title"],w["role"],w["focus"])
        for n,k in enumerate(w["pages"].split(),1):
            p=pages[k]
            print(n,k,p["title"]," | ",p["primary"]," | ",p["guard"]," | ",p["back"])
        print("故障",w["fault"]," | 预期",w["expected"]," | 留证",w["evidence"])
    print(f"{len(walks)} operator walkthroughs, {sum(len(w['pages'].split()) for w in walks.values())} role-checked steps")
    menu_refs=catalog["menus"]
    require(sorted(m["key"] for m in menu_refs)==sorted(by_context),"menu host coverage")
    for m in menu_refs:
        require(m["ids"] and all(k in pages for k in m["ids"]),"menu host "+m["key"])
    hosts={k:{m["key"] for m in menu_refs if k in m["ids"]} for k in pages}
    for ctx, ids, cmd, kind, owner in [
            ("ModeChooser","UI001","Session.Mode.Select","Local","U01"),
            ("MarkGroup","UI180","Program.Mark.TryFind.Local","Read","P04"),
            ("DebugSource","UI056 UI060 UI179","Program.Equipment.OpenDebugDrawer","Local","U01"),
            ("Timeline","UI027 UI173","View.InspectionTimeline.ToggleAnimation","Local","U01")]:
        require({k for k in hosts if ctx in hosts[k]}==set(ids.split()) and
                [(r["commandKey"],r["kind"],r["owner"],r["contexts"]) for r in by_context.get(ctx,())]==[(cmd,kind,owner,ctx)],
                "workspace action scope "+ctx)
    require(hosts["UI124"]=={"Browse","HeightImage","SectionPlot","LinkPane"},"lighting comparison mixed with replay")
    require(hosts["UI030"]=={"ProductionImage"} and hosts["UI029"]=={"ProductionImage"},"production image commands")
    for k in ("UI075","UI078","UI081","UI083","UI097","UI124","UI029","UI030","UI076"):
        require(all(c["kind"]!="Write" for name in hosts[k] for c in by_context[name]),"write in protected context "+k)
    for page,scope in {"UI080":"Reviewer","UI085":"Reviewer","UI088":"QA","UI112":"Maintenance Operator",
                       "UI122":"Maintenance","UI154":"Maintenance","UI155":"Admin"}.items():
        require(allowed[page]==set(scope.split()),"role scope changed "+page)
    require({"P06","V02"}==set(pages["UI137"]["owner"].split("|")) and
            all(pages[k]["owner"]=="P06" for k in ("UI004","UI025","UI034","UI121","UI122","UI123","UI132")),"station entry authority")
    require(len(commands)>=90 and len(by_context)>=37,"missing command coverage")
    for group in ("ProgramPart","ProgramTree"):
        require({"Program.Select.RefDes","Program.Select.PartNumber","Program.Part.Library"}<=
                {r["commandKey"] for r in by_context[group] if r["kind"] in {"Local","Read"}},"missing selection or library lookup "+group)
    require([r["label"] for r in by_context["ProgramRoi"]]==
            "聚焦所选 适应窗口 显示原图 切换叠加 编辑几何… 复制到同型对象… 查看参数来源 局部试跑 查看影响范围".split(),"ROI menu diverges from design")
    print(f"{len(pages)} UI positions, {len(cross)} navigation links, {len(roles)} role scopes, {len(views)} design images, {len(commands)} commands in {len(by_context)} contexts")
    if args.page:
        require(args.page in pages,"unknown page "+args.page)
        r=pages[args.page]
        trail=[]
        k=args.page
        while k!="ROOT":
            trail.append(k+" "+pages[k]["title"])
            k=pages[k]["parentId"]
        print("导航归属（按实际岗位授权）"," > ".join(reversed(trail)))
        for f in ("roles","kind","viewModel","entry","guard","primary","result","failure","back","owner","test","reference"):
            print(f,r[f])
        print("下一级",*[k+" "+row["title"] for k,row in pages.items() if row["parentId"]==args.page])
        if args.page in layouts:
            for f in required_fields:
                print(f,layouts[args.page][f])
        print("关联菜单",*sorted(hosts[args.page]))
        print("岗位走查",*(wid for wid,w in walks.items() if args.page in w["pages"].split()))
        print("跨区关联",*[f"{a} → {b} ({role})" for a,b,role in cross if args.page in (a,b)])
    if args.menu:
        require(args.menu in by_context,"unknown menu context "+args.menu)
        print("菜单",args.menu,"。依次应用角色、对象和状态守卫。")
        print("示例宿主",*[k+" "+pages[k]["title"] for k in pages if args.menu in hosts[k]])
        for r in by_context[args.menu]:
            print(r["group"],r["label"],r["shortcut"],r["commandKey"],r["kind"],r["owner"])
            print(" ",r["action"]," | 可用",r["preconditions"]," | 失效",r["invalidatedBy"])
            print("  等价入口",r["equivalent"]," | 拒绝",r["onReject"]," | 约束",r["risk"])

def traceability(tasks,anc,args):
    from xml.etree import ElementTree as ET
    work=table("product/requirements.csv")
    pages=table("ui/pages.csv","pageId")
    require({f"R{i:02}" for i in range(1,49)}<=work.keys(),"requirement coverage")
    for key,row in work.items():
        require(all(v.strip() for v in row.values()) and set(row["tasks"].split())<=tasks.keys()
                and set(row["pages"].split())<=pages.keys(),"bad requirement "+key)
        file(root/row["guide"])
    require({"UI172","UI175","UI027","UI173","UI024"}<=set(work["R04"]["pages"].split())
            and {"SQL","P06-A","P06-B"}<=set(work["R04"]["tasks"].split()),"topology mapping")
    require(not anc["G1"] & {"KH","K3","KM","KX","BACK3"} and not anc["SIM3"] & {"KH","K3","KX"}
            and "SIM3" in anc["V05-A"] and not anc["G2"] & {"K3","KX"},"offline/2D dependency leak")
    require({"UI059","UI060","UI161","UI162","UI163"}<=set(work["R39"]["pages"].split()) and
            {"P03-A","P03-B","U01-A","U01-B"}<=set(work["R39"]["tasks"].split()),"edit traceability")
    require(set().union(*(set(row["tasks"].split()) for row in work.values()))==tasks.keys(),"unmapped task in requirements")
    require({"KS","KH","LIVE2","G2","G3","G4"}<=set(work["R43"]["tasks"].split()) and
            "UI150" in work["R43"]["pages"].split() and work["R43"]["guide"]=="performance/README.md","performance traceability")
    require({"P05-2D","V04-B"}<=set(work["R14"]["tasks"].split()) and
            {"P03-NOCAD","U01-2D"}<=set(work["R25"]["tasks"].split()) and
            "P08-SPC" in work["R34"]["tasks"].split(),"offline extension traceability")
    sources=table("00-Requirements/sources.csv","sourceId")
    require(sources.keys()=={f"S{i:03}" for i in range(1,69)} and
            set().union(*(set(s["requirementIds"].split()) for s in sources.values()))==work.keys() and
            all(all(v.strip() for v in s.values()) for s in sources.values()) and
            set(sources["S065"]["requirementIds"].split())=={"R36","R43"} and
            set(sources["S068"]["requirementIds"].split())=={"R04","R11","R19","R21","R23","R26","R36","R43"} and
            "R44" in sources["S066"]["requirementIds"].split(),"source traceability")
    print(f"{len(work)} requirements, single/dual head bindings and offline prerequisites checked")
    if args.requirement:require(args.requirement in work,"unknown requirement "+args.requirement)
    for k,t in work.items():
        if args.requirement==k or (args.task and args.task in t["tasks"].split()):
            print(k,t["requirement"],t["guide"]," | ",t["pages"]," | ",t["tasks"]," | ",t["acceptance"])
    params=rows_of("vision/profile-parameters.csv")
    keys={(x["profileId"],x["parameterId"].casefold()) for x in params}
    require(len(keys)==len(params)>=31 and all(all(v.strip() for v in x.values()) for x in params),"profile params")
    for group,names in {"Capture":"Exposure LightVector BindingRef PathMode MotionMode ManualWaypoints PathPlannerRevision PathCostSummary","Mark":"PairRef BackupPairRef ScaleDivisor RefineOriginal",
                        "Preprocess":"StepList DivisorFloor","Projection":"Directions CameraSetupRef AgreementGate"}.items():
        require(all((group,n.casefold()) in keys for n in names.split()),"profile missing "+group)
    codes={(x["algorithmId"],x["parameterId"]) for x in rows_of("vision/parameter-schemas.csv")}
    require({("D02","PresenceMethod"),("D14","JudgeQuality"),("D15","SkipWhen")}<=codes,"method or option missing")
    forms=table("ui/surfaces.csv","pageId")
    require(forms.keys()==pages.keys() and all(all(s.strip() for s in x.values()) for x in forms.values()),"form coverage")
    recipes=table("ui/inspection-recipes.csv","algorithmId")
    routes=table("vision/algorithm-authority.csv","algorithmId")
    require(recipes.keys()==routes.keys(),"inspection recipe coverage")
    for key,row in recipes.items():
        require(row["routeId"]==routes[key]["routeId"] and all(v.strip() for v in row.values()),"inspection recipe "+key)
    fields=rows_of("ui/inspection-fields.csv")
    index={(x["ownerId"],x["parameterId"]):x for x in fields}
    schemas={(x.get("algorithmId") or x.get("profileId"),x["parameterId"]):x
             for x in params+rows_of("vision/parameter-schemas.csv")}
    require(len(index)==len(fields) and index.keys()==schemas.keys(),"field coverage")
    for k,row in index.items():
        require(all(s.strip() for s in row.values()) and all(row[n]==schemas[k][n] for n in
                ("unit","valueType","legalDomain","initialCandidate","recommendedRangeOrDerivation","changePolicy")),"field drift "+str(k))
    print(len(forms),"forms,",len(recipes),"operation sheets,",len(index),"field specifications")
    if args.page:
        print("窗体",*list(forms[args.page].values())[1:],sep=" | ")
    if args.route:
        key=next((k for k,x in recipes.items() if args.route in (k,x["routeId"])),None)
        require(key,"unknown inspection route")
        for f,v in recipes[key].items():print(f,v)
        for (o,k),row in index.items():
            if o==key: print(k,row["label"],row["group"],row["control"],row["visibility"],row["step"],row["feedback"])
    if args.profile:
        require(args.profile in {p["profileId"] for p in params},"unknown shared profile")
        for (o,k),row in index.items():
            if o==args.profile:print(k,row["label"],row["group"],row["control"],row["visibility"],row["legalDomain"],row["step"],row["feedback"])
    menu=table("ui/commands.csv","commandKey")
    icons=table("ui/icons/manifest.csv","commandKey")
    for scope,required in {"CheckRow":"Add Edit Copy Rebind Disable Enable Remove Limits","CheckMany":"Batch Disable Enable Remove"}.items():
        require(all(scope in menu["Program.Inspection."+k]["contexts"].split() for k in required.split()),"inspection menu "+scope)
    require(index["D14","JudgeQuality"]["changePolicy"]=="版本锁定" and
            "客户锁定时只读" in index["D14","JudgeQuality"]["visibility"] and
            "客户锁定" in schemas["D14","JudgeQuality"]["engineerConfirmation"],"quality switch authority")
    require({k for k,c in menu.items() if c["shortcut"]=="Delete"}==
            {"Program.Inspection.Remove","Program.Roi.Remove"},"unsafe Delete bindings")
    for k,c in menu.items():
        if c["shortcut"]=="Delete":
            require(c["kind"]=="Read" and k in {"Program.Inspection.Remove","Program.Roi.Remove"} and
                    set(c["contexts"].split())==({"WindowRow"} if k=="Program.Roi.Remove" else {"CheckRow","CheckMany"}),"unsafe Delete")
    require(menu.keys()<=icons.keys(),"missing menu icon")
    require({i["asset"] for i in icons.values()}=={x.name for x in (root/"ui/icons").glob("*.svg")},"icon assets")
    for key,i in icons.items():
        path=root/"ui/icons"/i["asset"]
        file(path)
        svg=ET.parse(path).getroot()
        require(i["asset"]==i["iconKey"]+".svg" and svg.get("viewBox")=="0 0 24 24" and
                svg.get("stroke")=="currentColor" and len(svg)>0,"bad svg "+key)
        if key in menu:
            require(i["label"]==menu[key]["label"],"wrong label "+key)
            require(set(i["contexts"].split("|"))==set(menu[key]["contexts"].split()),"icon command context "+key)
    def unique(pairs):
        require(len(pairs)==len(dict(pairs)),"duplicate language key")
        return dict(pairs)
    langs={}
    for path in sorted((root/"Languages").glob("*.json")):
        obj=json.loads(path.read_text(encoding="utf-8-sig"),object_pairs_hook=unique)
        require(path.stem==obj["locale"],"language id "+path.stem)
        langs[path.stem]=obj["strings"]
    require({"zh-CN","zh-TW","en-US"}<=langs.keys(),"language coverage")
    base=langs["zh-CN"]
    require(all(base.get("cmd."+k)==i["label"] for k,i in icons.items()),"untranslated command")
    for prefix,expected in {
        "page.":{k:x["title"] for k,x in pages.items()},
        "field.":{owner+"."+key:x["label"] for (owner,key),x in index.items()},
        "route.":{k:x["label"] for k,x in recipes.items()}}.items():
        require({k[len(prefix):]:v for k,v in base.items() if k.startswith(prefix)}==expected,
                "resource label drift "+prefix)
    for name,loc in langs.items():
        require(base.keys()==loc.keys(),"language mismatch "+name)
        for k,v in loc.items():
            tokens=lambda a:sorted(re.findall(r"\{[a-zA-Z][\w]*\}",a))
            require(isinstance(v,str) and v.strip() and tokens(v)==tokens(base[k]),"invalid translation "+name+" "+k)
            if name=="en-US":require(not re.search(r"[\u3400-\u9fff]",v),"Chinese in English resource "+k)
    view=runpy.run_path(str(root/"delivery/refresh-ui.py"))
    require(view["render"](root)==(root/"ui/browse.html").read_text(encoding="utf-8-sig"),"outdated catalog, run delivery/refresh-ui.py")
    print(f"{len(params)} profile parameters, {len(icons)} icon bindings, {len(langs)} languages x {len(base)} resource keys")

def main():
    parser=argparse.ArgumentParser(description="Validate the guide without writing to disk.")
    parser.add_argument("--repo",help="verify completed work against manifests in the product Git repository")
    parser.add_argument("--waves",action="store_true",help="print theoretical DAG layers")
    parser.add_argument("--task",help="show one task card with dependencies and evidence")
    parser.add_argument("--route",help="look up an algorithm or route and its parameter rows")
    parser.add_argument("--walk",help="operator walkthrough, e.g. W03")
    parser.add_argument("--page",help="UI position, e.g. UI122")
    parser.add_argument("--menu",help="menu context, e.g. ProgramRoi")
    parser.add_argument("--requirement",help="show requirement with tasks and pages, e.g. R04")
    parser.add_argument("--profile",help="Capture, Mark, Preprocess or Projection")
    args=parser.parse_args()
    mods=table("design/modules.csv")
    tasks=table("delivery/tasks.csv")
    features=table("product/features.csv","requirement")
    operators=table("vision/operators.csv","operator")
    authority=table("delivery/authority-registry.csv","functionId")
    refs,imports=dag(mods,"deps")
    needs,anc=dag(tasks,"after")
    function_ids={"F-"+k for k in mods}
    require(set(features)==function_ids and set(authority)==function_ids|{"CROSS-GATE"},"function coverage")
    gate=authority["CROSS-GATE"]
    require(gate["canonicalOwner"]=="Lead" and gate["canonicalEntry"]=="delivery/tasks.csv#id","gate authority")
    require(all(all(x.strip() for x in row.values()) for row in authority.values()),"incomplete authority row")
    file(root/"delivery"/gate["algorithmGuide"])
    for tid,row in tasks.items():
        require(row["functionId"]==("F-"+row["owner"] if row["owner"] in mods else "CROSS-GATE"),"task owner conflict "+tid)
    ports={}
    groups={"I":"I","V":"IV","H":"IV","P":"IVP","U":"IVPU"}
    for key,row in mods.items():
        for path in ["guide","detail"]:
            file(root/"design"/row[path])
        require(all(p[0] in groups[key[0]] for p in imports[key]),"wrong layer "+key)
        require(key+"-A" in anc[key+"-B"] and "FREEZE" in anc[key+"-A"],"unfrozen "+key)
        require(all(p+"-A" in anc[key+"-B"] for p in refs[key]),"missing producer "+key)
        require(key+"-B" in anc["G4"],"unverified "+key)
        card=(root/"design"/row["guide"]).read_text(encoding="utf8")
        require(row["api"] in card and all(tasks[key+s]["after"] in card for s in ("-A","-B")), "stale card "+key)
        fid="F-"+key
        f=features[fid]
        pair=[tid for tid,t in tasks.items() if t["owner"]==key and t["functionId"]==fid]
        require(row["functionId"]==fid and f["module"]==key and f["functionId"]==fid,"feature link "+key)
        require(len(f["tasks"].split())==len(pair) and set(f["tasks"].split())==set(pair) and {key+"-A",key+"-B"}<=set(pair),"task binding "+key)
        require((root/f["guide"]).resolve()==(root/"design"/row["guide"]).resolve(),"feature guide "+key)
        reg=authority[fid]
        require(reg["canonicalOwner"]==key and reg["canonicalEntry"]==row["api"] and fid in card,"authority mismatch "+key)
        contract={"H01":"V01","H02":"V10"}.get(key,key)
        require(reg["contractOwner"]==contract and row["api"]==mods[contract]["api"],"contract owner "+key)
        require(ports.setdefault(row["api"],contract)==contract,"duplicate contract "+key)
        require((root/"delivery"/reg["algorithmGuide"]).resolve()==(root/"design"/row["detail"]).resolve(),"authority guide "+key)
        require(reg["testPackage"]=="tests/"+row["project"],"test package "+key)
        file(root/f["guide"])
    for op,row in operators.items():
        require("Cv2." in row["managedSignature"] and row["reference2411"].endswith("/"+op+".html"),"operator "+op)
        for path in row["useIn"].split():
            file(root/"vision"/path)
    routes=vision(operators)
    desktop(mods,routes,args)
    cases=table("delivery/operator-cases.csv")
    require(set(cases)=={f'B{i:02}' for i in range(1,22)}, "operator case coverage")
    source=(root/"product/benchmark.md").read_text(encoding="utf8")
    scope={p['pageId']:set(p['roles'].split('|')) for p in rows_of('ui/pages.csv')}
    for key,r in cases.items():
        require(all(r["role"] in scope.get(p,set()) for p in r["pages"].split()) and r["pages"].strip() and
                re.search(r"[中智伍统修算]\d",r["manual"]), "operator page or source "+key)
        require('|'+key+'|' in source and all(r.values()) and all(t in tasks for t in r['tasks'].split()),"case "+key)
    require(set(tasks)==anc["SAT"]|{"SAT"}, "unconnected work")
    require(not {"K3","KM","KX"} & anc["G2"], "2D qualification blocked by unrelated input")
    print(f"{len(cases)} source-linked operation cases")
    done="已完成并验证"
    states={done,"已完成但未验证","部分实现","接口已定义","等待硬件或外部条件","尚未开发"}
    ready=[]
    locks={}
    for key,r in tasks.items():
        file(root/r["guide"])
        require(r["status"] in states,"status "+key)
        require(re.fullmatch(r"[A-Z][A-Z0-9-]*",key),"task ID "+key)
        require(all(r[x].strip() for x in ("owner","task","deliverable","acceptance")),"incomplete task "+key)
        require(re.fullmatch(r"(?:[A-Za-z0-9_-][A-Za-z0-9_.-]*/)+",r["writeRoot"]) and ".." not in r["writeRoot"],"write root "+key)
        if r["owner"] in mods:
            project=mods[r["owner"]]["project"]
            sub={"BACK3":"Backends/Surface/","BACKML":"Backends/Learning/"}.get(key,"")
            require(r["writeRoot"]=="src/"+project+"/"+sub,"module write root "+key)
        if r["status"]=="等待硬件或外部条件":
            require(r["blocker"].strip() and r["evidence"].strip(),"missing blocker evidence "+key)
        if r["status"]==done:
            require(all(r[x].strip() for x in ("assignee","review","evidence")) and r["assignee"].strip().casefold()!=r["review"].strip().casefold(),"evidence/reviewer "+key)
            require(all(tasks[p]["status"]==done for p in needs[key]),"not verified "+key)
        elif all(tasks[p]["status"]==done for p in needs[key]):
            ready.append(key)
        path=r["writeRoot"].casefold()
        locks[key]={path,"evidence/"+key.casefold()+"/"}
        if r["owner"] in mods:
            locks[key].add(path.replace("src/","tests/",1))
        for other,paths in locks.items():
            if key!=other and other not in anc[key] and key not in anc[other]:
                for a in locks[key]:
                    for b in paths:
                        require(not a.startswith(b) and not b.startswith(a),"write overlap "+key+" "+other+" "+a+" "+b)
    if args.repo:
        product_evidence(args.repo,tasks,needs,done)
    elif any(r["status"]==done for r in tasks.values()):
        print("Product evidence not read. Supply --repo before relying on verified entries.")
    links=0
    docs=list(root.rglob("*.md"))
    for p in docs:
        content=p.read_text(encoding="utf8")
        require(content.count("```")%2==0,"fence "+str(p))
        for target in re.findall(r'\]\(([^)\n]+)\)',content):
            if target.startswith(('http:','https:','#','mailto:')):
                continue
            file(p.parent/unquote(target.split('#')[0]));links+=1
    index=(root/"CONTENTS.md").read_text(encoding="utf8")
    indexed=re.findall(r"^\|\d+\|\[.*?\]\((.*?)\)\|",index,re.M)
    require(len(indexed)==len(set(indexed)),"duplicate index entry")
    for p in root.rglob("*"):
        if p.is_file() and p.suffix in {".md",".json",".csv",".sql",".py",".png",".html",".svg",".cs",".csproj",".txt"}:
            require("]("+p.relative_to(root).as_posix()+")" in index,"file absent from index "+str(p))
    require("V03-B" in anc["V04-B"],"V04-B missing complete backend")
    require({"G1","P04-B","P05-B","V05-B","K3","KS"}<=anc["G3"],"missing 3D qualification dependencies")
    require("P06-B" in anc["G3"] and not {"U01-B","KX"} & anc["G3"],"3D station prerequisites")
    print(f"{len(mods)} modules, {len(tasks)} tasks, {len(features)} feature groups, {len(operators)} operators")
    print(f"{len(docs)} Markdown files, {links} local links. DAG and declared write roots OK")
    traceability(tasks,anc,args)
    database()
    vectors()
    print("Dependencies clear (check blockers, assignment and evidence separately):",*ready)
    if args.task:
        show_task(args.task,tasks,needs,authority,mods,refs,cases,done)
    if args.route:
        show_route(args.route,routes)
    if args.waves:
        pending=set(tasks)
        while pending:
            wave=sorted(k for k in pending if not needs[k]&pending)
            print(" ".join(wave));pending.difference_update(wave)

if __name__=="__main__":
    main()
