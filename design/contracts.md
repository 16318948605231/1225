# 架构篇 2 · 语义、接口与状态

[入口](../README.md) · [架构](architecture.md) · [存储](storage.md) · [生产](../operations/line.md) · [模块端口表](modules.csv)

本篇定义跨域语义，模块卡定义能力入口，专篇的内部名称只用于说明算法和实现角色。发现两种同义 DTO，先修订此处和相关卡再建类型。当前是待实现、待契约测试的 接口设计。对外契约冻结要有双端编译、样例互读和失败语义，不能把 Markdown 进度算作已实现接口。

细化实现应先纳入[用户确认需求基线](../product/requirements-baseline.md)。[机型绑定契约](topology.md)规定初版单轨仅上侧或上下两头可配，按产品必检面组织一个 PCB Run；“双轨”指未来可选拓扑或原有扩展工单，不代表当前板只有一个成像面。

## 1. 类型和传输

- 领域 ID 为不同强类型的 Guid，生产建议生成 UUIDv7，小写 D 格式。业务编号、客户料号、条码保留原串及规则版本，单独存归一串，不用作数据库主键。版本引用 `RevisionRef(id, revision:int64>0, digest:sha256hex)` 绑定精确制品。摘要对封存原字节计算，跨端传签名清单原字节，禁止反序列化后重排再验。时间 UTC RFC3339，班次另存时区、日历版本和现场偏移，硬件时钟另记时钟域与同步误差。超时用单调钟计时。
- JSON UTF-8、camelCase、枚举字符串、有限数。内部 DTO 不依赖 WPF、SQL、HALCON 或 SDK。数组大小先查能力清单，超大数据经 ObjectRef 或本机只读租约。新增可选字段兼容旧读者，未知决策枚举、缺单位、未知必填能力或主版不合拒绝；保留原消息入隔离。每个 Api 拥有自己的 schema、合法/非法样例和版本升级器。
- 所有异步端口以 `ValueTask<T>` 或 `Task<T>` 实现，卡中省略统一最后参数 `CancellationToken ct` 和结果包装 `Outcome<T>`。一次只允许成功值或 `Problem(code,category,retryPolicy,correlationId,fieldPath?,evidenceRef?)` 之一。业务拒绝使用结果，未预期异常在边界保留栈与关联号，UI 取本地化原因。接收后取消不表示撤销已提交事实，副作用必须按原键查询。
- 进程间请求为 `Command<T>(schemaMajor,schemaMinor,commandId,correlationId,stationId,subjectRef,action,targetId,expectedVersion,issuedUtc,expiresUtc,payloadDigest,payload)`。可信传输身份与 subjectRef 对照，服务端重验权限和状态，不信任客户端角色。相同命令重试保持 ID 和语义字节。查询不产生实物动作。流式预览可跳帧，审计和事实断线必须补拉。
- UI020 只允许请求本机安全停止。身份尚未建立、已锁屏或已失效时，subjectRef 取服务端从可信连接解析的已绑定终端，审计另记人员未认证，禁止借上次人员身份、空主体或 Guest 账户。I01 对该终端仅核本机固定安全停止动作，P06 核实受理及实际结果。任何人均可打开请求入口。终端、链路或实际结果不可核时提示未确认并指向现场安全规程，不离线排队，不授予查询客户信息、复位、点动或启动权。软件请求不承担实体急停功能。

```csharp
// 契约形状示意，各自归属卡中项目；不新建全局公共业务 DLL
public enum MachineVerdict { OK, NG, Uncertain, NotObservable }
public enum Disposition { Accept, Reject, Hold, Rework, Escalate }
public enum RunState { Created, Acquiring, Processing, Committing, Completed, Incomplete, Failed }
public sealed record Measurement(string Key, double? Value, string Unit, string Frame,
    double? ExpandedUncertainty, string Quality, string? InvalidReason, Guid EvidenceId);
public sealed record ReviewGroup(IReadOnlyList<Guid> FindingIds, Disposition Decision,
    string Reason, IReadOnlyList<Guid> AnnotationIds);
public sealed record ReviewBatch(Guid CommandId, Guid RunId, long ExpectedVersion,
    Guid LeaseId, IReadOnlyList<ReviewGroup> Groups);
```

