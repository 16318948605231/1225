# 阅读顺序与文件用途

本目录共 225 个文件。首次开发从 [README](README.md) 开始，按[启动协议](delivery/grok-start.md)确认当前任务，再查对应模块、专篇、界面与验收。下表是查阅顺序，开发顺序以工单 after 为准。查看设计可直接打开[离线图册](ui/browse.html)或[编辑演练](ui/rehearse.html)。

## 从目标到工单

|序号|文件|用途|
|---|---|---|
|1|[README.md](README.md)|唯一入口。先核目标、状态、必读项和首个任务|
|2|[CONTENTS.md](CONTENTS.md)|完整文件树和本阅读路径|
|3|[00-Requirements/README.md](00-Requirements/README.md)|最终需求、决策与四条从操作到验收的核对路径|
|4|[00-Requirements/brief.md](00-Requirements/brief.md)|原始任务书全文，历史要求的适用范围按当前基线核对|
|5|[00-Requirements/sources.csv](00-Requirements/sources.csv)|任务书行段和历次确认内容，68 个来源到验收编号|
|6|[product/requirements-baseline.md](product/requirements-baseline.md)|用户确认的范围及选型边界，先读|
|7|[product/requirements.csv](product/requirements.csv)|R01–R48 的实施工单、界面、指导文档及验收条件|
|8|[product/scope.md](product/scope.md)|按角色和工序查 SP01–SP19 的能力范围、不可接受结果和责任|
|9|[product/decisions.md](product/decisions.md)|DEC01–08 待确认条件、影响和解锁证据|
|10|[delivery/grok-start.md](delivery/grok-start.md)|AI 可复制启动提示、路径检查和首份开工报告|
|11|[delivery/dry-run.md](delivery/dry-run.md)|按 BASE 与 P03-A 模拟领取、核前置、查检查键与权限，用异常问题核对执行边界|
|12|[delivery/audit.md](delivery/audit.md)|本次独立审阅中的问题、修订、复验与证据限制|

## 资料依据和操作对照

|序号|文件|用途|
|---|---|---|
|13|[product/benchmark.md](product/benchmark.md)|德中、德智、伍洲手册的版本及 21 组操作证据，国际产品和比较实验|
|14|[product/workflow-comparison.md](product/workflow-comparison.md)|手册操作的逐项对照，含右键范围、快速建程和未来岗位效率试验|
|15|[product/operation-cost.csv](product/operation-cost.csv)|B01–B21 操作成本的公平起点、目标、质量闸门和待测记录|
|16|[delivery/operator-cases.csv](delivery/operator-cases.csv)|按 B01–B21 回溯手册操作的准备、步骤、预期、负例及工单|
|17|[engineering/legacy.md](engineering/legacy.md)|两旧项目的源代码、实验、复用条件及不能直接迁移的部分|

## 竞品材料复查

|序号|文件|用途|
|---|---|---|
|18|[product/manual-coverage.csv](product/manual-coverage.csv)|手册页段及来源与本产品操作映射|
|19|[product/operator-journeys.md](product/operator-journeys.md)|竞品工作流与新产品岗位操作的实际对照|

## 架构与契约

|序号|文件|用途|
|---|---|---|
|20|[design/architecture.md](design/architecture.md)|进程、独立项目、允许依赖、技术取舍和组合根|
|21|[design/contracts.md](design/contracts.md)|跨域对象、命令、状态、失败语义和单位坐标|
|22|[design/topology.md](design/topology.md)|单上、双面、单板绑定与故障矩阵|
|23|[design/modules.csv](design/modules.csv)|28 个项目的直接引用上限和公开入口。guide/detail 相对 design/|
|24|[product/features.csv](product/features.csv)|从需求查到模块、反例、任务和阅读入口，路径相对指南根目录|
|25|[delivery/authority-registry.csv](delivery/authority-registry.csv)|职责、端口、合同所有者、禁止替代路径和测试范围|
|26|[design/storage.md](design/storage.md)|存储、事务顺序、崩溃恢复、容量与后续迁移|
|27|[design/station.sql](design/station.sql)|可在空白 SQLite 内执行的首版约束样例，禁止直接迁生产库|
|28|[design/cases.json](design/cases.json)|12 个运行判定、6 个复判摘要、4 个顺序提交、16 个机型和回执预期|

## 研发与验证

