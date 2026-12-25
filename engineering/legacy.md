# 旧工程调查与独立实现依据

[研发入口](../README.md) · [统一契约](../design/contracts.md) · [导入与设计数据](import.md) · [元件库与建程](authoring.md) · [验证与发布](release.md)

**结论**　两套旧 AOI 与五个专项工程仅用于阅读、发现风险和设计独立测试。新工程按当前契约独立实现，禁止继承工程、链接旧源文件、引用原程序集或照搬未验证的算法和参数。优先验证存储原子性、变换方向、FOV 覆盖、定位失败隔离、草稿撤销与合并。

## 样本与可信度

本次在 Windows 本地只读检查。旧工程中的 D01 指整板定位，现行 D01 只负责元件定位，整板配准归 V02。新场景编号见[2D 场景卡](../vision/two-d.md)，不能根据编号迁移判定规则。A 指 `D:\Asun\PCBA AOI`（该目录无法解析 Git 仓库）。B 指 `D:\Asun\PCBA AOI-next`（main，HEAD `fa4afb7fe982471cae4616b082f41d0dc540e7d7`，另有三份未跟踪的历史审核 Markdown）。下文路径相对相应根目录。历史审核用于找线索，本次复核以只读代码为准，文末隔离实验沿录自旧版调查。未审查 AsunImage 内部，未构建或启动整套旧应用，未连接硬件。

|口径|A|B|
|---|---:|---:|
|src 下 csproj / 主 sln 中路径以 src 起始的 csproj|156 / 153|35 / 35|
|src 下 cs 文件，含检入的生成文件|3,506|298|
|HMI 或 App 的直接 ProjectReference 文本条目|78|18|

统计排除 bin、obj、Generated 目录及外部封装，排除 B 的 legacy 和 tests。引用按项目文件内显式 Include 统计，不做条件求值。此处衡量调查范围，项目数与行数都不能说明生产能力。B 的 `README.md` 第 11–19 行还描述仅留 AsunImage 的迁移阶段，实际 `Aoi.Apps.sln` 第 82–85 行已列 App、Runtime。新入口必须和任务表、项目清单同一次评审，构建或路由变化时核对入口路径。

## 从现场错误逆推新约束