整板不同选择以 ReviewBatch(commandId,runId,expectedVersion,leaseId,groups[]) 提交。group 含不相交的 findingIds、decision、reason、annotationIds。单项也构造只含一组的同一批命令。空批、空组、重复 ID、不同 Run 或超授权范围的项整批拒绝。ReviewBatch 的父命令按 inbox 去重，一次 CAS 增一版并追加一个 ReviewEvent，decision 是合并既有有效处置及未决项后的整板保守摘要，payload 保存逐项选择与理由，review_item 关联各项，详见[复判](../operations/review.md)。

## 2. 按生产者划分数据

|拥有方|字段及约束，? 表示可缺|拒绝或后果|
|---|---|---|
|I01 / I03|ActionRequest 取主体、作用域、动作、资源、版本、摘要。Permit 只对该请求短期有效。Audit 有身份、终端、时间、动作、前后摘要、理由、关联、结果、客户端版|权限不足 Denied，不允许由客户端传 Permit 绕过重验|
|I02 / I05|ObjectRef 含 digest、length:int64、mediaType、origin、parentDigest?。VerifiedManifest 含类型、版本、文件有序清单、能力、依赖、签发与信任策略版本|摘要错 EvidenceCorrupt，原图不可替换为派生图|
|I04|BudgetRequest 含任务类、内存字节、显存字节、CPU 槽、句柄数、剩余时限。Reservation 绑定任务、代次和释放者|Busy 在启动前拒绝；发出后超时不能释放仍在使用的槽|
|V01 / H01|CapturePlan 的 slots 按 RunId、InspectionHead、Side、运动机构、FOV、相机、光源/曝光配置、投影器方向/图案相位、触发代次和序号唯一。双面两个 headPlan 可在一板 Run 下并行。FrameSet 含 planDigest、实际槽、像素布局、时间、位置、质量、来源模式和 FrameRef。输入来源 Camera、File、Archive、Synthetic 和运行 Mode 分开。离线图片用 Replay，合成用 Simulation|同键异帧 FrameConflict、必需槽缺失 MissingFrame，不用近时帧填补、不把回放描述成实拍|
|P06 / I03 / P09|中心连接与每目标投递状态、站点 SQLite 持久化序号与 envelope 摘要、原始幂等 ID、服务端 receipt、断网期间每 Run 的 MES 策略/连接状态快照|中心失联不阻断启动或删本地结果；本地无法持久化则阻止不可追溯生产。MES 失败依客户站点签署策略，未启用只显示未启用，强制联机断开提示暂停接板，仅允许脱离且实际脱离才提示“已脱离 MES 环境运行”|
|V02|CalibrationRevision 绑定设备序号、光学及温度范围、标定件、方法、残差、单位、有效期、审批与证据；TransformSet 含有向边、类型和定义域|过期或越域 CalibrationInvalid，保留原数据，禁止新测量|
|V03–V05|OpRequest 含算法 ID/版、对齐输入、ROI、参数快照、预算。FeatureSet / SurfaceResult 含对象键、候选、Measurement 集、有效掩膜、过程图引用、耗时|空特征可为有效的缺失证据，基础定位失效时不得判缺件|
|V06 / V07|DatasetRevision 有采样规则、对象、分组、标签与切分。ModelRevision 固定输入形状、归一化、输出字典、阈值、设备、评估、绑定摘要。Predictions 每项回显 sampleKey、模型修订、分数、掩膜/框?|批次键差错、类别顺序不同或预处理漂移拒绝推理|
|V08|ItemKey 为来源、对象、版本，此处即原站、RunId、review_head.version。epoch 是原站发票时的服务代次，重启废止旧票。Lease 有 claimId、owner、expiresUtc、epoch。离线包有 packageId、源站、基版、清单签名和回传签名|隔离冲突，禁止最后写入者覆盖|
|V10 / H02|DeviceCommand 为设备、会话代次、序号、动作、实体键、位置前提、截止时间。CommandReceipt 分受理、执行完成、实物确认与不明|断链 OutcomeUnknown，查证前禁止重发|
|P01|ProductRevision 含客户、机种、变体、工序、来源集、Panel 布局和 Unit 阵列。元件键 `(productRevision,unitKey,side,refDes)`，Pad/Pin 在其下再加局部 ID|同一位号跨 Unit 合法，同键多值必须裁决|
|P02 / P03|LibraryRevision 包含封装、料号、极性、脚焊盘拓扑、策略和适用域。CompiledPlan 为任务 DAG、覆盖清单、规则、参数来源、设备需求、所需制品摘要、FOV 分配和稳定排序|空必检、掩膜冲突、循环、单位不符、上下界颠倒拒绝|
|P04|RecipeRevision 含 productRef、planRef、策略/库、模型清单、标定兼容条件、候选内容摘要。验证报告、审批和发布清单在 revision_event 追加引用候选，不参与候选自身摘要。回放 run.recipe 可指未发布修订。具体站点启用再绑定已验证的精确 CalibrationRevision|批准不等同站点已启用；新标定超出验证范围需重验|
|P06|OrderBinding 指工厂、线站、通道/轨道、工单、批次、物料与程序修订。Arrival 指实体 Panel、Unit 码、载具、运行方向、过站键。RunTicket 为同一物理 PCB 的 RunId、ParentRunId?、Mode、面/InspectionHead 子计划、不可变程序快照和物理采集计划|每个子结果只绑定自身面/头。任一必检面未完成不得 OK。二次检测保留 root 与 parent，严禁覆盖第一次结果|
|P05|InspectionInput 含运行快照、计划与帧。InspectionReport 含检查项、覆盖、逐项机器结论、Finding、报告摘要。报告清单映射 EvidenceId 到 ObjectRef，measurement.trace 指量测证据摘要，坐标系和扩展不确定度入报告。Finding 含 findingId、对象键、规则版、严重度、位置、判因、量值、阈值、输入和过程证据|仅完整执行才能得到汇总判定，见下文|
|P07|ReviewEvent 含事件 ID、RunId、明确 findingIds、前后版本、人员、时间、处置、原因、标注、来源包? 和被更正事件?|LeaseId 即 V08 的 claimId，单票覆盖同一运行中获授权的显式子集。若同时传命令信封，内外 commandId、expectedVersion 必须一致。一次提交一个运行。人工新增逃逸建关联质量事件，不伪造原始 Finding|
|P08 / P09|QualitySlice 带维度、过滤、分母、口径版本、水位和权限范围。OutboundFact 带目的、外部映射版、业务键、事实版次、载荷摘要|导出缺口标明；更正另发有序新事件|

