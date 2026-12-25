# 数据落地与故障边界

[入口](../README.md) · [契约](contracts.md) · [SQLite 可运行骨架](station.sql) · [运维](../operations/service.md)

## 实体关系与写权

```mermaid
erDiagram
  WORK_ORDER ||--o{ PASSAGE : admits
  PASSAGE ||--o{ PANEL_UNIT : contains
  PASSAGE ||--o{ RUN : attempts
  REVISION ||--o{ RUN : binds
  RUN ||--o{ FRAME : captures
  RUN ||--o| RESULT : terminates
  RESULT ||--o{ MEASUREMENT : measures
  RESULT ||--o{ FINDING : flags
  RESULT ||--o| REVIEW_HEAD : queues
  REVIEW_HEAD ||--o{ REVIEW_EVENT : appends
  REVIEW_EVENT ||--|{ REVIEW_ITEM : scopes
  FINDING ||--o{ REVIEW_ITEM : corrects
  RESULT ||--o{ ROUTE_ACTION : gates
  FACT ||--o{ OUTBOX : fans
```

SQL 是首条闭环的可执行结构，覆盖主外键、部分检查约束与关键不可变记录。它不代替发布 DDL 或业务状态校验。只有服务账户打开本机库，I03 单写，所有连接启用外键、递归触发器和有限等待。禁止 REPLACE 式覆写。先测 SQLite WAL、本地卷、synchronous=FULL、检查点尾延迟和断电一致性；禁止网络共享 WAL。只读查询用短快照和键集分页，长报表走备份副本。物理写入由 I03，逻辑写权如下。

当前 SQL 样例用于设计约束验证，并非最终生产 schema。实施 schema 必须纳入侧/检测头子任务、BadMark 跳过对象、程序快照及投递回执。本地 SQLite 是生产事实的先写端，中心 PostgreSQL 不可达只影响补传状态；可靠本地落账可用时不阻断经客户策略允许的生产。MES 另由 P09 策略管理。

|所有者|数据与补充规则|
|---|---|
|I02、I05|object_ref 只登记核验后内容。revision.id 是跨表修订标识，family + rev 对应 RevisionRef 的 id + revision，manifest 即 digest。revision_event 仅追加，按 kind 校验状态。制品目录与源文件权限分域|
|P01–P04|Product、Library、Recipe 以修订清单保存完整树。导入区 staging 与已发布区分开。工程迁移增加 draft(id,base_revision,owner,version,patch_ref)。P04 记录程序签发与撤销，站点激活仅归 P06|
|V02/V06/V07|标定、数据集、模型沿用 revision；标注事件 sample_id + label_version 唯一，trace_ref 指训练作业、数据和评估。索引与离线训练库分离，不往生产库灌标注像素|
|P06|work_order、passage、panel_unit、run、run_step、frame、result、route_action。实体跨重入以 physical_id 关联，passage 按一次进出生成。重测父链必须同来源实物且指向上一次已终结的生产测次，重测受理后旧许可立即失效。跨面/跨工序用单独 genealogy 关系。离线用独立库的本地上下文|
|P05|提供 finding、measurement 写集合。target 为序列化稳定检查键，含 unit、面、位号、局部对象及检查实例，同一 Run 的同一 target 只能有一条 Finding。metric 包含测点，重复量测写独立实例。required_review 按已签策略和本次应判清单显式填 0 或 1。未触发缺陷的通过项和覆盖也进 report|
|V08、P07|review_head 每 Run 一行，version 是处置版本，领取使用下文含 Pending、期望版本和空租约条件的原子写，不能只按版本领取。V08 管租约和调度，P07 生成 review_event、review_item，review_item 保存每个 Finding 的 decision。冲突包另存 conflict(package_id,base_version,current_version,reason,payload_ref,resolution_ref?)|
|I01、I03、P09|audit、inbox、fact、outbox。生产授权表补 principal、grant(scope,action,valid_to)、revocation。审计定期封存只读外部副本。路由、投递可变行只是当前投影，每次变化另记 fact|
|P08|中心或本站只读投影，独立游标。补 escape(root_run,source,confirmed_by,evidence)、capa(owner,due_utc,containment,verification,closed_by)、repair(unit,action,material,operator,retest_run) 等事件投影，不能反写运行|

