"""Reverse trace of this V9 guide. Read-only. Run from any directory with Python 3.10+."""
from pathlib import Path
import argparse, csv, io, re, struct
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]

def require(test, why):
    if not test:
        raise ValueError(why)

def text(name):
    return (ROOT/name).read_text(encoding="utf-8-sig")

def table(name, key):
    data = list(csv.DictReader(io.StringIO(text(name))))
    out = {x[key]:x for x in data}
    require(len(out)==len(data)>0 and all(out), name+" keys")
    return out

def check_sources(sources, requirements, tasks):
    require(set(sources)=={f"S{i:03}" for i in range(1,69)}, "68 sources")
    require(set(requirements)=={f"R{i:02}" for i in range(1,49)}, "48 requirements")
    references=defaultdict(set)
    for sid,entry in sources.items():
        keys=entry["requirementIds"].split()
        require(all(x.strip() for x in entry.values()) and len(keys)==len(set(keys)),sid+" source")
        for k in keys: references[k].add(sid)
    require(set(references)==set(requirements),"missing/extra requirement")
    last=len(text("00-Requirements/brief.md").splitlines())
    next_line=3  # heading and blank line precede section 1
    for i in range(1,20):
        entry=sources[f"S{i:03}"]
        m=re.fullmatch(r"任务书行 (\d+)–(\d+|终)",entry["source"])
        require(m and int(m[1])==next_line,"brief gap "+entry["source"])
        end=last if m[2]=="终" else int(m[2])
        require(next_line<=end<=last,"brief boundaries")
        next_line=end+1
    require(next_line==last+1,"brief ending")
    pages=table("ui/pages.csv","pageId")
    reverse=defaultdict(set)
    for key,item in requirements.items():
        require(set(item["pages"].split())<=pages.keys() and all(v.strip() for v in item.values()),key+" pages or blank")
        require((ROOT/item["guide"]).is_file(), key+" missing guide")
        ids=item["tasks"].split()
        require(len(ids)==len(set(ids)),key+" duplicate task")
        for t in ids: reverse[t].add(key)
    require(reverse.keys()==tasks.keys(), "unmapped tasks "+str(reverse.keys()^tasks.keys()))
    print(f"{len(sources)} sources -> {len(requirements)} requirements -> {len(tasks)} tasks, both directions")
    return references,reverse

def check_work(tasks):
    mods=table("design/modules.csv","id")
    features=table("product/features.csv","functionId")
    planned=table("delivery/dispatch.csv","id")
    require(set(planned)==set(tasks) and len(tasks)==83,"dispatch coverage")
    require(set(features)=={x["functionId"] for x in mods.values()} and len(mods)==len(features)==28,"module mapping")
    mapped=set()
    for f,x in features.items():
        ids={k for k,t in tasks.items() if t["functionId"]==f}
        require(ids and set(x["tasks"].split())==ids and all(tasks[k]["owner"]==x["module"] for k in ids), f+" task mapping")
        mapped.update(ids)
    require(len(mapped)==63 and all(tasks[k]["functionId"]=="CROSS-GATE" for k in tasks.keys()-mapped),"feature task count")
    usage=defaultdict(set)
    for k,t in tasks.items():
        d=planned[k]
        require((ROOT/t["guide"]).is_file() and t["writeRoot"] in d["scope"].split() and
                "evidence/"+k+"/" in d["scope"].split(), k+" case-sensitive paths")
        require((d["owner"],d["goal"],d["output"],d["verify"],d["guide"])==
                (t["owner"],t["task"],t["deliverable"],t["acceptance"],t["guide"]),k+" dispatch drift")
        require(all(int(planned[pre]["wave"])<int(d["wave"]) for pre in t["after"].split()),k+" out of order")
        w=d["wave"]
        for token in ["slot-"+d["worker"]]+d["exclusive"].split():
            if token=="无附加独占": continue
            require(token not in usage[w], "duplicate resource "+w+" "+token)
            usage[w].add(token)
    print(f"{len(mods)} modules, {len(mapped)} feature tasks, {len(tasks)-len(mapped)} cross-cutting tasks, {len(usage)} waves")

def check_media():
    canonical=table("vision/algorithm-authority.csv","algorithmId")
    cost=table("vision/route-performance.csv","algorithmId")
    edits=table("ui/inspection-recipes.csv","algorithmId")
    require(cost.keys()==canonical.keys()==edits.keys() and len(cost)==26, "route list")
    for k,c in cost.items():
        require(c["routeId"]==canonical[k]["routeId"]==edits[k]["routeId"] and all(v.strip() for v in c.values()),k+" budget or editor mapping")
    doc=text("ui/11-visual-review.md")
    views=list((ROOT/"ui/views").glob("*.png"))
    require(len(views)==21 and {p.name for p in views}==set(re.findall(r"\(views/([^()]+\.png)\)",doc)), "unreviewed image")
    for p in views:
        with p.open("rb") as stream: header=stream.read(24)
        require(header[:8]==b"\x89PNG\r\n\x1a\n" and struct.unpack(">II",header[16:])==(1920,1080), p.name+" dimensions")
    print("26 route mappings, 21 full-HD design images referenced by visual review")

