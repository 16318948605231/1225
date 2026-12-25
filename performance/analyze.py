"""Offline engineering diagnostic, one row per planned FOV. No production side effects."""
import argparse,csv,math,collections,json
from pathlib import Path
HERE=Path(__file__).parent
TIMES="move settled exposed received verdict".split()
def need(ok,msg):
    if not ok: raise ValueError(msg)
def quant(seq,p):
    return sorted(seq)[math.ceil(len(seq)*p/100)-1]
# Named synthetic fixture only. Other FOV profiles require their own qualification.
FIELDS="mode profile head width height scope capDigest planDigest motion thermal".split()
EXAMPLE=("A","sim01","Top","4000","3000","FOV-2D","example-cap-sim01","plan-sim01","StopAndGo","warm")
def analyze(rows,expected,*,compare_example=False):
    need(expected>0 and len(rows)==expected,"planned count mismatch")
    seen=set()
    groups=collections.defaultdict(list)
    for x in rows:
        k=x["request"]
        need(k.strip() and k not in seen,"duplicate or empty request")
        seen.add(k)
        mode=x["mode"]
        need(mode in ("A","B","C") and x["head"] in ("Top","Bottom") and x["profile"].strip(),"profile")
        n=int(x["plannedFrames"])
        need(n>0 and (mode!="A" or n==1) and (mode=="A" or n>1),"mode/frame mismatch")
        actual=int(x["receivedFrames"])
        need(actual>=0 and x["status"] in ("Complete","Timeout","Missing","Fault","Cancelled"),"status")
        need(x["quality"] in ("Pass","Fail","Unknown"),"quality")
        stages=[float(x[t]) if x[t] else None for t in TIMES]
        valid=[s for s in stages if s is not None]
        need(all(math.isfinite(s) and s>=0 for s in valid) and valid==sorted(valid),"clock/order")
        complete=x["status"]=="Complete"
        need(not complete or (len(valid)==5 and actual==n and valid[-1]>valid[0]),"false completion")
        need(all(isinstance(x.get(f),str) and x[f].strip() for f in FIELDS),"missing profile fields")
        need(int(x["width"])>0 and int(x["height"])>0,"invalid size")
        need(x["scope"]=={"A":"FOV-2D","B":"FOV-Multi","C":"FOV-3D"}[mode],"wrong scope")
        need(x["motion"] in ("StopAndGo","Fly"),"motion")
        groups[tuple(x[f] for f in FIELDS)].append((x,stages))
    report=[]
    for key,group in sorted(groups.items()):
        good=[s for x,s in group if x["status"]=="Complete"]
        lat=[s[-1]-s[0] for s in good]
        faults=collections.Counter(x["status"] for x,s in group if x["status"]!="Complete")
        failed=sum(x["quality"]!="Pass" for x,s in group)
        r=dict(zip(FIELDS,key))
        r.update(qualification="unmeasured",requests=len(group),complete=len(good),faults=faults,
               missingTimes=sum(None in s for x,s in group),qualityNotPassed=failed,
               frameMismatch=sum(int(x["plannedFrames"])!=int(x["receivedFrames"]) for x,s in group))
        if lat:
            r.update({"p"+str(i):round(quant(lat,i),6) for i in (50,95,99)})
            r["max"]=max(lat)
            if not faults:
                span=max(t[-1] for t in good)-min(t[0] for t in good)
                r["windowFovPerSecond"]=1000*len(good)/span
        r["screen"]="incomplete" if faults or failed else ("separate-budget" if not compare_example or key!=EXAMPLE else
                     ("within-trial-line" if quant(lat,95)<=250 else "over-trial-line"))
        report.append(r)
    return report
def read(path):
    with open(path,encoding="utf-8-sig",newline="") as f: return list(csv.DictReader(f))
def test():
    examples=read(HERE/"example.csv")
    need(analyze(examples,5)[0]["screen"]=="separate-budget","default is descriptive")
    a,b,c=analyze(examples,5,compare_example=True)
    for delta in [dict(profile="Non12MP_8000x6000"),dict(width="8000",height="6000"),
                  dict(thermal="cold"),dict(capDigest="other"),dict(motion="Fly"),dict(planDigest="other")]:
        other=dict(examples[0],request="x",**delta)
        mixed=analyze([examples[0],other],2,compare_example=True)
        need(len(mixed)==2 and sum(g["screen"]=="separate-budget" for g in mixed)==1,"mixed profile")
    
    need(a["p95"]==250 and a["p50"]==230 and a["screen"]=="within-trial-line","percentile")
    need(abs(a["windowFovPerSecond"]-2000/450)<1e-8,"overlap")
    need(b["screen"]=="separate-budget" and c["screen"]=="incomplete" and c["frameMismatch"]==1,"modes")
    row=examples[0]
    for change in (dict(receivedFrames="0"),dict(plannedFrames="2"),dict(verdict="nan"),dict(received="1"),
                   dict(move="-1"),dict(head=""),dict(quality=""),dict(received=""),dict(request="")):
        try: analyze([dict(row,**change)],1)
        except ValueError: continue
        raise ValueError("accepted "+str(change))
    for seq in ([row,row],[row],[]):
        try: analyze(seq,2)
        except ValueError: continue
        raise ValueError("accepted bad count or duplicate")
    for change,expect in [(dict(quality="Fail"),"incomplete"),(dict(verdict="251"),"over-trial-line")]:
        need(analyze([dict(row,**change)],1,compare_example=True)[0]["screen"]==expect,"screen")
    probe=read(HERE/"samples.csv")
    need(len(probe)==1500,"probe count")
    for op in ("copy12","copy36","crop64","blend12","pair12"):
        data=[x for x in probe if x["operation"]==op]
        need([int(x["sample"]) for x in data]==list(range(1,301)),"sample sequence")
        vals=[float(x["elapsed_ms"]) for x in data]
        need(all(math.isfinite(v) and v>0 for v in vals),"probe values")
        print(op,"P50/P95/P99",*[quant(vals,p) for p in (50,95,99)])
    print("diagnostic self-test passed")
if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--self-test",action="store_true")
    ap.add_argument("--compare-example",action="store_true",help="illustrative comparison restricted to the built-in synthetic profile")
    ap.add_argument("--expected",type=int)
    ap.add_argument("file",nargs="?")
    args=ap.parse_args()
    if args.self_test: test()
    elif args.file and args.expected: print(json.dumps(analyze(read(args.file),args.expected,compare_example=args.compare_example),indent=2,ensure_ascii=False))
    else: ap.error("use --self-test or FILE --expected N")