|实际证据与边界|可导致的问题|新工程必须通过的反例|
|---|---|---|
|A `src/Apps/Aoi.Hmi/Aoi.Hmi.csproj` 22–53 同时引用 VisionHost、DataService、标定、采集、光源适配、回放模拟。`src/Apps/Aoi.Orchestrator/InspectionPipelineExecutableComposition.cs` 29–51、164–231、291 起并列路径配置、参考故障注入、消费关系注册与运行依赖|装配、工程验证、生产入口容易互相牵连。引用本身不能证明 HMI 直接下发硬件指令|U01 不引用设备或视觉实现。关闭、阻塞、重启 WPF 不改变在检板状态。生产组装清单找不到仿真驱动|
|A `src/Product/Aoi.Npi.Application/NpiRecipeMergeConflictHandler.cs` 18–32、53–80 将新冲突放到局部新实例，返回冲突后原实例字典仍空，后续提案从原字典查。141–163 的接受和移除也没有持久化新实例。在 Product、Apps、Ui 搜索未见该类外部调用|即使将来接入，检测到的冲突也无法在同一对象继续提案。不能据此声称生产现场已出现事故|P04 在本地持久化冲突，退出重启后仍可裁决。重复提交同一请求只采纳一次。无共同基线的修改拒绝自动合并|
|A `src/Aoi.Npi.ParameterRecommendation/InMemoryRecipeHistoryProvider.cs` 14–24 无参构造默认含样本。这里只能证明该类型行为|演示历史若误入推荐会形成虚假经验|P03 的生产候选只接受可追至已批准版本和实际样本的统计。空库返回无历史，演示源不能通过装配检查|
|B `src/30-ui/Aoi.Ui.Workspaces.Engineering/EngineeringWorkspace.cs` 20–22、5982 起、6315 起、9701 起在同一 10,384 行文件持有 Session、网格、视口并处理导入、试跑、模板|窗口生命周期与草稿、重算和撤销耦合|关窗重开可恢复同一草稿。迟到的试跑结果带原修订号，不覆盖新结果。测试可在无 WPF 进程内执行整个建程命令|
|B `src/20-engine/Asun.Board.Import.HostBridge/Asun.Board.Import.HostBridge.csproj` 14–35 直接取 legacy 的 Debug DLL 并以 Debug 构建旧 Host。`src/20-engine/Asun.Board.Import/CadImportService.cs` 31–70 用路径特征猜格式，包括目录名含 odb|开发机导入成功不保证交付可用，猜中扩展名不保证图层语义|P01 只加载已批准的解析器制品。在无旧仓库、无调试输出的干净主机验证格式样本。含 odb 字样的空目录不得生成产品|
|B `src/40-product/Aoi.Product.Programming/ReimportDifference.cs` 5、71–86 首次比较限增删，再导入因对象缺 ID 保留原板并返回解析结果|解析成功易误作更新成功，原位号移动或变更封装可能漏报|P01 分开呈现解析、差异待决、应用成功。P03 逐字段合并，变更坐标即使 RefDes 未变也使关联验证失效|
|B `src/50-apps/Aoi.Runtime/Program.cs` 16–44 设置模拟模式，读取 3 个 FOV，固定 U1。`src/50-apps/Aoi.DataService/Program.cs` 9–13 普通入口打印 skeleton 后退出。`src/20-engine/Asun.Vision.Surface3D/HeightMapService.cs` 11–49 提供合成平面、稠密数组和灰度缩放，明确未接硬件|应用能运行、具备数据类或合成高度均不能证明整机能力|P05/P06 追踪真实触发、面别和标定，Live 启动无驱动即停。仿真高度不得写入量产记录|
|B `src/40-product/Aoi.Product.Production/ProductionRunService.cs` 38–85 定位失败停止下游值得保留。循环内仅在查到 CAD 时更新共享当前坐标，查不到时此处未清空|若下游直接取此值，可能把前一器件位置沿用到缺资料器件|每目标独立不可变上下文。前一个已定位、后一个无 CAD 时后者必须产生独立阻塞依据，互换顺序结果不变|
|B `src/40-product/Aoi.Product.Review/EvidenceReviewService.cs` 11–53 有证据展示模型和带操作者校验的副本改判，单个可空审计字段不能表达多次仲裁|仅凭该模型无法保证多站一致、保留全链|P07 不回写机器结论。双站同时提交时可查原始结果、有效处置和冲突，且重复导入无重复计数|

## 两套旧 AOI 可转化的测试