|序号|文件|用途|
|---|---|---|
|29|[delivery/rules.md](delivery/rules.md)|Agent 开发约束、执行模板、自检与代码审查|
|30|[delivery/plan.md](delivery/plan.md)|里程碑、分工、任务锁和进度管理|
|31|[delivery/tasks.csv](delivery/tasks.csv)|唯一任务状态表，按 after 列查前置，guide 相对指南根目录，writeRoot 相对未来产品仓|
|32|[delivery/parallel.md](delivery/parallel.md)|每阶段可并行操作、冲突、合入、故障和回退处理|
|33|[delivery/dispatch.csv](delivery/dispatch.csv)|四个执行席、逐单写根与独占资源、合并顺序和验收|
|34|[delivery/schedule.py](delivery/schedule.py)|按人数、资源冲突、台账及受阻前置计算候选顺序|
|35|[delivery/task-card-template.md](delivery/task-card-template.md)|按工单准备边界、输入输出、失败不变量、命令、证据与回退点|
|36|[delivery/stop-conditions.md](delivery/stop-conditions.md)|15 条停止条件、受影响范围和解锁证据|
|37|[delivery/change-proposal.md](delivery/change-proposal.md)|契约冲突与职责变更的提案、审批及恢复顺序|
|38|[delivery/acceptance.md](delivery/acceptance.md)|必检反例、量化口径、现场验证和证据清单|
|39|[delivery/check.py](delivery/check.py)|检查契约、范围、任务、界面、证据、内存 SQL 和合成反例，可按工单、需求、路线、通用参数及页面查询|
|40|[delivery/regression.py](delivery/regression.py)|在系统临时目录模拟错误修改，验证检查器按对应原因拒绝|
|41|[delivery/fixtures.md](delivery/fixtures.md)|合成图生成、真值隔离和样本用法|
|42|[delivery/fixtures.py](delivery/fixtures.py)|标准库生成器与自检入口|

## 工艺、建程和生产

|序号|文件|用途|
|---|---|---|
|43|[engineering/import.md](engineering/import.md)|制造资料语义、归一化、冲突及格式测试向量|
|44|[engineering/authoring.md](engineering/authoring.md)|元件库、自动与人工建程、窗口生成和增量编辑|
|45|[engineering/editing.md](engineering/editing.md)|检查项增删改、引用、试算、撤销与保存的单一事务规则|
|46|[engineering/release.md](engineering/release.md)|脱机项目、验证报告、签署、激活及回退|
|47|[operations/line.md](operations/line.md)|工单和实体、设备、调度、断电恢复、MES 与 ERP|
|48|[operations/review.md](operations/review.md)|在线认领、混合处置、离线包、仲裁和返修|
|49|[operations/quality.md](operations/quality.md)|统计分母、手算回归、SPC、逃逸和改善|
|50|[operations/service.md](operations/service.md)|权限、日志、安装升级、诊断和备份恢复|
|51|[ai/lifecycle.md](ai/lifecycle.md)|数据集、真值、训练、模型绑定、漂移及回滚|

## 视觉执行与参数

|序号|文件|用途|
|---|---|---|
|52|[vision/runtime.md](vision/runtime.md)|V03 运行时和资源管理，核 HALCON 与包装程序集|
|53|[vision/operators.csv](vision/operators.csv)|118 项托管签名、模块与官方链接，useIn 相对 vision/，原生探针另验|
|54|[vision/algorithm-authority.csv](vision/algorithm-authority.csv)|26 项单一路线、测量和判定分工、候选算子及失败出口|
|55|[vision/decision.md](vision/decision.md)|规则 DAG、融合优先级、参数继承、搜索与回归|
|56|[vision/parameter-schemas.csv](vision/parameter-schemas.csv)|按 algorithmId 与 parameterId 索引的参数意义、试验域及失效动作|
|57|[vision/profile-parameters.csv](vision/profile-parameters.csv)|31 条采集、图像运算、定位与投影参数|
|58|[vision/geometry.md](vision/geometry.md)|取像、帧槽、相机标定、配准拼接和误差|
|59|[vision/recipes.md](vision/recipes.md)|取像、预处理、检测方法及学习边界|
|60|[vision/qualification.md](vision/qualification.md)|单节点、组合、视野及整板的精度与耗时验收|
|61|[vision/route-performance.csv](vision/route-performance.csv)|26 路线逐项负载、可并行区、复用限制和反例|
|62|[vision/two-d.md](vision/two-d.md)|T1–T6 参数与 D01–D18 二维策略卡|
|63|[vision/three-d.md](vision/three-d.md)|成像分支、重建、Z01–Z08、可见量值与计量|
|64|[vision/field-diagnostics.md](vision/field-diagnostics.md)|26 条算法路线的工程师首看、调试顺序、失败出口和唯一判定|
|65|[vision/diagnostic-check.py](vision/diagnostic-check.py)|算法判读的静态与数学反例检查|

## 界面、命令与操作