坐标以 CAD 原始 → Board 单板 → Panel 拼板 → 设备实测链表示。设计俯视 Top，板框左下为原点，X 右 Y 上 Z 朝 Top，长度 mm、面积 mm²、体积 mm³、平面角逆时针度，统一到 [−180,180)。局部高度向被测面外为正，Bottom 局部方向与设计 Z 相反。Bottom 镜像依据来源观察方向显式归一一次，已归一不重复。Image 为 row 向下、col 向右，左上像素中心 (0,0)。HALCON 内部角度、半像素约定按[几何](../vision/geometry.md)转换。测量无效用 null、质量码和原因，不使用 NaN 或数值 0 占位。示例为 Board 宽 40，底面从背看绕 Y 翻转，x=6 映到 Top 视角 34；若文件已是 Top 投影保持原 x。

### 从检查意图到唯一结果

以 [26 项路线登记](../vision/algorithm-authority.csv) 的 algorithmId 查 routeId。D/Z 为设计索引，RouteId 为工艺测量路线标识，V03 的内部算子方法与版次另附。P03 按 **同一候选修订、工序、规范化物理目标、检查意图** 唯一绑定。目标包含 Unit、Side、位号和脚号等必要维度。脚间隙将两个完整端点键（含各自位号和 pinId）规范排序。同排、显式跨排和跨角邻接都用此规则，走廊反向不生成第二项。跨 FOV、光源、视角、窗口别名、检测器名和 2D/3D 不能改变同一意图的身份。全板未设计物先按已批准的空间关联规则归并，邻近实物不能只凭距离合并，匹配不唯一保留待定证据。