1. **I02 验证内容寻址存储**。A `src/Asun.Data.Cas/Asun.Data.Cas.csproj` 3–8 只引用同级 Asun.Data.Contracts。`FileSystemCasStore.cs` 69–154 先暂存再验证，持锁发布并处理同内容重写，156–170 可复核。I02 自行设计暂存、校验、发布及恢复，旧契约不进入新业务。必须补同对象并写、进程在文件移动与元数据完成间终止、数据库事务回滚后孤件、保留锁与删除竞争、磁盘满和长路径测试。未证明原子可见性和保留策略前，不得据此签发证据存储能力。
2. **V02 验证仿射运算**。A `src/Asun.Vision.Stitching.Core/AffineTransformMath.cs` 5–75 提供复合、逆和角点/中心残差。`src/Asun.Vision.Stitching.Contracts/StitchingContracts.cs` 27–29 给出六系数次序。Core 工程还引用 Aoi.Contracts.Validation。V02 从坐标定义独立推导复合顺序、逆变换及残差，显式校验帧名、镜像、长度单位及像素中心。几何测试通过后另做栅格覆盖和最终检测等价测试。
3. **定位与覆盖失效**。A `src/Asun.Vision.CoveragePlanning/AnalyticPlanner.cs` 9–85 的禁区、标定有效域、缺口说明可用于设计 P03 的选视场反例。4096 等上限须按实板预算重算。A `src/Asun.Vision.Calibration/CalibrationImpactAnalyzer.cs` 17–66 区分图无效、预算超限与取消，适于 V02 失效通知。B `src/20-engine/Asun.Inspect.Placement/D01BoardLocateItem.cs` 298–355 有剔点歧义与退化检查，`tests/Aoi.Tests.Unit/D01StaleBoardTransformTests.cs` 21 起有清除旧变换的用例。重做多解、过短基线、尺度、独立留点和同一 Mark 多候选实验，不能沿用阈值。
4. **硬件按型号筛选**。A `src/Asun.Vision.Camera.Mvs/MvsFrameBinding.cs` 18–46 区分连接代次、触发计数与时间戳。`MvsSdkRuntime.cs` 11–25、109–140 处理 SDK 身份、枚举和错误归一。`src/Asun.Vision.Lighting.Adapter.Opt/OptTiming.cs` 4–27 转换脉宽/延时。运动控制卡和相机尚未定型，按品牌、固件、位宽和读回能力在 H01 独立编写适配器。拔插、计数器翻转、丢帧、错通道和示波器实测不通过则该硬件能力不启用。
5. **业务取交互与边界**。B `src/40-product/Aoi.Product.Programming/ProgrammingEditHistory.cs` 10–29、64–90 的批量单步、分叉后清 redo、历史截断可保留。撤销值用稳定 ID 和可序列化补丁，避免将闭包直接当成持久化历史。B `src/20-engine/Asun.Backends.Onnx/OnnxModelRunner.cs` 59–80 有推理会话调用，118–139 有布局推断。V07 仅参照输入布局测试，部署必须由模型清单指定每一维语义，用已知输出样本比对目标运行时。

## 五个专项参考工程的核对记录

这些路径仅用于本地审查。新开发机、构建机、离线笔记本和现场电脑均不需要它们。锚点按本次读到的磁盘文件记录行号和 SHA-256 前 16 个十六进制字符，供版本定位。部分仓库存在未提交内容，不能只依赖 HEAD 复原现场。代码发现限于相应文件，未经整套工程运行验证。下列复验由新工程自行生成输入并独立计算真值。

|索引与本机目录|版本线索|只读参考范围|新实现责任|
|---|---|---|---|
|R1　`D:\Asun\AsunParser`|HEAD `7d3d682b0ddd4bbb13b098c4f4e4c8cec1108a73`|四类板图文件、层语义及区域覆盖。measure 下同名副本内容不同，不能混用|P01 解析、V02 坐标、V03 区域生成、P03 覆盖预览|
|R2　`D:\Asun\measure\AsunMeasure`|HEAD `aace28a5d8f1b8363f58b950359a9ce60073269e`|测量模板试算、推荐采纳、恢复原值|P03 草稿与推荐，U01 展示，P04 验证发布|
|R3　`D:\Asun\PCB-main\docs\references\project-snapshots\DZ-XVision\20261004\original\DZMES`|所属仓库 HEAD `7b8c70c45611380bdfde185659f84ce2779b63d9`|条码校验、结果和附件交互。快照日期不能证明接口仍在使用|P09 对接客户接口，P06 按有效策略执行，P07 保留复判事实|
|R4　`D:\Asun\ROI和深视激光控件\Asun_ROI`|HEAD `916989a05fb73de0992c3220aca041044205c063`|交互编辑、预览取消、过期结果隔离|V09 视口，P03 编辑命令，P05 试算|
|R5　`D:\Asun\大图拼接测试20261014\大图拼接测试`|本目录未识别到 Git 版本，按文件摘要定位|镜头校正、平台位置标定、瓦片拼接|V02 标定与坐标，V09 显示，V01 原帧与有效域|

### R1　导入应验证几何及检测覆盖

`PCBParser/AOI/Runtime/ParsedBoardRegionMaterialization.cs` 第 40–52 行（`742230C0ACE3F2BC`）区分逐对象覆盖、按顺序合成后的覆盖和有意排空的层。保留了所选图层、期望特征数为零时也可能返回几何完整。新入口分别显示“文件已读”“图层已解释”“应检区已覆盖”。允许合法空层入草稿，禁止用空层证明必检位置已经覆盖。P01 输出带来源、图元次序、极性、单位和孔洞的中立几何，解析接口禁止携带 HALCON 对象。V03 在需要的分辨率和局部原点上生成区域，复核变换回板坐标后与设计的偏差。