|序号|文件|用途|
|---|---|---|
|66|[ui/browse.html](ui/browse.html)|图稿、工作区、菜单、算法和参数的离线搜索，按岗位逐步查阅并试开右键说明|
|67|[ui/rehearse.html](ui/rehearse.html)|无需联网的位号 R32 有无检查编辑练习。查重、解除依赖、保存和撤销均在内存|
|68|[ui/01-system.md](ui/01-system.md)|WPF 和 DevExpress 设计系统及可视组件边界|
|69|[ui/02-workspaces.md](ui/02-workspaces.md)|工作区、角色、页面命令及图稿解读|
|70|[ui/03-interactions.md](ui/03-interactions.md)|V9 增补连续增改、代次、上下文和 HTML/WPF 边界|
|71|[ui/04-usability-gates.md](ui/04-usability-gates.md)|页面动作分类、服务回执、异常恢复与可用性门禁|
|72|[ui/05-inspection-editor.md](ui/05-inspection-editor.md)|26 项检测的配置、证据阅读和误判排查|
|73|[ui/06-station-setup.md](ui/06-station-setup.md)|身份核验、接班、硬件绑定、光源调试、安全试采和掉电恢复|
|74|[ui/07-context-menus.md](ui/07-context-menus.md)|各视口、选区、树、报表和报警的右键命中、菜单、键盘及失效行为|
|75|[ui/08-navigation.md](ui/08-navigation.md)|查页面类型、岗位可达性、跨区入口、弹窗关闭和返回规则|
|76|[ui/09-station-flows.md](ui/09-station-flows.md)|从自检、面别配置到试算和切换程序的操作规格|
|77|[ui/10-forms.md](ui/10-forms.md)|按页面核容器、焦点、组序、分辨率与岗位验收|
|78|[ui/11-visual-review.md](ui/11-visual-review.md)|21 幅图稿逐图观察点和拒绝条件|
|79|[ui/pages.csv](ui/pages.csv)|182 个页面、页签、菜单、抽屉与对话框等位置的入口、前置、动作、失败和测试|
|80|[ui/surfaces.csv](ui/surfaces.csv)|182 个位置的对象、布局、组序、控件、操作与关闭规则|
|81|[ui/layouts.csv](ui/layouts.csv)|41 个主页面的上下文、布局分区、初始焦点及窄屏处理|
|82|[ui/commands.csv](ui/commands.csv)|90 条命令在 37 种上下文中的作用、键位、条件、反馈、等价入口及责任模块|
|83|[ui/inspection-recipes.csv](ui/inspection-recipes.csv)|26 条路线的操作、取证、调节、误报漏报、耗时、复用和移除影响|
|84|[ui/inspection-fields.csv](ui/inspection-fields.csv)|101 个检测参数与 31 个通用参数对应的控件、可见条件、步长及反馈|
|85|[ui/walkthroughs.csv](ui/walkthroughs.csv)|六个岗位的 28 个场景、187 个关键步骤，附异常、预期及取证|
|86|[ui/icons/manifest.csv](ui/icons/manifest.csv)|已登记菜单和按钮的图标、命令、状态与短名|
|87|[Languages/zh-CN.json](Languages/zh-CN.json)|本地化资源，按命令键与消息键查短文案和占位符|
|88|[Languages/zh-TW.json](Languages/zh-TW.json)|本地化资源，按命令键与消息键查短文案和占位符|
|89|[Languages/en-US.json](Languages/en-US.json)|本地化资源，按命令键与消息键查短文案和占位符|
|90|[delivery/refresh-ui.py](delivery/refresh-ui.py)|从页面、命令、菜单及检测表更新离线图册，仅在调整文档后运行|

## 按需读取的模块卡，实际顺序取工单依赖