实现时 I03 提供事务句柄端口，由业务拥有者贡献参数化写语句和迁移片段。唯一集成人按有序迁移清单应用。不可变表仅开放追加，运行快照、测量、序号、作用域外键与 route_action 身份列也须禁止 UPDATE/DELETE，补全触发器并测授权。

### 工位动作要补的迁移

下列是 SQL 工单的迁移输入，**尚未包含在 station.sql**。冻结字段类型、外键、作用域和保留期后，分别测断电、重复键、过期代次、两端竞争及重开恢复。I03 串行提交，物理动作发生在事务外。生产通行表禁止承载检修或资格试验。

|业务记录|唯一约束与恢复依据|
|---|---|
|交接快照、签收与控制占用|按站轨和交接版本留双方与未结引用。一个控制资源只能有一份当前占用，条件更新须匹配主体、会话与原代次。票失效不证明实物停止|
|设备及光源草稿、签署、标定修订|配置按实物和基线版保存差异。审批固定摘要和验证报告。V02 返回的状态迁移按修订及原版本作条件追加。P06 只提交裁决结果，禁止自行把旧标定改成有效|
|试验意图、共享资源占用、分步回执|唯一命令键与试验键，关联用途、设备代次、序号、计划和恢复目标。一次事务取得所有受影响共享组并持久化意图。每步追加原回执及实读，帧按试验键和槽键唯一。重启只读核查，未发、已发未核、已确认分列。超时或进程退出均不释放待核资源|
|P06 的站点激活与历史|每个站点、实际作用域和能力槽只有一个当前指针，带激活代次、程序、配置、标定、许可、实读和时间。多轨共享约束按资源集整体核对。新记录追加，按旧代次交换指针并写事实。数据库回滚与设备恢复分别核证|

验收时在“意图入库之前、入库后尚未发、已发无回执、部分设备写成、采完未核恢复、激活指针冲突”逐点中断。核实首种无设备输出，其余从原键恢复。无可靠证据区分已发与未发时一律待核。任何一次中断都不能通过重新打开页面再执行一次。

### 首条闭环的五个约束

