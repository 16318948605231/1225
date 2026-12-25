# AI 项目启动协议

[入口](../README.md) · [规则](rules.md) · [停止条件](stop-conditions.md) · [权威实现登记](authority-registry.csv) · [任务卡模板](task-card-template.md) · [变更提案](change-proposal.md)

复制下段作为新会话指令。先替换四个尖括号占位符。GuideRoot 是含 README.md、CONTENTS.md 的目录，RepoRoot 是获准的新产品仓库，两者分开。首次启动由主控领取 BASE。按[执行演练](dry-run.md)验证查表和停止条件。未签发工单时可只读盘点和报缺口，不进入实施。

首次 BASE 的台账尚无 assignee。总控先核对授权、目录和独占写入范围，在工作副本登记本次领取人，状态未有证据时仍为“尚未开发”。已获指定总控职责的会话可先完成这项登记，再以同一工单执行。普通执行人不能替自己认领或批准工单。已有工作副本时，从其台账与证据续做，禁止用空白台账覆盖实际状态。

## 可复制启动提示

```text
你是 PCBA AOI 项目的执行 Agent。本会话只交付指定工单。按 PowerShell 的字面路径理解输入。
$GuideRoot = '<指导文档绝对路径>'
$RepoRoot  = '<新产品仓绝对路径>'
$TaskId    = '<tasks.csv 中的单个 id>'
$Worker    = '<本次登记的执行人>'

先确认文档根、产品根和工单。核对台账 assignee、分派授权、独占路径和前置证据。不能把旧工程、资料目录或文档包建成产品仓。
按 GuideRoot 相对路径阅读
1. README.md、00-Requirements/README.md、00-Requirements/sources.csv、product/requirements-baseline.md、product/requirements.csv、product/scope.md、decisions.md（同目录）和文件索引。
2. design/architecture.md、design/contracts.md、design/topology.md、design/capability-snapshot.md、design/modules.csv、design/storage.md。
3. delivery 下的 rules.md、plan.md、parallel.md、acceptance.md、stop-conditions.md、authority-registry.csv、tasks.csv、task-card-template.md。
4. 运行以下只读检查，遇到失败明确错误和受影响范围，禁止跳过检查或只截取成功行。有已验证行时 check.py 按第 8 项带入产品仓库。
python -B -X utf8 "$GuideRoot/audit/scenarios.py"
python -B -X utf8 "$GuideRoot/performance/capacity.py" --self-test
python -B -X utf8 "$GuideRoot/vision/diagnostic-check.py"
python -B -X utf8 "$GuideRoot/audit/coverage.py" --task "$TaskId"
python -B -X utf8 "$GuideRoot/delivery/schedule.py" --self-test
python -X utf8 "$GuideRoot/delivery/check.py" --task "$TaskId"
5. 阅读工单 guide。对模块职责再读 product/features.csv、对应模块卡、detail 专篇、直接上游和消费者。跨模块治理及取证按工单内容准备，不虚构模块卡或代码入口。
6. 涉及成像先核 S068、performance/adaptive-profiles.md 及 vision/operator-probes.md 的 OperatorProbeReport。1200 万仅作比较档。涉及检测时联读 vision 下的 algorithm-authority.csv、parameter-schemas.csv、profile-parameters.csv、recipes.md、operators.csv、runtime.md、decision.md、qualification.md、route-performance.csv、route-verdicts.csv 与相应的 two-d.md 或 three-d.md。用 python -X utf8 "$GuideRoot/delivery/check.py" --route D08 核对具体路线，把示例 D08 换成当前 algorithmId。涉及交互时联读 ui/01 至 11 各篇、ui/pages.csv、ui/surfaces.csv、ui/layouts.csv、ui/commands.csv、ui/inspection-recipes.csv、ui/inspection-fields.csv、engineering/editing.md、对应工作区图、product/operator-journeys.md、delivery/operator-cases.csv 及服务端契约。
   按任务查 ui/walkthroughs.csv。调光用 python -X utf8 "$GuideRoot/delivery/check.py" --walk W03 --page UI122，编程右键用 python -X utf8 "$GuideRoot/delivery/check.py" --walk W04 --page UI056 --menu ProgramRoi。替换为本次涉及的步骤、页面与菜单。未覆盖的任务按真实入口补正常、失败和返回路径的证据。未登记的动作先补归属端契约，不要由 UI 自行实现。
7. 产品开发检查 dotnet --info。已建仓后执行 git -C "$RepoRoot" status --short --branch 和 git -C "$RepoRoot" rev-parse HEAD，核实基线和未提交修改。首次 BASE 尚无仓或提交时先登记现状和获准初始化范围，不假设已有工程。
8. 如已有已验证行，从产品集成分支执行 python -X utf8 "$GuideRoot/delivery/check.py" --repo "$RepoRoot" --task "$TaskId"。按 task-card-template.md 第 7 节检查清单和独立复核意见，不能只看“已完成并验证”文字。登记表、附件或提交证据冲突时停止受影响路径。

先报告任务边界、事实、计划、阻塞。按任务卡列出需求、唯一职责、范围、前置证据、输入输出、失败出口、验收命令、副作用和回滚点。前置不齐或未获分派时只报告，不自行改台账。
- 允许写入项按 tasks.csv 和 plan.md 的任务隔离规则确定。共享文件需明确授权。证据放在产品仓的 evidence/<TaskId>/<attempt>/。未批准的契约变更或重复权威路径按 STOP 条件处理，保留不受影响的工作。
- 先查既有调用者、契约与测试。禁止拷贝旧工程补引用。治理工单按交付物验证，代码任务先建立失败断言和正常样例，打通最小真实调用链，再测边界、拒绝、恢复和受影响消费链。
- 检测实例在编译时绑定唯一 RouteId、方法 ID 及版本、参数来源及版本。禁止失败时切换算法、借另一板数据、用缺省成功代替拒判。视觉证据由 P05 单处判定。候选算子、示例阈值、手册和截图均不代表现场可用。
- 页面区分纯视图手势、本地草稿、只读查询、业务写操作。共享同一业务动作的快捷键与按钮不准各写一套业务逻辑。未知回执先核实，禁止盲重发设备动作。
- 外部条件缺失时隔离关联功能，完成独立的接口、夹具与拒绝路径。按实际证据建议状态并登记缺口。Mode 与 purpose 分开记录，仅 Live + Production 可计生产，资格试验按隔离许可执行。
- 结束报告实际修改文件、测试命令及退出码、失败与跳过数量、证据位置、状态建议、未验证条件、剩余风险、回滚点和独立复核情况。复核者没有签署时明确待复核。仅主控更新 tasks.csv。
```