|序号|文件|用途|
|---|---|---|
|91|[design/modules/I01.md](design/modules/I01.md)|身份、授权与审计。由 Infra.Access 负责，查接口、实现路径、反例和任务前置|
|92|[design/modules/I02.md](design/modules/I02.md)|证据对象与保留。由 Infra.Objects 负责，查接口、实现路径、反例和任务前置|
|93|[design/modules/I03.md](design/modules/I03.md)|本地事务与可靠投递。由 Infra.Journal 负责，查接口、实现路径、反例和任务前置|
|94|[design/modules/I04.md](design/modules/I04.md)|分级调度与资源预算。由 Infra.Scheduling 负责，查接口、实现路径、反例和任务前置|
|95|[design/modules/I05.md](design/modules/I05.md)|配置、制品与插件。由 Infra.Packages 负责，查接口、实现路径、反例和任务前置|
|96|[design/modules/I06.md](design/modules/I06.md)|日志、诊断、安装与恢复。由 Infra.Operations 负责，查接口、实现路径、反例和任务前置|
|97|[design/modules/V01.md](design/modules/V01.md)|采集计划、帧集与图像租约。由 Vision.Frames 负责，查接口、实现路径、反例和任务前置|
|98|[design/modules/V02.md](design/modules/V02.md)|标定、配准、拼接。由 Vision.Geometry 负责，查接口、实现路径、反例和任务前置|
|99|[design/modules/V03.md](design/modules/V03.md)|HALCON 运行、预处理与参数。由 Vision.Halcon 负责，查接口、实现路径、反例和任务前置|
|100|[design/modules/V04.md](design/modules/V04.md)|二维匹配、特征与读码。由 Vision.Features2D 负责，查接口、实现路径、反例和任务前置|
|101|[design/modules/V05.md](design/modules/V05.md)|三维重建与表面计量。由 Vision.Metrology3D 负责，查接口、实现路径、反例和任务前置|
|102|[design/modules/V06.md](design/modules/V06.md)|样本、标签与数据集。由 Vision.Datasets 负责，查接口、实现路径、反例和任务前置|
|103|[design/modules/V07.md](design/modules/V07.md)|训练、注册与推理。由 Vision.Models 负责，查接口、实现路径、反例和任务前置|
|104|[design/modules/V08.md](design/modules/V08.md)|通用复核队列与离线包。由 Vision.Review 负责，查接口、实现路径、反例和任务前置|
|105|[design/modules/V09.md](design/modules/V09.md)|二维三维视口和 ROI。由 Vision.Viewport.Wpf 负责，查接口、实现路径、反例和任务前置|
|106|[design/modules/V10.md](design/modules/V10.md)|设备会话与命令回执。由 Vision.Devices 负责，查接口、实现路径、反例和任务前置|
|107|[design/modules/H01.md](design/modules/H01.md)|相机、光源及投影同步适配。由 Hardware.Imaging 负责，查接口、实现路径、反例和任务前置|
|108|[design/modules/H02.md](design/modules/H02.md)|运动卡 I/O、运动、扫码与分流。由 Hardware.Transport 负责，查接口、实现路径、反例和任务前置|
|109|[design/modules/P01.md](design/modules/P01.md)|产品、变体与制造资料。由 Pcba.Design 负责，查接口、实现路径、反例和任务前置|
|110|[design/modules/P02.md](design/modules/P02.md)|元件、缺陷字典与策略。由 Pcba.Library 负责，查接口、实现路径、反例和任务前置|
|111|[design/modules/P03.md](design/modules/P03.md)|自动建程、计划编译与参数推荐。由 Pcba.Authoring 负责，查接口、实现路径、反例和任务前置|
|112|[design/modules/P04.md](design/modules/P04.md)|回放、审批与投产版本。由 Pcba.Release 负责，查接口、实现路径、反例和任务前置|
|113|[design/modules/P05.md](design/modules/P05.md)|检查执行与融合。由 Pcba.Inspection 负责，查接口、实现路径、反例和任务前置|
|114|[design/modules/P06.md](design/modules/P06.md)|生产工单、调度与实体板路由。由 Pcba.Station 负责，查接口、实现路径、反例和任务前置|
|115|[design/modules/P07.md](design/modules/P07.md)|人判、仲裁与返修。由 Pcba.Disposition 负责，查接口、实现路径、反例和任务前置|
|116|[design/modules/P08.md](design/modules/P08.md)|追溯、统计、SPC 与改善。由 Pcba.Quality 负责，查接口、实现路径、反例和任务前置|
|117|[design/modules/P09.md](design/modules/P09.md)|MES、ERP 与工厂互联。由 Pcba.Exchange 负责，查接口、实现路径、反例和任务前置|
|118|[design/modules/U01.md](design/modules/U01.md)|应用壳和功能工作区。由 Desktop.Workbench 负责，查接口、实现路径、反例和任务前置|

## 节拍验证和本机数据

|序号|文件|用途|
|---|---|---|
|119|[performance/README.md](performance/README.md)|以本机作参考的 1200 万像素、250 ms 节拍分解和实机试验方法|
|120|[performance/analyze.py](performance/analyze.py)|重算本机探针分位数，核对单次 FOV 事件、失效和超期|
|121|[performance/benchmark.txt](performance/benchmark.txt)|本机五类数据操作的实测环境和汇总值|
|122|[performance/example.csv](performance/example.csv)|合成时序输入，只演示统计，不能作设备结论|
|123|[performance/probe/Probe.csproj](performance/probe/Probe.csproj)|机器数据通路测试用的独立 .NET 10 工程|
|124|[performance/probe/Program.cs](performance/probe/Program.cs)|复制、裁剪、三通道处理和双路并发的可复算微基准|
|125|[performance/probe/global.json](performance/probe/global.json)|指定微基准用 .NET SDK 系列|
|126|[performance/samples.csv](performance/samples.csv)|五组微基准的 1500 条逐次原始计时|

## 独立复核与测试

|序号|文件|用途|
|---|---|---|
|127|[audit/boundary-tests.py](audit/boundary-tests.py)|站端非法事实、独立补传、重试冲突和顺序水位的最小重演|
|128|[audit/coverage.py](audit/coverage.py)|按来源正查、工单反查，并核排程、图稿、路线和目录完整性|
|129|[audit/execution-review.md](audit/execution-review.md)|按每项前置阻塞、人数及共享设备交叉检验工单计划|
|130|[audit/independent.md](audit/independent.md)|给第三方审核模型的只读任务及需要尝试的反例|
|131|[audit/issues.csv](audit/issues.csv)|本轮问题台账，含来源、复现、修订、工单和残余风险|
|132|[audit/operation-crosscheck.md](audit/operation-crosscheck.md)|以岗位任务反查界面操作和参考手册的对应关系|
|133|[audit/production.md](audit/production.md)|自检到量产、复判和换板异常的跨域核查|
|134|[audit/ui-review-v9.md](audit/ui-review-v9.md)|三语紧凑编程区控件试验、渲染和现场复验方法|
|135|[audit/v9-review.md](audit/v9-review.md)|V9 两轮连续操作、算法、界面和工业交付反查报告|

