"""Dependency and exclusive-resource planning. Does not assign work or change tasks."""
from pathlib import Path
import csv,argparse,itertools,subprocess,sys
here=Path(__file__).resolve().parent
def read(p):
    with (here/p).open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
tasks={x["id"]:x for x in read("tasks.csv")}
deps={k:set(t["after"].split()) for k,t in tasks.items()}
children={k:{x for x in tasks if k in deps[x]} for k in tasks}
resources={
 "独立签发人":"APP2 P04-B LIVE2 P06-B G3 G4 FAT SAT",
 "盲测集":"V06-B V07-B G3 G4 FAT SAT",
 "集成基线":"BASE API SQL FREEZE FAT SAT",
 "一号隔离工位":"KH K3 H01-A H01-B H02-A H02-B P06-B U01-B LIVE2 G2 G3 G4 FAT SAT",
 "计量台":"K3 V05-A V05-B H01-B U01-B G3 G4 FAT SAT",
 "GPU与功耗基准":"KU KM BACKML V07-A V07-B V09-B I04-B V03-B G2 G3 G4 FAT SAT",
 "工作站屏幕":"KU V09-A V09-B U01-A U01-2D U01-B G1 G4 FAT SAT",
 "中心故障测试库":"I03-B I06-B P08-B P09-B G4 FAT SAT",
 "客户接口沙箱":"KX P09-A P09-B G4 FAT SAT",
 "独占负载机":"KS I04-B V01-B V03-B V09-B U01-B G1 G2 G3 G4 FAT SAT"}
def need(v,msg):
    if not v: raise ValueError(msg)
def locks(k):
    t=tasks[k];path=t["writeRoot"]
    a={path,"evidence/"+k+"/"}
    if path.startswith("src/"):a.add("tests/"+path[4:])
    return a,{r for r,ids in resources.items() if k in ids.split()}
def conflicts(a,b):
    p,r=locks(a);q,s=locks(b)
    return bool(r&s) or any(u.casefold().startswith(v.casefold()) or v.casefold().startswith(u.casefold()) for u in p for v in q)
def closure(keys,edges):
    seen=set();todo=list(keys)
    while todo:
        k=todo.pop()
        if k not in seen:seen.add(k);todo.extend(edges[k])
    return seen
def validate():
    need(set().union(*(set(v.split()) for v in resources.values()))<=tasks.keys(),"resource typo")
    for k in tasks:
        need(k not in closure(deps[k],deps),"cycle "+k)
    need(closure(["SAT"],deps)==tasks.keys(),"orphan")
    for k in ("G1","G2","U01-2D","P08-SPC","P03-NOCAD","P05-2D"):
        forbidden={"KM","K3","KX","BACKML","BACK3"}
        if k!="G2":forbidden.add("KH")
        need(not closure([k],deps)&forbidden,"external coupling "+k)
    for a,b in [("P03-NOCAD","P03-B"),("P05-2D","P05-B"),("P08-SPC","P08-B"),("U01-2D","U01-B"),("V10-A","P06-A"),("P08-A","U01-A"),
                ("V10-B","H02-B"),("P03-B","P04-B"),("I02-B","P06-B"),("I03-B","P06-B"),
                ("I03-B","P09-B"),("I03-B","P08-SPC")]:
        need(a in deps[b],"missing prerequisite "+a)
def waves(n,skip,done=(),include=None):
    need(n>0 and skip<=tasks.keys(),"bad workers or missing task")
    waiting=(set(tasks) if include is None else include)-set(done)-closure(skip,children)
    result=[]
    preferred=[closure([k],deps) for k in ("FREEZE","G1","U01-2D","G2","G3","G4","SAT")]
    while waiting:
        line=[]
        for k in sorted(waiting,key=lambda k:(next(i for i,g in enumerate(preferred) if k in g),-len(closure([k],children)),k)):
            if len(line)>=n:break
            if deps[k]&waiting or any(conflicts(k,j) for j in line):continue
            line.append(k)
        need(line,"cycle or resource deadlock")
        waiting.difference_update(line);result.append(line)
    return result
def check(lines,n,skip):
    seen=set()
    for line in lines:
        need(0<len(line)<=n and len(set(line))==len(line),"worker count")
        need(not any(conflicts(k,j) for k,j in itertools.combinations(line,2)),"collision")
        need(all(k not in seen and deps[k]<=seen for k in line),"predecessor")
        seen.update(line)
    need(seen==set(tasks)-closure(skip,children),"incomplete schedule")