def check_manuals():
    full={"智":95,"中":92,"伍":36,"修":29,"统":19,"影":8,"算":464}
    selected={"P11":(3,39),"P18":(3,21),"P19":(3,9),"MEK":(3,16),
              "KYC":(19,32),"VIS":(2,2),"AV":(3,13)}
    bounds={k:(1,v) for k,v in full.items()} | selected
    cases=table("delivery/operator-cases.csv","id")
    pages=defaultdict(set)
    seen=set()
    rows=list(csv.DictReader(io.StringIO(text("product/manual-coverage.csv"))))
    for entry in rows:
        k=entry["source"]
        lo,hi=int(entry["first"]),int(entry["last"])
        require(k in bounds and bounds[k][0]<=lo<=hi<=bounds[k][1],k+" page range")
        require(entry["unit"]==("XML段" if k=="算" else "PDF物理页") and
                entry["scope"]==("主要" if k in full else "选读") and
                entry["observation"].strip() and entry["disposition"].strip(),k+" scope or evidence")
        pages[k].update(range(lo,hi+1))
        b=entry["caseId"]
        if b:
            require(b in cases and (entry["casePages"],entry["caseTasks"])==
                    (cases[b]["pages"],cases[b]["tasks"]),b+" crosswalk drift")
            seen.add(b)
        else:
            require(not entry["casePages"] and not entry["caseTasks"],"orphan crosswalk")
    require(seen==set(cases) and len(seen)==21,"missing role scenario")
    for k,(lo,hi) in bounds.items():
        require(pages[k]==set(range(lo,hi+1)),k+" gap in declared scope")
    for key,needed in {"B03":"V02-A V04-A P03-A P05-A", "B05":"P03-NOCAD U01-2D","B06":"P05-2D V04-B",
                       "B15":"BACKML","B20":"P08-SPC I03-B"}.items():
        require(set(needed.split())<=set(cases[key]["tasks"].split()),key+" missing implementation")
    checks=re.findall(r"^\|(B\d{2}) (UI\d{3}) ",text("audit/operation-crosscheck.md"),re.M)
    require(len(checks)==len(cases) and {b for b,page in checks}==set(cases),"crosscheck coverage")
    for b,page in checks:
        require(page in cases[b]["pages"].split(),b+" crosscheck entry")
    print(len(rows),"manual sections, 279 primary PDF pages, 464 XML paragraphs, 103 selected PDF pages, 21 scenarios")

def check_index():
    index=text("CONTENTS.md")
    files={x.relative_to(ROOT).as_posix() for x in ROOT.rglob("*") if x.is_file() and "__pycache__" not in x.parts and ".git" not in x.parts}
    entries=re.findall(r"^\|(\d+)\|\[([^\]]+)\]\(([^)]+)\)\|(.+?)\|$",index,re.M)
    require(len(entries)==len(files) and {x[2] for x in entries}==files,"index delta "+str(files^{x[2] for x in entries}))
    for pos,(n,label,path,desc) in enumerate(entries,1):
        require(pos==int(n) and label==path and desc.strip() and (ROOT/path).resolve().is_relative_to(ROOT), "index item "+path)
    print(len(files),"indexed files, no external file dependencies in index")

def main():
    s=table("00-Requirements/sources.csv","sourceId")
    req=table("product/requirements.csv","id")
    tasks=table("delivery/tasks.csv","id")
    parser=argparse.ArgumentParser()
    group=parser.add_mutually_exclusive_group()
    group.add_argument("--source",choices=sorted(s))
    group.add_argument("--task",choices=sorted(tasks))
    args=parser.parse_args()
    refs,back=check_sources(s,req,tasks)
    check_work(tasks)
    check_media()
    check_manuals()
    check_index()
    if args.source or args.task:
        keys=s[args.source]["requirementIds"].split() if args.source else sorted(back[args.task])
        for rid in keys:
            row=req[rid]
            print(rid,row["requirement"],row["guide"],row["pages"],"\n 验收",row["acceptance"])
            for sid in sorted(refs[rid]):
                if not args.source or sid==args.source:print(" ",sid,s[sid]["source"],s[sid]["meaning"])
            for tid in row["tasks"].split():
                if args.task and tid!=args.task:continue
                t=tasks[tid]
                print(" ",tid,t["owner"],t["task"],t["guide"],"\n  验收",t["acceptance"])

if __name__=="__main__":
    main()
