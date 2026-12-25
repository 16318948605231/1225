# PCBA 2D/3D AOI 工程蓝图 · V9

**唯一入口 · 统一研发指南**

|你现在要做什么|从这里开始|
|---|---|
|核对所有约定|[原任务书和最终决定](00-Requirements/README.md) → [68 项来源](00-Requirements/sources.csv) → [48 组验收](product/requirements.csv)|
|检查是否好用|[离线图册](ui/browse.html) · [编辑演练](ui/rehearse.html) · [逐图审查](ui/11-visual-review.md) · [竞品操作](product/operator-journeys.md) · [21 个岗位反例](audit/operation-crosscheck.md)|
|评估 250 ms|[单张、整板、双头和三维的计时口径与本机数据](performance/README.md) · [诊断稿](ui/views/performance.png)|
|安排开发|[串并行次序](delivery/parallel.md) · [83 张工单](delivery/tasks.csv) · [四人排程与冲突](delivery/dispatch.csv)|
|交给另一个模型审查|[独立审核指令](audit/independent.md) · [两轮复验](delivery/audit.md) · [全部文件与用途](CONTENTS.md)|

**交付范围**　整个 V9 目录是一套独立指南。从本目录开始，不需要其他版本、聊天记录或旧工程。产品决定详见[产品需求基线](product/requirements-baseline.md)。优先看[单上与上下双面配置](design/topology.md)、[工作站操作](ui/09-station-flows.md)和[48 组需求映射](product/requirements.csv)。机台装了哪些检测头、启用哪些头、程序必检哪些面、这块板实际派到哪些头分别记录。自动改程切换只作用于未绑定的新板。

从新仓库建立 C# / .NET 10 / WPF / DevExpress WPF / MVTec HALCON 检测产品。第一条验证链是**同一块真实拼板，从资料导入、建程、检测、复判到报告，都能还原当时的输入、参数、结论和板位**。先做真实资料回放，再验证隔离工位，最终按批准范围现场验收。

[完整目录与逐篇用途](CONTENTS.md)　·　[功能地图](product/scope.md)　·　[德中、德智、伍洲与国际产品对照](product/benchmark.md)　·　[任务台账](delivery/tasks.csv)　·　[审核记录](delivery/audit.md)

> **AI 开发强制入口**　每次新会话先读取 [AI 启动协议](delivery/grok-start.md)、[停止条件](delivery/stop-conditions.md)、[权威实现登记](delivery/authority-registry.csv) 和 [任务卡模板](delivery/task-card-template.md)。没有 Function ID、canonicalOwner、canonicalEntry、writeRoot 和失败验收的任务不得开始编码。

**先试编辑**　打开[检测项操作演练](ui/rehearse.html)。添加两次“有无”，试着删除被引用的定位，再明确切换方法，检查停用、恢复、保存与撤销。所有变化只在当前网页内存。正式产品按[编辑事务](engineering/editing.md)、[26 条操作卡](ui/inspection-recipes.csv)和[132 个参数控件](ui/inspection-fields.csv)实施。

**先看界面**　打开[离线图册](ui/browse.html)，切换图稿、页面、右键菜单、检测路线和岗位走查。可先看“启动自检与设备状态”“检测模组”“单上运行”“生产运行”“在线改程”，再点“影像右键”试开菜单。选中命令即可查作用、条件、快捷键、等价入口及拒绝提示。页面、命令、路线及参数下展开“名称对照”可核对三语资源。21 幅图分别对应具体操作情境。V9 明确区分浏览器图册与真实 DevExpress WPF 验收，网页可点不等于产品页面已经通过。182 个导航位置包含 41 个主页面及各类页签、弹窗和返回路径。查阅工具无设备通信和业务写入，不能作为产品实现或验收依据。

![生产工作区设计示意，非设备截图](ui/views/production.png)

## 两轮复核与当前边界

[最终报告](audit/v9-review.md) · [30 项问题及复验](audit/issues.csv) · [逐岗位复核](audit/role-audit.csv) · [三语控件试验](audit/ui-review-v9.md) · [逐路线期望](vision/route-verdicts.csv)

**相机按实读属性自适应。** [S068](00-Requirements/sources.csv) 明确 1200 万像素只是基准。先按[设备能力](design/capability-snapshot.md)核每个头、图幅、位深、行距、槽位及共享链路，再按[负载档案](performance/adaptive-profiles.md)预算。单张约 250 ms 为参考目标。接入更大、更小或两头不同相机不分裂检测逻辑。设备、运行库及资源边界各自实测。

