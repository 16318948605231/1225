# 生产链复核、反例与复验

[工单](../delivery/tasks.csv) · [契约](../design/contracts.md) · [绑定](../design/topology.md) · [站点 SQL](../design/station.sql) · [界面](../ui/11-visual-review.md)

本次核到设计契约、本机 SQLite 约束、合成向量与诊断脚本。工单仍须由实现方以应用端口、现场回执和授权环境验证，不能据此把生产功能改成已交付。

## 第一轮发现与第二轮反例

|归属和入口|发现并收紧的条件|第二轮故障输入与预期|证据范围|
|---|---|---|---|
|I01-A/B、I06-B [登录与值守](../operations/service.md)|兼岗权限曾可被理解为直接合并。按当前岗位和站域收窄，用实际人员核职责分离|工程师持编程票请求实采应拒绝。维护岗重新授权后仍需联锁。业务库不可写但身份提供方可用，已满足设备条件时可登录、禁止接板|核文档与岗位表，待身份和台架测试|
|H01-A/B、H02-A/B、V10-A/B、P06-B [设备与实物](../operations/line.md)|上、下模组各有独立运动机构，同一轨道只绑定一个实体。停用仍核安全，未装不探测|仅上机遇双面程序应拒绝。双面机检单面只派一个头。上下重复轴、缺一头回执、代次错、计划错、重复回执均拒绝相应非法写入|绑定向量与 SQLite 拒绝测试，实际避碰、光电、门禁、停放待台架|
|P03-A/B、P04-B、P06-A/B [草稿](../engineering/editing.md) 与 [发布](../engineering/release.md)|候选校验未过和已受理切换失败的恢复动作不同。已受理失败不得暗中使用旧版接新板|A 两头固定 R17。B 在 R19 受理后绑定才使用 R19。B 抢先则 C 首次绑定 R19。待生效时再次送 R20 拒绝覆盖。中断后查同一命令|核顺序与事务要求，待应用迁移、并发及断电试验|
|V08-A/B、P07-A/B [复判](../operations/review.md)|不为无复判任务的运行创建空票。独立缓存尚未扩表或实物验收时不能分流|两票先后处理不同 Finding，后票 Accept 不得盖掉前票 Reject。上面可辨字符、下面丢帧时无普通整板接受任务。纠错样本不反写模型|租约、逐项处置向量及 SQL 守卫，待复判客户端与缓存实测|
|I03-B、P09-A/B [断网矩阵](../operations/line.md)|中心库与 MES 先前未按组合逐项明确。固定本地事实来源和各自回执|同一事件两个目标，中心已收、MES 未收。重送同键不重计。中心和 MES 同时断线且本地已满时不接板。强制联机断开不能用中心在线替代|本机 SQL 去重、隔离与回滚，待中心实例、客户协议和实际网络故障测试|
|P08-A/B [统计](../operations/quality.md)|实体首检根不按面拆分。补充 X̄-S、np、c 计算与适用限制|同一实体两个缺陷、一项多曝光，另一实体合格，应为两实体、一个不合格实体、两条缺陷。甲缺一面不得汇总为合格|手算与数值复算，待投影、真实量具与基线核验|
|I06-A、P05-A、P06-B [UI150](../ui/02-workspaces.md)|从发运动指令前到本视野全部二维结果汇总，约 250 ms 对应单头单张 1,200 万像素。P95 为建议验证线，P50、P99 分列|时间倒序、缺事件、少帧、重复请求不能伪作完整达标样本。多曝光和三维各用自身预算|诊断自测和五行合成样例，未测量真实整机时间|

## 可复验记录

在本指南根目录运行以下命令。首项只加载本地校验函数及内存数据库。第二项核对合成性能向量和已记录的基础操作样本。第三项列出分组。

~~~powershell
python -B -c "import sys; sys.path.insert(0,'delivery'); import check; check.database(); check.vectors()"
python -B performance/analyze.py --self-test
python -B performance/analyze.py performance/example.csv --expected 5
~~~

本轮该次运行采用 SQLite 3.49.1，报告 66 次非法写入被拒，机型 16 组与设计 22 组向量通过。后续新增用例以最新校验输出为准。性能自测通过，示例 A 组两个合成请求总时长分别 230、250 ms，B 组独立预算，C 组有超时、缺帧及质量未通过。此处的合成时间只测试统计逻辑。

另用全新内存数据库执行以下附加复验，已见三个唯一性冲突，核得两个目标互不代替，事务失败后表内仍为 1 条事实和 2 条投递。以下代码可单独保存为临时 Python 文件，在指南根目录运行，不连接真实设备、MES 或中心库。

~~~python
from pathlib import Path
import sqlite3
db = sqlite3.connect(":memory:")
db.executescript(Path("design/station.sql").read_text(encoding="utf-8"))
run = db.execute
digest = "a" * 64
run("INSERT INTO object_ref VALUES(?,1,'test',null,'now')", (digest,))
fact = "INSERT INTO fact VALUES(?,?,?,?,'InspectionCompleted','A',1,?)"
outbox = "INSERT INTO outbox VALUES(?,?,'Pending',0,null,null)"
run(fact, ("E1","S1","ep1",1,digest))
run(outbox, ("E1","pg"))
run(outbox, ("E1","mes"))
for sql, args in [
    (outbox, ("E1","pg")),
    (fact, ("E1","S1","ep1",2,digest)),
    (fact, ("E2","S1","ep1",1,digest))
]:
    try:
        run(sql,args)
    except sqlite3.IntegrityError:
        continue
    raise AssertionError(args)
run("UPDATE outbox SET state='Acked',receipt='PG1' WHERE event_id='E1' AND destination='pg'")
assert run("SELECT destination,state FROM outbox ORDER BY destination").fetchall() == [
    ("mes","Pending"), ("pg","Acked")
]
db.commit()
try:
    with db:
        run(fact, ("E2","S1","ep1",2,digest))
        run(outbox, ("E2","pg"))
        run(outbox, ("E2","pg"))
except sqlite3.IntegrityError:
    pass
assert run("SELECT count(*) FROM fact").fetchone() == (1,)
assert run("SELECT count(*) FROM outbox").fetchone() == (2,)
~~~

补充复算的教学数据为 I-MR 的 σ̂=0.01128/1.128=0.01。X̄-S 的均值下限和上限约 0.08573、0.11427，S 上限 0.02089。np 的上下限约 7.2721、32.7279。c 的上下限为 4、28。上述数值和例图均不得用作生产默认值。