## 操作情境设计图

|序号|文件|用途|
|---|---|---|
|136|[ui/views/authoring.png](ui/views/authoring.png)|快速建程与子板定位歧义|
|137|[ui/views/confirm.png](ui/views/confirm.png)|整板核对、锁定项和一次提交|
|138|[ui/views/context.png](ui/views/context.png)|程序编辑器选中引脚窗口时的右键菜单|
|139|[ui/views/dependencies.png](ui/views/dependencies.png)|检查项依赖、引用冲突、移除和方法调整|
|140|[ui/views/handoff.png](ui/views/handoff.png)|出站回执不明、对账与恢复动作|
|141|[ui/views/hardware.png](ui/views/hardware.png)|硬件设置、草稿与现场序列号冲突|
|142|[ui/views/height.png](ui/views/height.png)|三维高度与无效区|
|143|[ui/views/lighting.png](ui/views/lighting.png)|光源通道草稿、实际输出和单次试采对照|
|144|[ui/views/login.png](ui/views/login.png)|用户名、密码、记住用户名、语言及安全入口|
|145|[ui/views/maintenance.png](ui/views/maintenance.png)|设备维护与标定失效|
|146|[ui/views/models.png](ui/views/models.png)|模型评估与阻止部署|
|147|[ui/views/online.png](ui/views/online.png)|草稿、审批、下一块板和在制版对照|
|148|[ui/views/performance.png](ui/views/performance.png)|耗时诊断、分位数、缺失请求和单次时间线|
|149|[ui/views/production.png](ui/views/production.png)|运行、采集进度、队列及告警|
|150|[ui/views/program.png](ui/views/program.png)|离线程序编辑与参数联动|
|151|[ui/views/quality.png](ui/views/quality.png)|质量追溯与超控制限|
|152|[ui/views/review.png](ui/views/review.png)|复判证据和处置草稿|
|153|[ui/views/single.png](ui/views/single.png)|仅上侧生产与单栏进度|
|154|[ui/views/startup.png](ui/views/startup.png)|自检与离线服务分栏|
|155|[ui/views/topology.png](ui/views/topology.png)|检测模组、启用与绑定|
|156|[ui/views/validation.png](ui/views/validation.png)|回放验证、关键漏检拦截与签发条件|

## 命令图标