|代码锚点，均在 PCBParser 下|发现与风险|新工程复验输入及通过条件|
|---|---|---|
|`Gerber/Parser/Gerber_RegionBuilder.Rasterize.cs` 79–95，`261DBD3EB9F91ADE`|轮廓成区前存在有效性检查。若仅按极性分组，重叠区的后续重绘会丢失|按文件顺序画 10×10 mm 实心框，中心清除 4×4，再在其内重画 2×2。矢量面积 88 mm²，中心存在，清除环为空。交换后两步应为 84 mm²。另给退化轮廓，定位到源记录|
|`ODB++/Parser/Odb_LayerPolarityRegionHelper.cs` 19–46，`C3653C9BFDF3876F`|负层以 profile 为边界取差，缺 profile 返回失败。若忽略失败，可能被当空层|20×10 mm 板框内仅有 2×3 mm 正几何，负层期望 194 mm²。移除 profile 后应列出缺失边界，禁止用包围盒猜测。重复 step 分别保留实例键|
|`IPC2581/Parser/Ipc2581_RegionBuilder.Rasterize.cs` 16–42，`807F1186EFEE7D8A`|边界与孔洞需要共同解释，直接填满外轮廓会污染焊盘面积|10×6 mm 外框减 2×1 mm 内孔，检查 58 mm²、孔中心为空。绕非原点旋转并阵列两份，分离实例总计 116 mm²，孔和实例来源可追|
|`DXF/Parser/Dxf_RegionBuilder.cs` 104–177，`DF3207E8CD10E58D`|单位转换、Y 方向及孔洞处理可能与视口重复执行|同一非对称带孔图分别以英寸和 mm 表示，1 英寸边长均为 25.4 mm。核三角点、孔心和底视方向，逆变换回原点。缺单位时需确认后方可应用|

上述面积是真实矢量值。栅格检验另按像素中心约定、边界采样规则和像素尺寸生成独立预期，禁止要求任意角度的离散图恰等于连续面积。选定铜层与 CSV 位号表后，加入缺料号、同位号换封装、移动一颗元件、仅图层变化四例。预览按来源与面别列差异，相关 ROI、覆盖与验证随变更失效，未决对象不能自动写入已批准元件库。

### R2　建议值和当前值必须可区分

`AsunPlatform/src/Asun.App.WinForms/Forms/MeasurementSettingForm.TemplateEditor.cs` 464–568、618–698、749–874（`1FB3618D774A15D6`）对照程序修订、模板、源帧和图像摘要，显示建议与有效值，包含按语言分支设置按钮文字的做法。只采纳前者的交互经验。WPF 用资源键，语言包放在程序外，禁止沿用 WinForms 窗体、硬编码三语分支或插件。

复验时给修订 8 的 C1 启动试算，依次切换到 C2、同名不同图、修订 9，再让旧结果返回。三次均不得覆盖现值。重新试算后，界面并列草稿原值、建议值与受约束后的试算值，按“采纳建议”仅生成一个可撤销草稿变更。撤销恢复原值与绑定，量产快照不变。按钮状态由命令是否适用于当前选择决定，不能把迟到结果默认为已采纳。人工接受 OCR 误报只更新处置，加入候选样本、审样、训练、锁定回放与审批独立记录。

### R3　条码业务结论与发送结果分开

`DZMES/MES.cs` 240–258（`4BAF7291BC06F98F`）的 JCode 在非异常的校验拒绝时同样返回 0，另设 isCanCode 为假。303 行路径条件用“非空引用或非空字符串”，对 null 与空串都成立，所见块为空，不能仅由该行推断实际上传了空文件。`DZMES/C_MES.cs` 1854–1949（`578D9D36CE5C5389`）分别检查请求错误与返回业务状态，部分错误路径可能包含原始报文。禁止复制现场地址、账号、配置、完整报文日志或把返回整数当作通行许可。