每个有效绑定含稳定 checkId、routeId、输出角色（独立检查或证据）、有序节点与依赖键、算法及版本、输入槽、坐标及标定条件、参数 schema 与有效值摘要、规则版、必需证据、失败策略、资源与验证适用域。P03 对同一意图零个或多个生产绑定、循环依赖、找不到唯一输出的引用、证据节点单独投票、运行时切换实现均拒绝编译。V03 的参数 schema 约束类型，P03 解析并冻结值，P04 审批和签发，运行时只读快照。P05 在同一 Run 内按 checkId 保存一次检查覆盖和一个汇总终态。固定单目标的 finding.target 取 checkId，每个目标至多一条对应问题记录。多张证据关联它，独立的其他缺陷仍须保留。原图及证据引用和规则求值随报告落账。重送不复制，重测分配新 RunId。D08/Z07 和 D18/Z05 的实例参见[编译与反例](../vision/decision.md)。

**整板散落物的键与计数**。D10 在编译时冻结检查区 checkId、归属边界、可见域、重复观测归并及排序规则。Z07 在编译时只能引用一个父检查几何，不可能预先引用尚未出现的物体。P05 在同一 Run 内先按签署的关联规则把跨视野观测归并为物理实例，再按板坐标、几何及稳定来源键确定顺序并封存实例与原观测的映射。不得用线程返回顺序、随机 ID 或后到帧覆盖原实例。重叠分区只归一个预定主区。同一疑似物若仍有多个可能归属，保留完整争议集合，形成一条可追查的待定记录，不硬算实物数。

D10 的 finding.target 取规范编码的 (checkId, instanceKey)，同一实例最多一条 Finding。验收例为同区两颗独立珠，一颗横跨两帧。三组二维观测加配对高度证据应得一次区域覆盖、两个不同实例键、两条可独立复判的超限记录。输入乱序仍得到相同归并，Z07 不增报，重送同一实例不能落第三条记录。区域汇总只进报告，不再以区域 NG 生成第三条 Finding。空区仅在覆盖、成像和规则满足时可判 OK。盲区即使零候选也保留不可观测原因。

### 工位动作的跨模块约束

[交接和维护流程](../ui/06-station-setup.md)为下表的调用方。API 工单按业务动作分开建立请求、成功和拒绝样例，SQL 依[持久化规则](storage.md)补迁移。FREEZE 交付双端契约测试后实现，表中列的是必需语义，不能据此假造已有 C# 重载。所有变更带命令信封，所有读取回显作用域、键、版次与来源时间。

|入口与归属|附加输入和回执|并发与失败验收|
|---|---|---|
|UI004 签收、UI005 控制、UI113 维护会话分别归 P06|交接双方、班次、站轨、未结清单及快照版。另申请控制代次、维护用途、许可和共享资源范围|交接只回签收事实。两端按相同代次同时申请只能有一份有效控制权。板位变化要求重核，暂停不能推导空线|
|UI114–121、UI125–129、UI131 配置草稿与审签归 P06|设备序号、能力版、基线版、字段差异、单位、影响范围、候选摘要和审签依据|保存及批准都无设备输出。旧基线、错单位、缺能力、同人自批、审批后摘要变化均拦截|
|UI122–124 试采归 P06|样件、FOV、计划摘要、设备集合、共享组、每槽预期、协议规定的终止及恢复方案。返回试验键、各步骤回执、实际帧引用、采样有效性与恢复证明|打开预检只读。明确确认后先持久化意图并占资源，再交授权设备链执行。帧齐仍须独立核证恢复。超时只查原键，未核证前保留占用。UI139 有界序列复用该路径|
|UI134–137 标定由 V02 独占状态裁决|P06 受理站点申请，携带实物标识、配置、基准、标定证书、采样、留出验证、审签、预期状态和版本。组合根将 P06 侧窄端口绑定到 V02 适配器|只有 V02 可提出合法迁移及依据。P06 经 I03 条件写入对应事件与站点绑定，提交后才生效。过期或冲突拒绝并重读。U01 与 P06 均不复制求解器或标定状态机|
|UI025 程序启用、UI132 设备配置启用归 P06|各自引用精确的已审制品、站轨、设备能力、标定和旧激活代次。P04 只签发程序，P06 返回本次实际激活清单与独立实读|启用前冻结关联资源，核安全边界，核实实读再条件交换站点指针。局部物理变化或代次冲突保持封锁，进入 UI133 对账。获批、已启用、通过首件、恢复接板分别记录|

## 3. 状态与优先级

