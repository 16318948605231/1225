"""Exercise guide validation on isolated copies. No product or device access."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
# (relative file, original fragment, deliberately wrong replacement, required diagnostic)
CASES = [
    ('ui/commands.csv','试找标记,定位,MarkGroup','试找标记,定位,MarkGroup ProgramPart','workspace action scope MarkGroup'),
    ('ui/commands.csv','选择工作模式…,启动,ModeChooser','选择工作模式…,启动,ModeChooser ProgramTree','workspace action scope ModeChooser'),
    ('ui/commands.csv','流程动画,显示,Timeline','流程动画,显示,Timeline ProductionRow','workspace action scope Timeline'),
    ('ui/commands.csv','相机与光源…,取像,DebugSource','相机与光源…,取像,DebugSource ProgramPart','workspace action scope DebugSource'),
    ('ui/commands.csv','试找标记,Read,P04','试找标记,Write,P04','menu write operations changed'),
    ('vision/profile-parameters.csv','Capture,PathPlannerRevision','Capture,Unregistered','profile missing'),
    ('00-Requirements/sources.csv','R04 R11 R19 R21 R23 R26 R36 R43','R04 R11 R19 R21 R23 R26 R36','source traceability'),
    ('design/station.sql','FOREIGN KEY(action_id,run_id) REFERENCES route_action(id,run_id) DEFERRABLE INITIALLY DEFERRED','CHECK(length(action_id)>0)','orphan permit committed'),
    ('Languages/zh-CN.json', '"page.UI060": "检查项与依赖"', '"page.UI060": "错误标题"', 'resource label drift page.'),
    ('product/requirements.csv', 'UI172 UI175 UI024 UI027 UI173', 'UI172 UI175 UI024 UI027', 'topology mapping'),
    ('delivery/tasks.csv', 'G1,CROSS-GATE,真实离线纵向贯通,P04-A', 'G1,CROSS-GATE,真实离线纵向贯通,KH P04-A', 'offline/2D dependency leak'),
    ('Languages/en-US.json', '{count}', '{total}', 'invalid translation'),
    ('ui/pages.csv', 'UI172,UI143', 'UI171,UI143', 'duplicate'),
    ('vision/profile-parameters.csv', 'BackupPairRef', 'LostBackup', 'profile missing'),
    ('ui/icons/manifest.csv', 'View.Focus', 'Broken.Focus', 'missing menu icon'),
    ('design/station.sql', "AND state='Completed'))", "AND state IN ('Completed','Incomplete')))", 'invalid write accepted'),
    ('ui/browse.html', '单上运行', '旧视图', 'catalog'),
    ('ui/inspection-fields.csv', '标出交叠面积和有效分母,ratio', '标出交叠面积和有效分母,mm', 'field drift'),
    ('ui/inspection-recipes.csv', 'D02,OCC-01,元件有无', 'D00,OCC-01,元件有无', 'inspection recipe coverage'),
    ('ui/surfaces.csv', 'UI060,内嵌页签', 'UI990,内嵌页签', 'form coverage'),
    ('ui/commands.csv', '几何,WindowRow,只预览解除', '几何,ProgramPart,只预览解除', 'unsafe Delete'),
    ('delivery/operator-cases.csv', 'B01,Maintenance', 'B01,Operator', 'operator page or source'),
    ('ui/inspection-fields.csv', '逐码窗，客户锁定时只读', '允许随时改', 'quality switch authority'),
    ('product/requirements.csv', 'UI056 UI059 UI060 UI161 UI162 UI163', 'UI056 UI059 UI060 UI161 UI163', 'edit traceability'),
    ('vision/two-d.md', '|D02|OCC-01|应装', '|D02|OCC-01|错配', 'specialist pipeline drift'),
    ('ui/walkthroughs.csv', 'W23,空白器件首次添加有无,Programmer', 'W23,空白器件首次添加有无,Operator', 'invalid walk role'),
    ('ui/commands.csv', '移除检测项…,变更范围,CheckRow CheckMany', '移除检测项…,变更范围,CheckRow', 'inspection menu CheckMany'),
    ('ui/icons/manifest.csv', 'Program.Inspection.Remove,移除检测项…,CheckRow|CheckMany', 'Program.Inspection.Remove,移除检测项…,CheckRow', 'icon command context'),
    ('product/requirements.csv', 'U01-B BACKML,UI100', 'U01-B,UI100', 'unmapped task in requirements'),
    ('product/requirements.csv', 'UI150 UI030 UI027 UI173', 'UI030 UI027 UI173', 'performance traceability'),
    ('product/requirements.csv', 'P05-B G4 P05-2D,UI066', 'P05-B G4,UI066', 'offline extension traceability'),
    ('00-Requirements/sources.csv', 'R36 R43', 'R36 R42', 'source traceability'),
    ('product/features.csv', 'P04-A P04-B APP2', 'P04-A P04-B', 'task binding P04'),
]


def execute(root, script):
    result = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", str(root / "delivery" / script)],
        cwd=root, capture_output=True, encoding="utf8", timeout=90)
    return result


def must_pass(root, script):
    result = execute(root, script)
    if result.returncode:
        raise RuntimeError(f"{script} failed before the negative check: {result.stderr}")


def main():
    # Only the guide is copied. Never copy a product workspace or its evidence.
    with TemporaryDirectory(prefix="AOI-Guide-") as folder:
        copy = Path(folder) / "Guide"
        if copy.resolve().is_relative_to(ROOT):
            raise RuntimeError("Use a system temporary directory outside the guide")
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns("__pycache__", ".git"))
        must_pass(copy, "check.py")
        for n, (rel, original, wrong, reason) in enumerate(CASES, 1):
            target = copy / rel
            content = target.read_text(encoding="utf-8-sig")
            if original not in content:
                raise RuntimeError(f"Update the test input for {rel} before drawing conclusions")
            target.write_text(content.replace(original, wrong, 1), encoding="utf8")
            # Rebuild derived data so a stale catalog cannot mask a semantic error.
            if rel.endswith(".csv"):
                must_pass(copy, "refresh-ui.py")
            result = execute(copy, "check.py")
            if result.returncode == 0 or not result.stderr or reason not in result.stderr.splitlines()[-1]:
                raise RuntimeError(f"{rel} expected {reason!r}, got {result.stderr[-600:]}")
            print(f"{n:02} rejected {rel} ({reason})")
            shutil.copyfile(ROOT / rel, target)
            shutil.copyfile(ROOT / "ui/browse.html", copy / "ui/browse.html")
        must_pass(copy, "check.py")
        print(f"PASS {len(CASES)} rejected changes, clean guide verified before and after")


if __name__ == "__main__":
    main()
