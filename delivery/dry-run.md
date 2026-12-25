# AI 工单执行演练

[总入口](../README.md) · [启动指令](grok-start.md) · [工单](tasks.csv) · [任务卡](task-card-template.md) · [拒绝条件](stop-conditions.md) · [职责登记](authority-registry.csv)

本页模拟开发者拿到工单后的读表、判断、拒绝和交接。命令在本指南根目录执行，只读。未调用 AI 服务，示例没有授予权限，也不推进台账。复核人应让执行者先交出答案，再按本页核对。如果现场台账已变化，按当前行和产品证据重算。

## 1　从首个任务开始

```powershell
python -B -X utf8 delivery/check.py --waves
python -B -X utf8 delivery/check.py --task BASE
python -B -X utf8 delivery/fixtures.py --self-test
```

初始状态应只有 BASE 无未通过前置。所有工单的开发状态都为“尚未开发”。分层输出用来查依赖，不能一次领取整层。BASE 的责任方为 Lead，治理入口为 delivery/tasks.csv#id，写根 bootstrap/。新仓初始化、src/tests 骨架与共享工程属性按[执行计划](plan.md)的例外范围另核对。BASE 不创建虚假的检测成功实现。使用新产品根、VS2026、.NET 10 x64 和本机安装的 DevExpress，记录环境、硬件待定项和样本权限。前置证据、独占范围和身份授权分别核对。初始无分派时，普通执行人停在只读报告，指定主控按启动协议办理。

## 2　接到“给元件位号 R32 增加有无，删掉不用的定位”

```powershell
python -B -X utf8 delivery/check.py --task P03-A --requirement R39 --route D02 --page UI060 --menu CheckRow
python -B -X utf8 delivery/check.py --walk W20 --page UI161 --menu DraftChanges
python -B -X utf8 delivery/check.py --walk W21 --page UI059 --menu CheckMany
python -B -X utf8 delivery/check.py --walk W22 --page UI069
python -B -X utf8 delivery/check.py --walk W23 --page UI163
```

### 期望交回的开工报告

|栏|能开工前必须证明的事实|
|---|---|
|边界|R15、R39、R41。F-P03 归 P03，入口 `IPlanCompiler.BuildAsync(DraftInput) → CompiledPlan`。本次只编制计划和验证编辑语义。允许的产品写根是 `src/Pcba.Authoring/`，对应测试在 `tests/Pcba.Authoring/`。证据目录为 `evidence/P03-A/<attempt>/`。查[模块卡](../design/modules/P03.md)和[编辑事务](../engineering/editing.md)，不凭按钮名新增公开接口。|
|事实|D02 对应 OCC-01。以产品、变体、工序、面、子板、目标及意图解析检查键，不能靠显示行号。装配期望取 P01，方法取已选策略。一个有无实例只编译一个 PresenceMethod。形状或灰度需 D01，颜色和 Blob 可独立取证，高度引用 Z01。取证与判定由 V04、适用的 V05 和 P05 分担。|
|计划|① 准备应装、DNP 与遮挡输入，先写重复意图、缺依赖和越权反例。② 核对关联样本与参数域。③ 构造目标图并只编译一次。④ 比对输出键、引用、覆盖、失效范围及重复执行摘要。⑤ 附命令、失败记录和消费者复测范围。|
|阻塞|初始台账中 FREEZE、P01-A、P02-A、V01-A、V02-A、V03-A 均未通过，且 P03-A 未分派。现在只能模拟阅读。端口操作缺定义时回 API 与契约负责人，禁止自行新增第二编译器。|

### 逐步反查

1. 打开[离线编辑演练](../ui/rehearse.html)。同一位号连续添加两次，只有一个有无行。对形状方法删 D01 时必须列出使用者，不能静默改为颜色或因低分改用 Blob。明确更换为颜色后核校准、通道、样本和依赖。未得证据时显示待补。通过最终图检查才可解除原引用。
2. 查 UI060、UI163、UI062。Insert 请求查重，F2 展开，检查行 Delete 只读预览。窗口行 Delete 只解除本项引用。输入框、画布和生产画面不得触发移除。UI059 只合并到缓冲，UI161 的 Program.Draft.Save 才持久化。版本冲突整批拒绝，回执不明查原命令。
3. 检查[参数与控件](../ui/inspection-fields.csv)。遮挡全无证据为 NotObservable，冲突或部分不足为 Uncertain。空位已证实在应装和不装时的预期相反。模板低分不能单独证明空位。P03-A 只验证编译和绑定；P05 用同一计划另验这些结论。不能为提前演示把判断复制进 U01 或 P03。
4. UI 自动预览经 P04 使用同一 P05，过期结果丢弃。Ctrl+F5 需要冻结输入并单独建立局部回放。送审仍需锁定集和独立证据。签发与启用按[换板事务](../engineering/release.md)复验。仅 Approved 时下一板仍使用合法旧版。旧版不合法则暂停接板。
5. 交给 U01-A 核单项，P03-B 核批量，U01-B 核多角色焦点和回退。只返回自己工单的结果和限制。示例通过不能把这些后续工单改为完成。