|对象及唯一写者|状态和允许转移|闸门|
|---|---|---|
|P04 程序|Draft → Validating → PendingApproval → Approved → Released → Revoked|失败或驳回以新草稿修订继续，旧记录留存。撤销后禁止新板绑定。启用、停用与发布分表|
|V02 标定|Draft → Measured → Validated → Approved → Active → Expired 或 Invalidated|同一站、配置和能力只选一个有效版本；光学改变立即失效，运行中判涉险范围|
|P06 设备|Offline → Initializing → Ready → Running → Pausing → Paused → Ready；运行耗尽可回 Ready。任意活动态 → Fault → Recovering → Initializing|暂停先截止新到板；急停优先，故障不能直接跳 Running|
|P06 运行|Created → Acquiring → Processing → Committing → Completed。未完成态可进 Incomplete 或 Failed|处理允许按 FOV 流水，Processing 表示采集侧已封口。已提交不可倒退，写入失败由恢复对账确认是否提交|
|V08 队列|Pending → Claimed → Submitted；到期回 Pending，冲突进入 Conflict，经仲裁产生新版本|租约和版本在提交事务中验证，Submitted 仅表示该批提交。剩余任务移交或授权更正时，原站核验并废旧票，重新转 Pending。按当前有效的逐项处置汇总，后批不得掩盖早期拒绝。认领须在同一条件写中核 Pending、版本、无活动票，不能只按处置版抢占|
|P06 实物|Held → Requested → Confirmed 或 Unknown，Unknown 只能对账回 Held 或 Confirmed|目的地 Pass、Reject、Buffer、Rework 独立记录，未见实物确认不计已送出。Unknown 核实未执行回 Held 时封存旧动作，重申请使用新动作键、序号和许可，禁止复用旧证明|

Mode 只取 Live、Replay、Simulation。现场真实采集为 Live，另记 purpose=Production/Qualification/Service，只有 Live+Production 可以投生产统计。回放与仿真不接实物和生产投递。缺帧、取消、缺原始证据为 Incomplete，执行引擎崩溃、无效契约等为 Failed，均无汇总结论。Completed 表示每个必检项有可追溯结果或已批准的适用性说明。适用必检项的汇总优先级为 NG > NotObservable > Uncertain > OK，其他阻断原因全部保留。NG 是可证拒收，NotObservable 是该项无可观测条件，Uncertain 是证据冲突或不足。合规免检单列原因、依据、批准者，不填 OK；全部免检强制隔离并汇总 NotObservable。即使有明确 NG，仍不得掩盖其他未解决风险。人判 Accept/Reject/Hold/Rework/Escalate 单列，只在满足[放行守卫](../operations/line.md)后才可产生路由。

## 4. 集成事件

`EventEnvelope(eventId,stationId,stationEpoch,sequence,aggregateId,aggregateVersion,eventType,schemaMajor,schemaMinor,occurredUtc,correlationId,causationId,payloadDigest,payload)`。源站按事务为每条事实分配从 1 开始的连续序号。重建换代前按[双键与补洞规则](storage.md)核清旧水位，仅本机核封存清单，启用中心时必须同中心对账。聚合版本只用于并发控制，多个事实可同版。消费者按 eventId 幂等并检查同键摘要。未经授权的消费者接过滤流须用该流独立连续游标。

|事实|必要载荷|使用方|
|---|---|---|
|RecipeReleased / RecipeRevoked|recipeRef、scope、approvalRef、reason|站点预检、在制风险审查|
|RunStarted / RunTerminated|runId、snapshotRef、实体与 parent、mode、purpose、终态及 reason|恢复、稼动与完整性；Terminated 仅指 Incomplete/Failed|
|InspectionCompleted|runId、reportRef、verdict、coverageRef、reviewKeys|复判索引、中心投影、MES 初判|
|ReviewSubmitted / DispositionChanged|runId、reviewRef、version、disposition、未决数|复判历史、处置守卫、质量重算；仅后者改变处置|
|RouteConfirmed / DeviceFaulted|passageId 或 deviceId、epoch、回执或故障证据|工单实绩、停机、设备追溯|
|EscapeRecorded / CorrectiveActionClosed|rootRunId、独立来源、证据、责任及验证|样本候选、质量报告|

### 可读入的验收向量