|隔离模拟服务输入|通过条件|
|---|---|
|传输成功，业务拒绝。下一块同码板超时|首板明确拒绝，次板为未知。拒绝不能降级成断网放行，前次许可不得串板。客户禁用、可脱网和必须联机三种策略各重跑|
|远端已收，响应丢失，重启后重放|按稳定事件键核对回执。支持幂等时重发仍入账一次，无幂等且结果未知时先查证或人工核账。原判与复判分事件关联|
|无附件、文件不存在、附件上传成功但结果失败|每项按所签协议独立验证，必需附件缺失不能标记完成。日志只留事件键、阶段、脱敏错误和耗时|
|局域网库与 MES 同时离线，随后先恢复库|两者均不得挡登录。SQLite 本地持久化后按序补交 PostgreSQL，远端确认后标记已同步。MES 仍按自身策略显示“已脱离 MES 环境运行”或限制生产。重新上线不合并两类回执，不能用本地失败时的内存队列承诺已保存|

### R4　拖动时看最新试算，松手后只提交一次

`Commands/RoiRecipeCommandPlanner.InteractionPreview.cs` 28–130（`C38D0498714E8F74`）区分交互预演与命令。`Engine/RoiEngineSession.MeasurementPreview.cs` 50–103（`92666E19D5AC1816`）可参考取消与资源释放。`Interaction/RoiPreviewAdmissionState.cs` 130–196（`0EDC837F6D035789`）核预览序号、会话代次、运行修订及画布变化。即使请求已取消，原生计算仍可能迟到。

在同一影像上绘制旋转矩形，依次拖中心、边柄、角柄和旋转柄，再改检测阈值。人为让第 3、1、2 次试算按此顺序返回，最后只能显示第 3 次。切换上下相机、曝光槽、检测项、草稿修订及关闭视口后重复，旧图层不得落入新视图。拖动中的中间帧允许合并，松手在最终几何上试算，整次手势撤销一步。Esc 恢复原几何并清旧结果。记录预览延迟、丢弃次数、原生对象与图像租约回收、并发量产 P99，试算不得写入正式结果或 SPC。

### R5　拼缝观感与物理精度分别验证

`src/Stitching.Workbench/LensCalibrationEngine.cs` 112–153（`5B6A1B9A699644CC`）区分拟合与留验图、姿态及覆盖。`src/Stitching.Workbench/StagePositionCalibrationBuilder.cs` 68–89（`0B1F53927B44DB5B`）计算 RMS 与最大残差，以同一上限比较。若所有残差非负，最大值通过便隐含 RMS 通过。新报告分别列拟合与留验误差，两类限值由误差预算确定，禁止把一次拟合当独立验收。`src/Asun.Vision.Stitching.Halcon/HalconStitchPlanProducer.Blend.cs` 34–102（`B32815227A0A38F3`）在像素循环中进行大整数权重运算。其成本需要测量，不能据文件名假定整段已受原生加速。

复验采用已知畸变网格与 2×2 FOV，四帧交叠处放置一颗跨缝元件，邻区放一处无有效来源的孔洞。分别注入曝光差、整帧缺失、反向平台偏差和局部坏点。测独立角点与中央点误差、拼缝亮差、漏盖面积、峰值内存与瓦片 P99。换拼接顺序后同一物理对象只计一次，孔洞标无效。点选拼接图必须能回到原始帧、有效掩膜及对应变换版本。显示羽化不能制造可测像素。单帧覆盖不足时按计划取已验证的多帧证据或标明不可测。

## 七个参考工程的共同退出条件

1. 检查解决方案、项目引用、源链接、构建目标与打包清单。禁止从上述七个路径或旧发布目录取 DLL、源码、项目、配置或资源。用户指定的现有视觉封装及本机安装的正式依赖按[运行环境](../vision/runtime.md)办理，不能借旧应用目录解析依赖。
2. 在缺少七套参考目录的主机上，以新仓库和正式依赖完成还原、构建、离线建程与固定样本回放。记录输入摘要、独立真值、实际输出、误差及对应程序版本。测试预期不能直接取自旧项目输出。
3. 先证明功能及异常闭环，再在目标硬件上验节拍、资源与断电恢复。任何旧工程的历史实验都不能把新模块标记为已实现或已验证。