## 3　用其他任务检查是否越界

|执行命令的附加参数|合格答案|必须拦截的推断|
|---|---|---|
|`--task V04-A --profile Mark --page UI180`|每组两个独立小图，坐标还原后求刚体变换。帧和搜索完整、仅无候选或低分时可试一次已签备用组，歧义或几何冲突待核|把两个点合成整板模板，或按分数遍历多个算法选最容易过的结果|
|`--task P05-A --route D08`|脚对正反顺序归一，单一桥连判定，未绑定高度的二维路径独立验证|因有三维示例给所有二维站加高度前置|
|`--task P06-A --requirement R04 --page UI172`|按实装、启用、产品必检和实际派发四项区分单上与双面，按同一实体冻结|单上等未装的下头，双面重复记两块板|
|`--task U01-B --walk W18 --page UI179`|生产中只用缓存。缺槽报缺图，实采需维护角色和试验许可。联调侧栏不自发指令|编程权限自动转换成维护权限|
|`--task P07-A --walk W05 --page UI080`|未解决的质量锁阻断提交，超时后查原票、原命令。机器原判与人工复判并存|复判直接放行、改模型或重发实物动作|

## 4　验证检查器本身

使用 `--profile Unknown` 或 `--task UNKNOWN` 应返回非零。有效查询也可能报告前置未验或未分派。已存在完成工单时按[任务卡第 7 节](task-card-template.md)传入 `--repo` 复核实际提交、前置和证据附件。命令行各筛选项可联合阅读，但不会自动证明任意拼接的页面、菜单、任务和路线具有关联，必须核对表中关系。复核意见按真实工单登记。禁止用本页的期望答案填充实际测量值。

在指南根目录执行 `python -B -X utf8 delivery/regression.py`。脚本仅在系统临时目录复制本指南，先核基线，再逐次改坏一条登记、验证对应错误并还原，最后复核干净副本。相关表有意调整时同步审查用例。脚本若找不到原始片段会明确失败，不能把用例失效算作成功拦截。

## 5　新进场模型应独立回答的五个问题

~~~powershell
python -B -X utf8 audit/coverage.py --source S065
python -B -X utf8 audit/coverage.py --task P05-2D
python -B -X utf8 delivery/check.py --task P03-NOCAD --requirement R25 --page UI048
python -B -X utf8 delivery/check.py --task P05-2D --requirement R14 --route D15 --page UI066
python -B -X utf8 delivery/check.py --task P08-SPC --requirement R34 --page UI094
python -B -X utf8 delivery/check.py --task U01-2D --requirement R40 --page UI060
python -B -X utf8 delivery/check.py --task G2 --requirement R43 --page UI150
python -B -X utf8 delivery/schedule.py --workers 4 --hold KH K3 KM KX
python -B -X utf8 delivery/schedule.py --self-test --ready
python -B -X utf8 performance/analyze.py --self-test
python -B -X utf8 audit/boundary-tests.py
~~~

|试领|执行者必须能说清楚|拒收情况|
|---|---|---|
|无 CAD 首件|P03-NOCAD 和 P03-A 共用编译器。以非对称件和重复位号复核角度、子板和批量例外|从外观猜料号，或在未知件待办未清时声称全覆盖|
|有坏板标记|V04-B 供观察，P05-2D 将标记映射到物理子板。受检面和跳过范围分开。全排除隔离|上下同一子板剩下一面照常判合格，或临时再跑第二个标记方法|
|离线质量|P08-SPC 验变样本量和零分母。断线重试按业务键和顺序对账，乱序不越过缺口|把重传当第二块板，或因缺训练模型停止站内控制图|
|工单分派|冻结 KH K3 KM KX 后，53 张仍可按依赖先后安排，含 G1 和 U01-2D。新台账当前只有 BASE 可候选。真实执行须另核资质、占用和分派|把 53 张一起开工，或让 G3 与 U01-B 同时占同一台设备|
|运动至判定|按 [R43 的试验约定](../performance/README.md)核 A 组行程与负载、P95、尾部、缺项和质量。B、C 和整板分列|只报算子平均、前端刷新或内存微基准，未完成和超时被从总请求数中删去|

一旦任务边、资源或台账变化，重新计算上述结果。需求反查用于找工作边界，执行依赖只取 tasks.csv 的 after。