**开发起点。** 当前工单均尚未开发。WPF 控件探针只验证局部布局和编辑反馈。查看 [1280×640 DIP 的编程区](audit/layout/preview-1280-cn.png) 或 [受控复现实验](audit/ui-review-v9.md)。真实 WPF 岗位操作、HALCON 原生运行、设备节拍和客户验收仍待执行。

## 打开项目后先做什么

1. **主控**先读[产品范围](product/scope.md)、[待决条件](product/decisions.md)、[旧工程调查](engineering/legacy.md)，再读[架构](design/architecture.md)、[契约](design/contracts.md)、[项目依赖](design/modules.csv)与[存储](design/storage.md)。盘点新仓库及目标环境，不沿用旧解决方案或旧进度。
2. **所有开发者**读[研发规则](delivery/rules.md)、[执行计划](delivery/plan.md)、[验收](delivery/acceptance.md)。在本目录运行下列命令，检查任务依赖和文档一致性。工具只需 Python 3.10+ 标准库与 SQLite 3.37+。check.py 只读，样本自测与反例测试仅使用临时目录。产品实现仍按 C# 技术栈。
3. **首个任务为 BASE**。先建立版本可追溯的工程和样本、许可、能力清单。BASE 通过后 API 与 K 系列分开取证。未冻结共享契约前不并行改代码。硬件和工艺待决只阻断相应能力。不要把本目录误当已有的解决方案。
4. **模块 Agent** 先从[需求映射](product/requirements.csv)查当前场景，再由 [features.csv](product/features.csv) 找到需求和任务，按模块表打开自己的卡及详细专篇，反查 deps 中的消费者，核对工作树、任务写根、合同版和已验前置。按计划领取一项，读到能列出输入、失败出口与验收数据才动手。将证据交给独立复核者，主控统一更新台账。
5. **接续会话**从台账和证据恢复，不凭上一轮聊天结论。程序、算子、模型、授权或硬件变更时，撤回受影响验证，先处理合同和迁移，再重放基线。设计冲突先停受影响的修改，由对应拥有者提案，更新契约、模块、测试和任务后继续。

## AI 开发入口

每次执行必须使用 [AI 启动协议](delivery/grok-start.md) 的启动提示。它要求 AI 先检查磁盘事实和依赖，再执行一个任务。功能的唯一实现路径登记在 [authority-registry.csv](delivery/authority-registry.csv)，冲突时必须使用 [CHANGE 变更提案](delivery/change-proposal.md)，不能自行选择第二方案。硬件、HALCON、样本、权限、坐标、单位、UI 服务回执任一项不确定时，按照 [stop-conditions.md](delivery/stop-conditions.md) 停止受影响任务并保留证据。

```powershell
$GuideRoot = (Get-Location).Path   # 当前目录须含本 README 与 CONTENTS.md
python -X utf8 "$GuideRoot/delivery/check.py" --waves
python -X utf8 "$GuideRoot/delivery/check.py" --task BASE
python -X utf8 "$GuideRoot/delivery/check.py" --requirement R04 --page UI172
python -B -X utf8 "$GuideRoot/delivery/fixtures.py" --self-test
python -B -X utf8 "$GuideRoot/delivery/regression.py"
python -B -X utf8 "$GuideRoot/delivery/schedule.py" --self-test --ready
python -B -X utf8 "$GuideRoot/performance/analyze.py" --self-test
python -B -X utf8 "$GuideRoot/audit/boundary-tests.py"
python -B -X utf8 "$GuideRoot/audit/coverage.py" --source S068
python -B -X utf8 "$GuideRoot/audit/scenarios.py"
python -B -X utf8 "$GuideRoot/vision/diagnostic-check.py"
python -B -X utf8 "$GuideRoot/performance/capacity.py" --self-test
python -B -X utf8 "$GuideRoot/delivery/check.py" --walk W25 --page UI180 --menu MarkGroup
python -B -X utf8 "$GuideRoot/audit/coverage.py" --task P05-2D
python -X utf8 "$GuideRoot/delivery/check.py" --route D08
python -X utf8 "$GuideRoot/delivery/check.py" --task P03-A --requirement R39 --route D02 --page UI060 --menu CheckRow
python -X utf8 "$GuideRoot/delivery/check.py" --profile Mark --page UI180
python -X utf8 "$GuideRoot/delivery/check.py" --walk W03 --page UI122
python -X utf8 "$GuideRoot/delivery/check.py" --page UI056 --menu ProgramRoi
```