## 附录　旧版隔离实验原始记录

以下为只读调查留存。所述链接和构建仅描述当时临时探针，不属于新工程开发步骤。

在新工作目录的临时工程使用 SDK 10.0.405、net10.0、Release、隐式 using、可空启用，清空 NuGet 源。只读链接 A 的 `src/Asun.Data.Cas/*.cs`、`src/Asun.Data.Contracts/*.cs`、`src/Asun.Vision.Stitching.Contracts/*.cs`、上述 AffineTransformMath.cs 和 B 的 `src/20-engine/Asun.Inspect.Placement/D01FitGeometry.cs`。作为同一探针程序集编译并运行成功。未引用两套解决方案，也未执行旧仓库脚本。该实验没有验证原项目分程序集兼容性。

|输入及复测步骤|旧版实验输出|据此允许的决定|
|---|---|---|
|全新临时目录，FileSystemCasStore 上限 4096 字节，数据 `01 02 03 04 05`，application/octet-stream，按实际摘要和长度 PutAsync 两次。OpenExisting 后 VerifyAsync。再用 64 个 0 作预期摘要写入|两次 Accepted 为真，ReusedExisting 先假后真。重开验证真，错摘要拒绝并返回 HashMismatch|新实现应另做并发和断电实验|
|Compose(after, before)，before 沿 X 加 5，after 为 `(0,-1,1,0,3,4)`，点 (1,2)。最小行列式绝对值 1e-8，另测四个线性系数全 1|得到 (1,10)，逆后 (1,2)，奇异矩阵求逆返回假|可作新实现的已知输入测试|
|B D01FitGeometry.IsDegenerate，最短基线参数 0.05。依次输入单点、重合两点、共线三点、(0,0)/(1,1)/(10,0)、(NaN,0)/(1,1)|依次为假、真、真、假、假|该函数本身不拒绝单点与 NaN。先检有限性和模型要求的点数，再检分布。不能据单函数实验推断整条定位链会接受这些输入|

复测先核对三个主文件的 SHA-256 前 16 位，依次为 FileSystemCasStore `50D23FA06BBDDCEB`、AffineTransformMath `AF9DEF19D7A2043E`、D01FitGeometry `5FB5E62A9173B167`。新实现记录输入文件摘要、依赖、独立构建结果及实板差异。只保留通过门槛的一套实现，历史实验不提升新工程的实现状态。

### I02 第二轮独立程序集复测

调查时为考察程序集边界，将 A 的 Asun.Data.Contracts 与 Asun.Data.Cas 分别作为程序集，在独立临时目录保留原工程的程序集名称、目标框架、友元与项目引用，链接原始根目录各自的 `*.cs`。显式打开 ImplicitUsings、Nullable 和 TreatWarningsAsErrors。独立 .NET 10 控制台只引用 Cas 项目，SDK 10.0.405，清空 NuGet 源，Release 运行三轮，每轮使用不同的全新本地卷目录。三轮结果一致。

- 构造 1,048,576 字节数据，第 i 字节为 i mod 251（i 从零起）。FileSystemCasStore 上限 16 MiB，MIME 为 application/octet-stream。单实例 8 个 Task 各用独立 MemoryStream 调 PutAsync 写入同一内容。8 次均 Accepted，7 次复用已有内容，objects 下递归计数为 1。
- 依次将预期摘要改为 64 个零、缩短输入 1 字节、传入已取消的 token。三次分别得到 HashMismatch、LengthMismatch、Cancelled。以 OpenExisting 重开，OpenReadAsync 读回摘要相等，VerifyAsync 有效，staging 遗留文件数为 0。
- 此结果只覆盖旧临时实验的单实例并发行为，不能作为 I02 引用原程序集的依据。注意原 PutAsync 要求预期摘要和长度已知。来源只提供流时先由 I02 有界分块暂存并取得摘要，再以独立可重读流提交，评估二次 IO 和峰值空间。若不符合节拍，改造为单次写入加封存，并复跑以上等价用例。新站的对象布局、权限、保留策略、并发进程互斥与故障恢复仍须另验。