|序号|文件|用途|
|---|---|---|
|157|[ui/icons/add.svg](ui/icons/add.svg)|矢量图标，用于新增检测窗口…、添加检测项…、加入学习样本…|
|158|[ui/icons/auto.svg](ui/icons/auto.svg)|矢量图标，用于一键建程…、生成候选程序|
|159|[ui/icons/axes.svg](ui/icons/axes.svg)|矢量图标，用于设置微调步长…、调整 Z 显示倍率…|
|160|[ui/icons/camera.svg](ui/icons/camera.svg)|矢量图标，用于显示原图、申请单次试采…、相机与光源…等操作|
|161|[ui/icons/cancel.svg](ui/icons/cancel.svg)|矢量图标，用于退出几何编辑、选择拒绝、取消登录|
|162|[ui/icons/chain.svg](ui/icons/chain.svg)|矢量图标，用于跟随当前视图、恢复跟随、测试连接等操作|
|163|[ui/icons/check.svg](ui/icons/check.svg)|矢量图标，用于确认几何意图、选择接受、核对批量范围…等操作|
|164|[ui/icons/color.svg](ui/icons/color.svg)|矢量图标，用于选择通道…、设置显示色带…|
|165|[ui/icons/compare.svg](ui/icons/compare.svg)|矢量图标，用于比较选中对象、查看判定差异|
|166|[ui/icons/copy.svg](ui/icons/copy.svg)|矢量图标，用于复制到同型对象…、复制到其他子板…、派生新草稿…等操作|
|167|[ui/icons/database.svg](ui/icons/database.svg)|矢量图标，用于查看绑定库版本、加入元件库…、中心数据库状态等操作|
|168|[ui/icons/edit.svg](ui/icons/edit.svg)|矢量图标，用于编辑几何…、编辑当前值…、在线改程等操作|
|169|[ui/icons/export.svg](ui/icons/export.svg)|矢量图标，用于导出程序包、导出报表…、导出评估…|
|170|[ui/icons/eye.svg](ui/icons/eye.svg)|矢量图标，用于预览批量修改…、查看读回|
|171|[ui/icons/filter.svg](ui/icons/filter.svg)|矢量图标，用于仅看所选对象、按此值筛选|
|172|[ui/icons/fit.svg](ui/icons/fit.svg)|矢量图标，用于适应窗口、原始比例|
|173|[ui/icons/folder.svg](ui/icons/folder.svg)|矢量图标，用于打开关联证据…、导入程序包、载入图片…等操作|
|174|[ui/icons/graph.svg](ui/icons/graph.svg)|矢量图标，用于查看影响范围、查看检测依赖|
|175|[ui/icons/grid.svg](ui/icons/grid.svg)|矢量图标，用于预览板内阵列…、选择显示列…|
|176|[ui/icons/history.svg](ui/icons/history.svg)|矢量图标，用于查看原始运行、查看处置与重测链、查看审批记录|
|177|[ui/icons/info.svg](ui/icons/info.svg)|矢量图标，用于查看参数来源、查看检测依据、查看建议依据等操作|
|178|[ui/icons/inspect.svg](ui/icons/inspect.svg)|矢量图标，用于聚焦所选、局部试跑、查看原始采样点等操作|
|179|[ui/icons/language.svg](ui/icons/language.svg)|矢量图标，用于选择语言|
|180|[ui/icons/layers.svg](ui/icons/layers.svg)|矢量图标，用于切换叠加、管理可见图层…、选择命中对象…等操作|
|181|[ui/icons/light.svg](ui/icons/light.svg)|矢量图标，用于光源设置|
|182|[ui/icons/limits.svg](ui/icons/limits.svg)|矢量图标，用于查看限值来源、查看临界样本…|
|183|[ui/icons/login.svg](ui/icons/login.svg)|矢量图标，用于认领当前任务…、登录、进入登录|
|184|[ui/icons/logout.svg](ui/icons/logout.svg)|矢量图标，用于退出登录|
|185|[ui/icons/modules.svg](ui/icons/modules.svg)|矢量图标，用于检测模组|
|186|[ui/icons/next.svg](ui/icons/next.svg)|矢量图标，用于下一步、下一个|
|187|[ui/icons/offline.svg](ui/icons/offline.svg)|矢量图标，用于离线编程|
|188|[ui/icons/pause.svg](ui/icons/pause.svg)|矢量图标，用于选择暂挂、申请暂停、停用检测项…|
|189|[ui/icons/play.svg](ui/icons/play.svg)|矢量图标，用于开始检测、恢复检测、回放验证等操作|
|190|[ui/icons/prev.svg](ui/icons/prev.svg)|矢量图标，用于返回、返回生产、上一步等操作|
|191|[ui/icons/profile.svg](ui/icons/profile.svg)|矢量图标，用于绘制剖面…|
|192|[ui/icons/program.svg](ui/icons/program.svg)|矢量图标，用于打开编程|
|193|[ui/icons/publish.svg](ui/icons/publish.svg)|矢量图标，用于选择仲裁、提交审批、发布程序…等操作|
|194|[ui/icons/redo.svg](ui/icons/redo.svg)|矢量图标，用于重做草稿变更…|
|195|[ui/icons/refresh.svg](ui/icons/refresh.svg)|矢量图标，用于循环高亮、清除对象过滤、恢复默认列布局等操作|
|196|[ui/icons/remove.svg](ui/icons/remove.svg)|矢量图标，用于清除查看剖面、移除窗口…、移除检测项…|
|197|[ui/icons/review.svg](ui/icons/review.svg)|矢量图标，用于打开整板核对、查看现场核对项、申请现场对账…等操作|
|198|[ui/icons/rotate.svg](ui/icons/rotate.svg)|矢量图标，用于选择旋转锚点…|
|199|[ui/icons/save.svg](ui/icons/save.svg)|矢量图标，用于记入本板草稿、保存草稿、保存场景草稿等操作|
|200|[ui/icons/search.svg](ui/icons/search.svg)|矢量图标，用于查找附近对象…、查询出站回执、查询原命令等操作|
|201|[ui/icons/service.svg](ui/icons/service.svg)|矢量图标，用于选择返修、受限维护诊断…、诊断记录|
|202|[ui/icons/settings.svg](ui/icons/settings.svg)|矢量图标，用于系统设置、硬件设置、推理与字符模型|
|203|[ui/icons/stop.svg](ui/icons/stop.svg)|矢量图标，用于结束工单…、请求安全停止|
|204|[ui/icons/target.svg](ui/icons/target.svg)|矢量图标，用于查看像素读数、选择同料号元件…、选择各子板同位号…等操作|
|205|[ui/icons/undo.svg](ui/icons/undo.svg)|矢量图标，用于恢复继承…、撤销草稿变更…、申请回退…|
|206|[ui/icons/unlink.svg](ui/icons/unlink.svg)|矢量图标，用于解除联动、创建独立窗口…|
|207|[ui/icons/warning.svg](ui/icons/warning.svg)|矢量图标，用于查看告警详情、报警|

## 本轮复验资料