1. **同一检查只落一次。** 按[检查键契约](contracts.md)由 P05 写入 finding.target。固定单目标使用 checkId，D10 散落物用 (checkId, instanceKey) 的无歧义规范编码，区域覆盖和汇总只写一次。`UNIQUE(run_id,target)` 防止仅换 FindingId、规则别名就重复报错。相邻两个不同锡珠要按归并后的物理实例区分。SQL 无法自行判断两幅图是否同一物体，归并和漏项检查须由 P05 按固定计划完成。
2. **重测与放行互斥。** 同一 passage 的重测必须以前一个已终结的当前生产 Run 为 parent。`current_attempt` 按同过站的生产父链确定该次受理后的唯一末端，禁止按时间戳、编号或最后一份成功报告猜测。新 Run 入库后上次许可立即失效，即便新测次仍在制、失败或未完成也不能使用旧 OK。已有 Requested、Unknown、Confirmed 时禁止在原过站发起重测。跨过站受理要由 P06 核原站、实物身份、此前交接、最新父链、工单、工序及面别，谱系不明则隔离。非生产测次不参与放行。
3. **领取与提交分开比较。** 领取不增加处置版本。续租、失效、交接须比较当前 owner、lease、epoch 和版本，过期判断用原站固定 UTC 精度。旧票清理先按原票条件释放回 Pending，再由有权者领取新票。禁止覆盖仍有效的票。冲突或已提交记录只有授权重开并留审计后才可回到 Pending。
4. **逐项判定。** review_item.decision 是同一 review_event.payload 中每项处置的关系投影，两者由 P07 同一次写入，禁止独立改值。提交范围只含本次授权变更。P07 合并本 Run 全部必判项和历史已处置项，每项取截至新版本的最近有效处置，缺项视为 Hold，按[复判规则](../operations/review.md)重算全板摘要。SQL 检查当前头已提交、当前事件含明细且摘要 Accept，并复核各项最新值全部 Accept。无复判只接受原判 OK 且无必判项。汇总 NotObservable 不可通过。原始载荷、授权、更正依据、工艺锁、必判清单完整性及 NG 掩盖的硬性风险仍由 P07、P06 审查。
5. **每次请求只用一次许可。** P06 在单事务内核[放行守卫](../operations/line.md)，插入 pass_permit，再插入对应的 Pass 请求。提交前任一步失败需整笔回滚。`eligible_pass` 在许可入库和请求入库时复核，已有动作行的许可即不可再用。许可 proof 指含动作 ID、实体、运行、处置版和授权依据的本次许可清单。动作 proof 指绑定同一请求和核对结果的独立证据清单。两者各自不可在新动作复用，原始材料可由清单引用。数据库查重不能代替核实清单内容、互锁和实物读回。

   实体初始 Held，首次动作记录以 Requested 入库。Requested 和 Unknown 不带终结 proof。已证实实际到位可由 Requested 或 Unknown 转 Confirmed。若对账证明未执行，Unknown 转 Held，保留未执行证明并封存本次动作行。仍需转送时重新过全部守卫，生成新动作 ID 和新的设备命令键（当前有效会话 epoch、新序号），Pass 另签新许可。不得让已核清行回到 Requested，或把未执行证明当成到位证明。每次转移另记事实与审计。

## 写路径与恢复

1. 开机比对库版本、主机排他锁、epoch 与卷。受理事务写工单绑定、实体、运行快照、RunStarted。Worker 返回前先把原始槽持久化，写入 `objects/aa/bb/<digest>`，保存原始字节、序列化约定及压缩无损性。先校验再将同卷临时文件提升，写后复核。派生缩略、伪彩、标注另存 parent。
2. `BEGIN IMMEDIATE` 读取 inbox。同键同摘要返回旧回执，不同摘要拒绝。核对前态、快照、必要槽、摘要和结果覆盖；写 result、子表、待判头、审计、事实、发件箱、原命令回执，最后 COMMIT。提交成功才通知下游。库锁持有期间不算图、不等网络、不调 SDK。
3. 复判领取和提交分别使用短事务，不能持锁等待人工。领取先执行 `UPDATE review_head SET owner=:actor,lease=:l,epoch=:epoch,expires_utc=:until,status='Claimed' WHERE run_id=:r AND version=:expected AND status='Pending' AND lease IS NULL`，变更行数必须为 1。提交另开事务，先查幂等、验证权限并合并逐项决定，然后执行 `UPDATE review_head SET version=version+1,status=:next,owner=NULL,lease=NULL,expires_utc=NULL,epoch=NULL WHERE run_id=:r AND version=:expected AND lease=:l AND owner=:actor AND epoch=:epoch AND status='Claimed' AND expires_utc>:now`。随后插入人判、逐项明细、审计和事实，失败全回滚。两次条件写各自都必须命中一行才可继续。本例选择提交后清票，:next 取 Submitted 或授权移交所需的 Pending，不能把缺少票据的状态写成 Claimed。过期或版本不符不重写，单记冲突。每个提交版本必须由 P07 重新求出所有必判与历史处置项的有效状态，不能只看父 ReviewEvent 的摘要。
4. 断电后先核文件与库。临时文件按归属和活跃会话隔离，完整未索引文件先查准备日志和引用，过宽限再回收；有索引无文件标证据损坏并隔离相关运行，已出板触发质量追查。提交结果不明以命令 ID 查询。已发设备动作结果未知见[线体](../operations/line.md)。核清未执行的动作按上文第 5 项处理。
5. 中心 PostgreSQL 以 `(site_id,station_id,epoch,seq)` 唯一，event_id 另唯一，保存原 envelope 和写入时刻。receipt 与投影检查点一并提交，确认仅回到已持久化边界。按站、工单、批次、panel_code、unit_code 和发生时间建索引。按月分区时全局 ID 去重表独立，不假设跨分区唯一。报表使用同一 cutoff 及权限谓词，缺站须列明。对账比站端摘要、事实数、结果数、附件可达性与动作确认数，错序先补洞后推进。