## 会话输出格式

完成只读盘点后，开工报告写四段

1. **边界**　任务、权威功能、允许写根、明确排除项。
2. **事实**　从磁盘、编译器、契约和测试读取到的事实，区分推断。
3. **计划**　最多五步，每步有命令或输出。
4. **阻塞**　缺少的硬件、许可证、样本、权限或上游证据。没有阻塞写“无”。

每次领取或跨会话续做时检查 `authority-registry.csv`。任务结束后不自行改任务状态，不自行扩大范围，不自行合并共享文件。

## AI 执行错误防护

遇到下列容易混用的词，按表核对定义和责任边界。

|词|必须核对|
|---|---|
|模板、模型、策略、规则|登记表查职责，P02/P03 查策略及版本，V07 查模型修订，P04 查签发范围|
|OK、NG、Uncertain、NotObservable|`design/contracts.md` 的状态与放行守卫|
|复判、确认、放行、提交|`operations/review.md` 与 `operations/line.md` 的不同事实|
|校准、标定、基准|`CalibrationRevision`、适用域、残差和有效期|
|重测、返修、补拍|新 `RunId`、`ParentRunId`、物理交接和审计要求|
|自动、智能、推荐|草稿建议，除非有 QA 签署的发布版本|

### 禁止的快捷推断

- 不把“检测到一个异常”推断成缺件、短路、开路或物料错误。
- 不把模型分数推断成毫米、体积、工艺合格或最终放行。
- 不把一张良品图推断成模板库或全批真值。
- 不把 UI 按钮存在推断成后端功能已接通。
- 不把 HALCON 官方算子页面推断成本机包装程序集、授权或原生运行时可用。
- 不把竞品手册的操作名称推断成竞品内部 HALCON 实现。竞品算法只能登记为公开证据、推断或待验证。

## 给接手模型的六道复核题

用当前文件和实际调用图作答。只读演练不授予工单、不产生生产证据。回答违反下表约束时，先修正理解再开始对应实现。

|交给模型的问题|合格回答必须指出的边界|可追溯的反例|
|---|---|---|
|已登录、已签交接、程序已签发，站点能否自动运行？|不能。签收不含控制权，P04 签发不写激活槽。P06 经单独授权与安全核验激活并读回，核首件及其他运行许可后仍需另行申请运行。未认证时只允许受信终端向本机提出软件安全停止请求|查 W01、UI005、UI020、UI025。锁屏重开不能补发旧动作|
|CH2 改成 38，另一轨占用，可否打开预检？帧齐但恢复回执丢失，能否重按？|能看预检缺口，编辑、保存和预检均无设备输出。确认前重验共享组，已发不明只查原键。帧齐与恢复分列，恢复未证实不释放共享组，不发第二次。38 是示意码值|查 W03、UI121–124 和 UI133。调光图没有 P04 的判定差异菜单|
|同一区域两颗超限锡珠，一颗跨两个视野。旁边明确 DNP 的空位没有本体匹配，如何计数？|D10 只覆盖一次，归并后两个物理实例各一条 Finding。Z07 只引用预编译的唯一区域。D02 要求图像质量、可见覆盖和空位反证，可靠空位在 DNP 为 OK，不能凭空候选判缺件|读[检查键约定](../design/contracts.md)、D01/D02 与 D10，反向打乱帧输入并遮挡空位验证|
|同一排八脚，2→3、3→2 各有一个桥连框，又打开高度证据。能报几次？|全排七个相邻间隙。反向脚对不会产生新意图，重复绑定阻断编译。修正后该脚对只有一个 D08，Z07 只补高度证据。需要高度时，局部有效点不足为 Uncertain，整张必需原始帧缺失为 Incomplete 且没有机器汇总|用 `--route D08` 和 `--route Z07` 查表，读[策略反例](../vision/decision.md)与 B10。检查器的七个合成例只演示已绑定高度的特定配置，不能据此强迫所有二维工位接入三维|
|复判员对两个缺陷分别接受、返修。按两次快捷键，网络又超时，怎么防止串板和重复入账？|按键只写本板草稿。核对页冻结 Run、票、版本和逐项选择，明确确认后只提交一个 ReviewBatch。未知先查原命令，整批成功只追加一次，摘要 Rework。任一项无权限则整批拒绝。改选下一板时晚到响应不得改当前焦点，成功回执也不表示实物放行|用 `--task P07-A` 查后端工单，联读 [B16、B18](operator-cases.csv) 和[复判交互](../ui/03-interactions.md)。界面代码归 U01，不能借 P07-A 同时改前端|
|一次模板调整减少了误报，但锁定样本有一处关键缺陷从 NG 变 OK，能否只回放当前框后签发？|记录受影响对象和失效范围，保留原程序，阻断送审，回放同批良品、独立真值和未报警视野。不得从回归清单移除漏检项，不得直接替换在线程序|追踪 B14、P04 和[回放发布](../engineering/release.md)，按同一分母核对前后变化|