[判定样例](cases.json) 供 API、P05、P06、P07 的测试宿主转换为完整请求。均为合成输入。inspection.items 为适用必检项，skips 全部有授权，expected 按“运行终态、机器汇总、仅依据本用例条件时是否满足自动放行的质量与状态前提”排序。第三项 true 不表示模拟或回放实例能向真机发送动作。blocked 表示外部条件否决。review.groups 为每组处置，unresolved 转 Hold，expected 为摘要。submission 从原站同一 Run 的版本 4、有效票 v1、两项均可判开始，按文件顺序执行；期望为命令结果、最新处置版本、本序列已追加人判事件总数。同键优先核对完整载荷摘要及已提交回执，原操作者身份必须一致。C04 在离线导入流程转冲突，旧票不能写入。实现后由真实应用端口重放全套并比对，文档工具只做独立的期望一致性计算。

契约测试固定序列为 v1 生产者发两条、旧消费者漏第二条、重复第一条、收含新增可选字段的第三条、补齐第二条、收未知判定。预期只落三个已知事实、缺口消失后推进水位，未知判定隔离并阻断相关下发。

检查项增删、停用、共用窗口、临界样本、即时试算和保存按[编辑操作与事务](../engineering/editing.md)执行。

## 运行封套和可复用计划

API 冻结本节的类型、版本和缺失值，FREEZE 前由 P03、P06、V01 和 I04 对以下同一组例子签收。设备扩展见[成像能力](capability-snapshot.md)，耗时统计见[性能档案](../performance/adaptive-profiles.md)。原有 CapturePlan 指下列内容和本次执行标识的组合，不能把组合对象整体散列后当作配置。

|层级|输入和签发方|失效边界|
|---|---|---|
|草稿及编译结果|P03 固定工艺要求、目标能力、按面访问键、相对槽序、证据和算法摘要。P04 发布精确制品|可移植制品不含目标机当前序号、运行号或真实采集回执|
|物理计划|P06 用已核站点和[成像快照](capability-snapshot.md)绑定。headPlanDigest 覆盖该头的标定、capDigest、访问顺序、触发相对序和光学状态。planDigest 覆盖按面、头排序的各 headPlanDigest 以及共享次序、冲突和同步约束|同一配置重复运行摘要相同。切换行距、曝光、标定、顺序或必检集合使相关摘要失效。对照稳定字段，不含采集时间、RunId、会话、实物、实际触发序号、动态耗时或自身摘要|
|预算与附表|ProfileDigest 引用以上内容及工控机、代价规则、负载与范围。PathCostSummary 在外层按计划和档案键关联，包含估算及未测段|严禁将预算结果或 ProfileDigest 回写为 planDigest 的输入。实测按 Scope、档案、负载和冷热状态分层|
|本次执行|P06 受理时绑定 passage、RunId、激活版、头和 sessionEpoch，预分配 expectedClampEpoch。执行封套记录相对槽到实际 (设备代次,触发序号) 的唯一映射，V01 组帧校验本次标识加计划摘要|相同计划不代表同一次执行。只比较摘要无法阻止同计划跨板串帧。板 N+1 可先绑版，不能先取得 N 的夹持证据|

**夹紧证明。** expectedClampEpoch 为站点为该次夹持分配的不复用关联键。H02 在前板已交接、轨道和夹具唯一可用时，记录本板进板、定位、夹紧、宽度及位置反馈，P06 将本次设备会话、命令序号、设备实际夹持周期和新鲜证据追加绑定到该键。无设备周期号时须通过已验的一次一项、信号边沿和多传感器互证方案归因。缺读回、夹具松脱或身份矛盾不得用预分配值冒充实读，不得重标旧帧。放弃或重夹需重新核对实体与坐标并按受控重测建新 Run，未核清先隔离。在线资格不转移到离线回放。

**编辑回执。** 自动试算与 Mark 试找都是非持久计算，使用 P04 的预览端口和同一 P05 求值路径。Ctrl+F5 只对已编译、已选定的输入创建独立 Replay，持久回执按原键查询。UI179、UI180、启动宿主和流程动画的精确入口见[菜单](../ui/07-context-menus.md)。UI 的“离线”表示无设备宿主，运行 Mode 仍为 Replay 或 Simulation。中心库断开或客户许可脱离 MES 的现场仍为 Live。

**新路由。** 已核证未执行的旧动作以 Held 封存。P06 按[同次过站规则](storage.md)重验，生成新 actionId、当前设备会话的新 seq，许可与请求同事务。新动作的审计事实引用上次 Held 动作和未执行证明。不得把 Held 改回 Requested。