def report():
    out=[]
    for i,line in enumerate(waves(4,set()),1):
        for j,k in enumerate(line,1):
            t=tasks[k];paths,res=locks(k)
            out.append(dict(wave=i,worker=j,id=k,owner=t["owner"],goal=t["task"],requires=t["after"] or "起点",
                scope=" ".join(sorted(paths)),exclusive=" ".join(sorted(res)) or "无附加独占",
                sameWave=" ".join(l for l in line if l!=k) or "独行",
                conflicts=" ".join(sorted(b for b in tasks if k!=b and conflicts(k,b))) or "无",
                merge=len(out)+1,output=t["deliverable"],verify=t["acceptance"],unlocks=" ".join(sorted(children[k])) or "交付",
                guide=t["guide"]))
    return [{k:str(v) for k,v in row.items()} for row in out]
def candidates(workers,hold,done,active):
    need(workers>0 and done.isdisjoint(active) and (done|active|hold)<=tasks.keys(),"invalid active set")
    need(len(active)<=workers,"already over capacity")
    need(all(deps[k]<=done for k in active|done),"active or verified predecessor missing")
    need(not any(conflicts(a,b) for a,b in itertools.combinations(active,2)),"active resource collision")
    free=workers-len(active)
    if not free:return []
    eligible={k for k,t in tasks.items() if deps[k]<=done and t["status"]=="尚未开发" and k not in active
              and not any(conflicts(k,a) for a in active)}
    return waves(free,hold,done,eligible)[:1]

def selftest():
    validate()
    for n,skip in itertools.product([1,2,4,8],[set(),{"KH","K3","KM","KX"},{"K3","KM","KX"},{"K2"},{"KU"},{"KS"},{"KF"}]):
        check(waves(n,skip),n,skip)
    need(conflicts("U01-B","G3") and conflicts("P06-B","H01-A"),"station use")
    need(conflicts("H01-A","H02-A") and conflicts("V03-B","BACK3") and conflicts("V07-A","V09-B"),"expected locks")
    need(not conflicts("BACK3","BACKML"),"backend isolation")
    need(report()==read("dispatch.csv"),"stale dispatch.csv")
    done={"BASE"}
    need(not candidates(1,set(),done,{"API"}),"one occupied seat")
    need(not candidates(4,set(),done,{"API","K2","KF","KU"}),"four occupied seats")
    for w,a in [(1,{"K2","KU"}),(4,{"K3","KH"}),(4,{"G1"})]:
        try:candidates(w,set(),done,a)
        except ValueError:continue
        raise AssertionError("invalid active ledger accepted")
    need(sum(map(len,candidates(2,set(),done,{"API"})))<=1,"remaining seats")
    print("28 schedules and 6 occupancy checks, dispatch synchronized")
if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--workers",type=int,default=4,help="total execution seats including assigned work")
    ap.add_argument("--hold",nargs="*",default=[])
    ap.add_argument("--self-test",action="store_true")
    ap.add_argument("--export",action="store_true",help="refresh static four-worker guide table")
    ap.add_argument("--ready",action="store_true",help="only unassigned initial candidates based on ledger status")
    ap.add_argument("--repo",help="verified product repository required with completed entries")
    args=ap.parse_args()
    validate()
    if args.export:
        rows=report()
        with (here/"dispatch.csv").open("w",encoding="utf-8-sig",newline="") as f:
            w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    if args.self_test:selftest()
    hold=set(args.hold)
    need(hold<=tasks.keys(),"unknown hold")
    if args.ready:
        done={k for k,t in tasks.items() if t["status"]=="已完成并验证"}
        cmd=[sys.executable,"-B","-X","utf8",str(here/"check.py")]
        if done:
            need(args.repo,"verified ledger requires --repo")
            cmd.extend(["--repo",args.repo])
        subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL)
        active={k for k,t in tasks.items() if t["assignee"].strip() and k not in done}
        print("candidates only",*candidates(args.workers,hold,done,active))
    else:
        lines=waves(args.workers,hold);check(lines,args.workers,hold)
        for i,line in enumerate(lines,1):print(i,*line)
        print("planned",sum(map(len,lines)),"held",*sorted(closure(hold,children)))