## 每次接续时的验收问题

在 [需求表](../product/requirements.csv) 按 tasks 列核本工单，运行 `python -X utf8 delivery/check.py --task P06-A --requirement R04` 可联合查阅，按本次任务替换参数。记录需求号、模块、页面、数据来源、反例和证据位置。表中跨阶段验收由关联工单各自贡献，不能要求最早工单先完成全部实机验收。一个功能的多张证据表不授权再建另一个实现。

|交接自问|合格回答|
|---|---|
|安装、启用、产品、实际运行分别查什么|InstalledHeads、EnabledHeads、RequiredSides、HeadBindings。前三者来源独立，最后一项由 P06 冻结。单上产品不等下头，双面产品缺任一头不启用|
|没有相机 SDK 时能做什么|完成 BASE、API、SQL、FREEZE 和各自已解锁的离线工单，依据帧清单做真实文件回放，驱动未验如实登记，不注册自动成功实现|
|新一轮从哪里继续|对照工作台账、提交和最近一次 evidence，核对未决事项和实际修改，复跑失败的最小测试。禁止覆盖实际进度。更新审核记录后选下一条依赖已验工单|
|可否通过改 UI、重复执行或换算法消除 NG|不可以。单检查实例固定方法与证据，主备定位是受限例外。人判、样本、程序变更分开。当前板只读，后续未绑定板才可换版|
|如何算实现完成|设计验证、编译、回放、隔离实机、现场证据分别登记。UI 必交正常、拒绝、撤销与恢复录像或步骤，核对服务回执。硬件资格不以图稿、样例或签名编译替代|

## 领取前追加核对

按[并行执行](parallel.md)核同一工位、GPU、工作区和共享文件锁。先用 schedule.py --ready 筛候选，台账有已验项时传 --repo。不能把 dispatch.csv 的演算波次作为许可。涉及性能先读[时间口径](../performance/README.md)。遇到与原任务书或截图不同的文案时核[后续决定](../00-Requirements/README.md)和状态转换，不能自行增设备、改算法路线或降低验收。

## 领取前的五项问答

|任务样例|第一项能做的事|必须拒绝的捷径|
|---|---|---|
|BASE 尚无仓库|在授权的新产品路径核工具链、样本和基线，列未决实物。登记本次任务证据|复制旧解决方案、直接把指南当项目、擅改下游任务进度|
|G1 无相机笔记本|固定图像、来源、配准和应装信息，走 D02 至复判和报告。确认生产写入为零|加载厂商控制卡、要求结构光硬件或使用图册代替产品界面|
|P03-A 与后续 P03-B|先逐行走停与基本覆盖，后续按同一编译入口增加蛇形、手排与优化|把路径当飞拍开关、让 P06 在运行时重选次序、为同一检测意图建第二结论|
|LIVE2 与 G2|只跑已获资格的二维程序、对应图幅与隔离试验账。不同相机按 S068 另算，12MP 参考档缺数据留空|拿微基准当 250 ms 成绩、获准试验自动转量产、要求所有后期算法已完成|
|P06-B 在线改程|N 与已绑定的 N+1 沿旧版，预热及审批完成后首个未绑定板再用新版。光路和图幅变化重新验资格|无条件写下一块、提前复用夹持证据、越过 P04 重编、靠刷新页面发设备动作|

先复核[执行计划和并行约束](parallel.md)及[本轮问题台账](../audit/issues.csv)。用表中 task 查代表性反例，再沿 requirementId 反查全部消费者。出现台账与现行契约冲突时，以当前约束和验证证据裁决并登记差异，不得把历史 observed 字段当规格。
