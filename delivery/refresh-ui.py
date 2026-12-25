"""Rebuild only the derived, offline illustration catalog. Run from a guide copy."""
import csv, json, re
from pathlib import Path

def source(root):
    def read(name):
        with (root/name).open(encoding="utf-8-sig",newline="") as f:
            return list(csv.DictReader(f))
    links = re.findall(r"^\|([A-Za-z]+)\|([^|]+)\|(UI\d+(?: UI\d+)*)\|$",
                       (root/"ui/07-context-menus.md").read_text(encoding="utf8"),re.M)
    names=dict(re.findall(r"^\|([DZ]\d{2}) ([^|\n]+)\|\x60[A-Z0-9]+-\d{2}\x60",
                         (root/"vision/decision.md").read_text(encoding="utf8"),re.M))
    cross=re.findall(r"^\|(UI\d+)\|(UI\d+)\|([A-Za-z]+)\|([^|]+)\|$",
                      (root/"ui/08-navigation.md").read_text(encoding="utf8"),re.M)
    labels={}
    for f in sorted((root/"Languages").glob("*.json")):
        obj=json.loads(f.read_text(encoding="utf-8-sig"))
        for k,v in obj["strings"].items():
            if k.startswith(("page.","cmd.","route.","field.")):
                labels.setdefault(k,{})[obj["locale"]]=v
    return dict(labels=labels,surfaces=read("ui/surfaces.csv"),recipes=read("ui/inspection-recipes.csv"),
                fields=read("ui/inspection-fields.csv"),profiles=read("vision/profile-parameters.csv"),
                icons=read("ui/icons/manifest.csv"),pages=read("ui/pages.csv"),commands=read("ui/commands.csv"),
                walks=read("ui/walkthroughs.csv"),layouts=read("ui/layouts.csv"),names=names,
                cross=[dict(origin=a,dest=b,role=r,guard=g) for a,b,r,g in cross],
                menus=[dict(key=k,title=t,ids=ids.split()) for k,t,ids in links],
                routes=read("vision/algorithm-authority.csv"),params=read("vision/parameter-schemas.csv"))

def render(root):
    path=root/"ui/browse.html"
    html=path.read_text(encoding="utf-8-sig")
    start='<script type="application/json" id="catalog">'
    a=html.index(start)+len(start)
    b=html.index('</script>',a)
    data=json.dumps(source(root),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    return html[:a]+data+html[b:]

if __name__=="__main__":
    root=Path(__file__).resolve().parents[1]
    (root/"ui/browse.html").write_text(render(root),encoding="utf8")
    print("Updated ui/browse.html from registered guide tables.")