|序号|文件|用途|
|---|---|---|
|208|[audit/layout/LayoutProbe.csproj](audit/layout/LayoutProbe.csproj)|引用本机 DevExpress 的独立 .NET 10 布局试验|
|209|[audit/layout/Probe.cs](audit/layout/Probe.cs)|WPF 离屏控件树、三语样句与乱序反馈试验|
|210|[audit/layout/preview-1160-en.png](audit/layout/preview-1160-en.png)|独立 WPF 局部试验渲染，非产品界面。客户区宽 1160 DIP|
|211|[audit/layout/preview-1280-cn.png](audit/layout/preview-1280-cn.png)|独立 WPF 局部试验渲染，非产品界面。客户区宽 1280 DIP|
|212|[audit/layout/preview-1536-tw.png](audit/layout/preview-1536-tw.png)|独立 WPF 局部试验渲染，非产品界面。客户区宽 1536 DIP|
|213|[audit/layout/preview-1920-cn.png](audit/layout/preview-1920-cn.png)|独立 WPF 局部试验渲染，非产品界面。客户区宽 1920 DIP|
|214|[audit/layout/probe.txt](audit/layout/probe.txt)|12 组控件布局尺寸及调用断言输出|
|215|[audit/role-audit.csv](audit/role-audit.csv)|21 个手册场景的岗位推演、拒绝条件、处置与证据|
|216|[audit/scenarios.py](audit/scenarios.py)|操作、换板、定位、路径、派工、回执和台账反例|
|217|[audit/v9-issue-register.md](audit/v9-issue-register.md)|两轮去重、风险分级和复核方式|
|218|[delivery/ai-handoff.md](delivery/ai-handoff.md)|新 AI 接手、完整审核方向和 Markdown 书面交付要求|
|219|[design/capability-snapshot.md](design/capability-snapshot.md)|逐头实读图幅、光路、投影、换机与重验边界|
|220|[performance/adaptive-profiles.md](performance/adaptive-profiles.md)|按相机实际布局重算带宽、内存和时间范围|
|221|[performance/camera-cases.json](performance/camera-cases.json)|单头、奇宽打包、混合头及大尺寸多帧算例|
|222|[performance/capacity.py](performance/capacity.py)|实际布局的纯算术预算示例与反例自测|
|223|[vision/fixtures/mark-point-pair.json](vision/fixtures/mark-point-pair.json)|两点刚体的规范样本、边界变体和拒绝条件|
|224|[vision/operator-probes.md](vision/operator-probes.md)|目标原生算子试验和投产前的禁止条件|
|225|[vision/route-verdicts.csv](vision/route-verdicts.csv)|26 条检测路线和 78 组可复算的证据与预期|

## 文件树