## 容量演算与保留

冻结前按每光路分别量 stride × rows × 帧数 × FOV，加高度、掩膜、XYZ、模型临时张量和并发租约，不用预览 JPEG 估算。示例 4096×3000 Gray8、每视野 8 帧、20 视野仅原图即 1,966,080,000 B/板。10 秒一板连续 8 小时约 5.66 TB 十进制，尚未计副本和写放大。以实测压缩率低分位、并行备份读流、最长离线时长和峰值板速做压力回放。若存储不够，调整硬件、传输与经客户签核的保留范围，禁止临时丢证据。

容量预留 ≥ 在制板最坏剩余数据 + WAL 峰值 + 归档缓冲 + 安全余量。预测余量短于运维响应窗口预警，无法预留下一板即停收，写失败停路由。按原始图、NG、抽检 OK、过程图、标定标准件、训练集、审计分别登记保留期限、归档位置和删除审批。过期时同时核法务保留、模型与复判引用、备份可恢复性。回收只移除无引用文件或按批准策略生成不可还原说明，永久保留可解释的墓碑与审计，已过期数据不能再标可回放。

## 绑定、断网与证据

[站点 SQL](station.sql) 的 run.calibration 表示本次标定集合修订，head_binding.calibration 是其中各头的精确修订。按[机型矩阵](topology.md)在同一事务写 run、run_scope 和 head_binding。P06 逐项核对已签名配置和配方，SQL 用 1 上、2 下、3 双面校验集合包含关系。逻辑侧面必须有对应实际头。回放与仿真用清单内虚拟布局，绝不据此开启硬件。frame.slot 采用可逆规范键，内含 headId、side、FOV、slotId、触发代次及相位序号，同名上下槽不得覆盖。目标键同样包含面别。

head_receipt 为终态摘要，原始迟到消息另入设备记录。unit_exclusion 仅由批准的 D15 产生，每个受影响面各一行，引证同一标记。与 result 同事务封存。SQL 拒绝未齐面 Completed，不能证明实际标定、站点能力、任务齐全或结论正确。P05 另按快照核覆盖、必检状态、证据与全免检隔离，P06 再核物理许可。应用迁移须加入签发清单、计划明细、停用驻停证据和动作对账；不能给未知旧板补写“仅上侧”迁移默认值。

**本地与中心**　系统设置选“仅本机”或“本机＋局域网”。SQLite 始终先写，中心用 PostgreSQL，禁止多站共享 SQLite 文件。按结果、证据引用、fact、独立目的地 outbox 原子提交，未启用目的地不发消息。中心事务同时约束全局 event_id 与 (site_id,station_id,epoch,seq)，两键指向同一事实且原信封摘要相同才返回原回执，碰撞隔离，按站点代次的连续序号补洞。确认丢失重试不叠加产量。文件分块上传，验摘要后提交可见引用。重试带上限退避和抖动，按最老待传时长、条数、字节和磁盘余量报警，中心慢时隔离并限流。不得清理待传原件。MES 同步准入和事后上报分开处理，断线不得回放已过期的放行许可。