有已验证工单后，在包含对应提交的产品仓按[证据复核](delivery/task-card-template.md)加 `--repo "$RepoRoot"` 检查清单与附件。首次 BASE 不需要既有产品仓。不得将空台账的“仅 BASE 满足启动依赖”理解为自动获批。

按[开发工单反查演练](delivery/dry-run.md)先用元件位号 R32 的有无检查（需求 R15）核对一次完整任务。也可将工单换成 `P07-A`，核对整板复判入口、直接前置和操作场景。路线查询可用 `D08` 或 `BRIDGE-01`，核对桥连证据、参数和失败出口。校验通过仅说明所列文档约束和合成样例自洽，不能代替代码审查、编译、设备许可或运行验证。

## 按角色找资料

|当前任务|建议阅读顺序|
|---|---|
|制造数据和离线编程|[导入](engineering/import.md) → [库与建程](engineering/authoring.md) → [检查项编辑](engineering/editing.md) → [回放发布](engineering/release.md)|
|视觉与计量|[运行时](vision/runtime.md) → [算子表](vision/operators.csv) → [唯一路线](vision/algorithm-authority.csv) → [参数条目](vision/parameter-schemas.csv) → [几何](vision/geometry.md) → [方法与取像配方](vision/recipes.md) → [通用参数](vision/profile-parameters.csv) → [二维](vision/two-d.md) / [三维](vision/three-d.md) → [逐路线精度与耗时](vision/qualification.md) → [融合与调参](vision/decision.md)|
|数据与模型|[质量与逃逸](operations/quality.md) → [训练部署](ai/lifecycle.md) → [程序发布](engineering/release.md)|
|线体与工厂|[生产及互联](operations/line.md) → [人判和维修](operations/review.md) → [统计](operations/quality.md) → [运维](operations/service.md)|
|工作站|[设计系统](ui/01-system.md) → [核心工作区](ui/02-workspaces.md) → [交互与验收](ui/03-interactions.md) → [可用性门禁](ui/04-usability-gates.md) → [检测配置与排查](ui/05-inspection-editor.md) → [登录与硬件](ui/06-station-setup.md) → [右键菜单](ui/07-context-menus.md) → [导航与低频表单](ui/08-navigation.md) → [单双面及改程](ui/09-station-flows.md) → [窗体与分组](ui/10-forms.md) → [手册场景](delivery/operator-cases.csv)|

### 页面、菜单和图册的维护

看[竞品流程与操作成本对照](product/workflow-comparison.md)，再用 [pages.csv](ui/pages.csv) 按 pageId 查入口、状态与返回，用 [commands.csv](ui/commands.csv) 按 commandKey 查各上下文动作。UI002 登录，UI114 硬件绑定，UI115 相机设置，UI120–124 光源及试采。影像右键示例为 ProgramRoi。查看时无需安装依赖，保留相对目录并用浏览器打开图册。岗位筛选只帮助查阅，真实操作仍按站点授权。

[岗位走查](ui/walkthroughs.csv)从 6 个岗位选取 28 条路径，共 187 个关键步骤。菜单登记 37 种场景的 90 个命令，包含 45 个本地操作、39 个只读查询和 6 个有回执的写操作。登录与试采等正式业务入口始终按页面和后端契约执行。

[主页面布局](ui/layouts.csv)逐页规定各区域内容、初始焦点和窄屏处理。[窗体表](ui/surfaces.csv)规定各位置的分组、尺寸、首焦点和关闭行为。图册从页面、窗体、分区、动作、图标、语言资源、走查、菜单宿主、导航、路线、操作及参数表派生。改表后在本目录运行 `python -X utf8 delivery/refresh-ui.py`，再运行 `python -X utf8 delivery/check.py`。不要手改图册中的数据。校验器只读，缺项或图册未同步会报错。

### 权威来源和边界

用户确认项以 requirements-baseline 为准，需求到工单按 requirements.csv，产品工艺范围以 scope 为准，开放项以 decisions 为准，跨域语义以 contracts 为准，引用边以 modules.csv 为准，任务进度只写 tasks.csv。专业文档说明内部实现，不能改变这些边界。原 PDF、旧项目和手册仅作调查证据。此目录可独立阅读，未附第三方手册、源码、运行库或客户数据。

当前交付是**研发指导体系**。项目卡和任务定义不代表软件已实现。SQLite 结构用于设计验证，原生 HALCON、部署许可、设备控制、生产精度、节拍及 WPF 真机界面均未在本次工作中验收。工作区图片是设计图，所有样例数据和试验起点均须按实际产品重新验证。

