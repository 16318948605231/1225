"""Standalone model tests. Not a PostgreSQL driver or production implementation."""
import sqlite3
from pathlib import Path
def need(v):
    if not v:raise ValueError("unexpected result")
db=sqlite3.connect(":memory:")
db.executescript((Path(__file__).resolve().parents[1]/"design/station.sql").read_text(encoding="utf8"))
d="a"*64
db.execute("insert into object_ref values(?,1,'test',null,'2026-01-01T00:00:00Z')",(d,))
def append(e,n,digest=d):
    db.execute("insert into fact values(?,'S','E',?,'Capture','R',1,?)",(e,n,digest))
append("A",41)
for e,n in [("A",41),("B",41),("A",42),("C",0),("D",-1)]:
    try:append(e,n)
    except sqlite3.IntegrityError:continue
    raise ValueError("unexpected insert")
db.execute("create table receipt(site text,station text,epoch text,seq integer,event text unique,body text,unique(site,station,epoch,seq))")
water=40
def submit(n,e,body):
    global water
    keys=("F","S","E",n,e,body)
    with db:
        try:db.execute("insert into receipt values(?,?,?,?,?,?)",keys)
        except sqlite3.IntegrityError:
            rows=db.execute("select * from receipt where (site=? and station=? and epoch=? and seq=?) or event=?",keys[:5]).fetchall()
            return "replay" if rows==[keys] else "conflict"
        while db.execute("select 1 from receipt where site='F' and station='S' and epoch='E' and seq=?",(water+1,)).fetchone():
            water+=1
    return "new"
need(submit(42,"B","b")=="new" and water==40)
need(submit(42,"B","b")=="replay" and water==40)
need(submit(41,"A","a")=="new" and water==42)
need(submit(41,"A","a")=="replay")
for args in [(42,"C","b"),(43,"B","b"),(42,"B","c"),(42,"A","a")]:
    need(submit(*args)=="conflict" and water==42)
need(db.execute("select count(*) from receipt").fetchone()==(2,))
print("5 invalid station facts rejected, 8 delivery steps, 2 unique receipts, watermark",water)