**备份与复原**　UI145 配本地目录、中心受管备份作业、周期、保留份数、空间线、最近成功和下次时间。SQLite 走在线备份 API 取一致副本，按相同水位打包对象清单、引用文件和配置，禁止单拷活跃 db。PostgreSQL 由中心作业做一致性备份，按恢复目标配置 WAL 归档。先写临时件、验摘要、隔离实例恢复并核外键、完整性、对象及投递游标，再标有效并按保留政策轮转。开机本地检查可读、可写、版本与异常关机，异常时只开诊断和其他获准非生产功能。复原先隔离设备及外发，复核未决动作和中心去重水位，不能重放设备命令。验收注入写满、拷贝中断、已收未回执和重启。

**NG 局部图**　记录原图摘要、原始坐标框、实取边界、上下文边距、像素类型、通道序、标定、side、FOV、Unit、检查键及处理版本。8/16 位无损 PNG，浮点高度、有效掩码、质量图按原位模式分块无损压缩并带尺寸、字节序与摘要。逐像素或位级解码比对，缩略图独立。后台有界队列持有租约到落盘核验，证据未可靠落盘不能宣告完成。磁盘不足先停非必需预览，必需写入受阻即限流并停止接新板，不覆盖待传数据。

## 断网补传的验收序列

站点拥有全局稳定的 stationId。中心按签发代次的受信站点登记取 site_id，搬站先对账再换 epoch，历史归属不改写。中心使用非分区去重表，双唯一键与原信封摘要、事实、收件回执在同事务。并发插入命中唯一冲突后重读两键，禁止仅凭插入失败回成功。投影按相同事务中的连续水位推进，已收但有缺口的后序事实等待补洞。已持久化收件和连续投影水位分别返回。过滤订阅另用自己的游标。站端保留至各目的地分别拿到持久化确认且保留期允许清理。

|从水位 40 顺序注入|核对结果|
|---|---|
|同代 42 先达，随后重连重送 42|一行、一收件回执，连续仍为 40，缺 41。不得用 MAX(seq) 代水位|
|41 达，回执在网络中丢失，原信封再来|按 41、42 各投影一次，连续到 42，第二次返回原回执|
|42 换事件号、原事件挪到另一序号、原双键改正文|三种都隔离并报警，不得覆盖或推进。两个键分别命中两条旧记录同样拒绝|
|重启进程，恢复旧备份，或发起新代|正常重启沿用持久化代次且不重复序号。恢复旧备份先隔离原写者，按恢复清单对账，核准切代后从 1 开始。仅本机模式按本地封存清单及恢复授权核对。中心启用时无法确认旧代不得自行另起代次|
|中心已收而 MES 无回执|两份队列各自计数。可查先查，目的地无幂等且不明时转人工核对，禁止因中心已收而代签 MES|

[验证用例](../audit/boundary-tests.py) 只测去重和序号语义，真实 PostgreSQL 并发事务、分区、断电和权限分离在 I03-B 与 G4 重放。

## 放行许可的提交边界

启用外键。pass_permit 的 (action_id,run_id) 以延迟外键引用同一 route_action，提交时必须存在对应的 Pass 请求。请求插入时验证同次运行、最新处置和许可。其他目的地不得消耗该许可。任一失败由 I03 回滚整笔，不能复用事务内的中间读回。P06 在同一事务记录动作关系、版次和 outbox；确认提交后才允许发往设备。动作处于 Requested 的重启对账与正常发送互斥。设备代次只能取当前实读，seq 在设备会话内由唯一分配者递增。SQL 唯一约束只查重复，实物、许可内容、实际先后与联锁由 P06/V10/H02 负责。

用 [database 测试](../delivery/check.py) 验证单独提交许可失败并整笔回滚、错误目的地、直接跳 Held、无证终结、旧序号、新许可及新请求、重测后旧许可失效。故障注入在内存 SQLite 上操作，实机断电和出口确认需另外执行。