```text
PCBA-AOI-Engineering-Guide-V9/
├── 00-Requirements/
│   ├── brief.md
│   ├── README.md
│   └── sources.csv
├── ai/
│   └── lifecycle.md
├── audit/
│   ├── layout/
│   │   ├── LayoutProbe.csproj
│   │   ├── preview-1160-en.png
│   │   ├── preview-1280-cn.png
│   │   ├── preview-1536-tw.png
│   │   ├── preview-1920-cn.png
│   │   ├── Probe.cs
│   │   └── probe.txt
│   ├── boundary-tests.py
│   ├── coverage.py
│   ├── execution-review.md
│   ├── independent.md
│   ├── issues.csv
│   ├── operation-crosscheck.md
│   ├── production.md
│   ├── role-audit.csv
│   ├── scenarios.py
│   ├── ui-review-v9.md
│   ├── v9-issue-register.md
│   └── v9-review.md
├── delivery/
│   ├── acceptance.md
│   ├── ai-handoff.md
│   ├── audit.md
│   ├── authority-registry.csv
│   ├── change-proposal.md
│   ├── check.py
│   ├── dispatch.csv
│   ├── dry-run.md
│   ├── fixtures.md
│   ├── fixtures.py
│   ├── grok-start.md
│   ├── operator-cases.csv
│   ├── parallel.md
│   ├── plan.md
│   ├── refresh-ui.py
│   ├── regression.py
│   ├── rules.md
│   ├── schedule.py
│   ├── stop-conditions.md
│   ├── task-card-template.md
│   └── tasks.csv
├── design/
│   ├── modules/
│   │   ├── H01.md
│   │   ├── H02.md
│   │   ├── I01.md
│   │   ├── I02.md
│   │   ├── I03.md
│   │   ├── I04.md
│   │   ├── I05.md
│   │   ├── I06.md
│   │   ├── P01.md
│   │   ├── P02.md
│   │   ├── P03.md
│   │   ├── P04.md
│   │   ├── P05.md
│   │   ├── P06.md
│   │   ├── P07.md
│   │   ├── P08.md
│   │   ├── P09.md
│   │   ├── U01.md
│   │   ├── V01.md
│   │   ├── V02.md
│   │   ├── V03.md
│   │   ├── V04.md
│   │   ├── V05.md
│   │   ├── V06.md
│   │   ├── V07.md
│   │   ├── V08.md
│   │   ├── V09.md
│   │   └── V10.md
│   ├── architecture.md
│   ├── capability-snapshot.md
│   ├── cases.json
│   ├── contracts.md
│   ├── modules.csv
│   ├── station.sql
│   ├── storage.md
│   └── topology.md
├── engineering/
│   ├── authoring.md
│   ├── editing.md
│   ├── import.md
│   ├── legacy.md
│   └── release.md
├── Languages/
│   ├── en-US.json
│   ├── zh-CN.json
│   └── zh-TW.json
├── operations/
│   ├── line.md
│   ├── quality.md
│   ├── review.md
│   └── service.md
├── performance/
│   ├── probe/
│   │   ├── global.json
│   │   ├── Probe.csproj
│   │   └── Program.cs
│   ├── adaptive-profiles.md
│   ├── analyze.py
│   ├── benchmark.txt
│   ├── camera-cases.json
│   ├── capacity.py
│   ├── example.csv
│   ├── README.md
│   └── samples.csv
├── product/
│   ├── benchmark.md
│   ├── decisions.md
│   ├── features.csv
│   ├── manual-coverage.csv
│   ├── operation-cost.csv
│   ├── operator-journeys.md
│   ├── requirements-baseline.md
│   ├── requirements.csv
│   ├── scope.md
│   └── workflow-comparison.md
├── ui/
│   ├── icons/
│   │   ├── add.svg
│   │   ├── auto.svg
│   │   ├── axes.svg
│   │   ├── camera.svg
│   │   ├── cancel.svg
│   │   ├── chain.svg
│   │   ├── check.svg
│   │   ├── color.svg
│   │   ├── compare.svg
│   │   ├── copy.svg
│   │   ├── database.svg
│   │   ├── edit.svg
│   │   ├── export.svg
│   │   ├── eye.svg
│   │   ├── filter.svg
│   │   ├── fit.svg
│   │   ├── folder.svg
│   │   ├── graph.svg
│   │   ├── grid.svg
│   │   ├── history.svg
│   │   ├── info.svg
│   │   ├── inspect.svg
│   │   ├── language.svg
│   │   ├── layers.svg
│   │   ├── light.svg
│   │   ├── limits.svg
│   │   ├── login.svg
│   │   ├── logout.svg
│   │   ├── manifest.csv
│   │   ├── modules.svg
│   │   ├── next.svg
│   │   ├── offline.svg
│   │   ├── pause.svg
│   │   ├── play.svg
│   │   ├── prev.svg
│   │   ├── profile.svg
│   │   ├── program.svg
│   │   ├── publish.svg
│   │   ├── redo.svg
│   │   ├── refresh.svg
│   │   ├── remove.svg
│   │   ├── review.svg
│   │   ├── rotate.svg
│   │   ├── save.svg
│   │   ├── search.svg
│   │   ├── service.svg
│   │   ├── settings.svg
│   │   ├── stop.svg
│   │   ├── target.svg
│   │   ├── undo.svg
│   │   ├── unlink.svg
│   │   └── warning.svg
│   ├── views/
│   │   ├── authoring.png
│   │   ├── confirm.png
│   │   ├── context.png
│   │   ├── dependencies.png
│   │   ├── handoff.png
│   │   ├── hardware.png
│   │   ├── height.png
│   │   ├── lighting.png
│   │   ├── login.png
│   │   ├── maintenance.png
│   │   ├── models.png
│   │   ├── online.png
│   │   ├── performance.png
│   │   ├── production.png
│   │   ├── program.png
│   │   ├── quality.png
│   │   ├── review.png
│   │   ├── single.png
│   │   ├── startup.png
│   │   ├── topology.png
│   │   └── validation.png
│   ├── 01-system.md
│   ├── 02-workspaces.md
│   ├── 03-interactions.md
│   ├── 04-usability-gates.md
│   ├── 05-inspection-editor.md
│   ├── 06-station-setup.md
│   ├── 07-context-menus.md
│   ├── 08-navigation.md
│   ├── 09-station-flows.md
│   ├── 10-forms.md
│   ├── 11-visual-review.md
│   ├── browse.html
│   ├── commands.csv
│   ├── inspection-fields.csv
│   ├── inspection-recipes.csv
│   ├── layouts.csv
│   ├── pages.csv
│   ├── rehearse.html
│   ├── surfaces.csv
│   └── walkthroughs.csv
├── vision/
│   ├── fixtures/
│   │   └── mark-point-pair.json
│   ├── algorithm-authority.csv
│   ├── decision.md
│   ├── diagnostic-check.py
│   ├── field-diagnostics.md
│   ├── geometry.md
│   ├── operator-probes.md
│   ├── operators.csv
│   ├── parameter-schemas.csv
│   ├── profile-parameters.csv
│   ├── qualification.md
│   ├── recipes.md
│   ├── route-performance.csv
│   ├── route-verdicts.csv
│   ├── runtime.md
│   ├── three-d.md
│   └── two-d.md
├── CONTENTS.md
└── README.md
```
