# 执行边界与算子核验 · V03

[项目入口](../README.md) · [统一契约](../design/contracts.md) · [成像与几何](geometry.md) · [2D](two-d.md) · [3D](three-d.md) · [策略与验证](decision.md) · [性能验证](qualification.md) · [能力快照](../design/capability-snapshot.md) · [原生探针](operator-probes.md)

适用 V01、V02、V03、V04、V05、V07 实施者和 P04 兼容检查。先查运行环境，再用经批准的样本运行最小算子链。本文的算子名指 HALCON Operator Reference 符号，参数表给的是**离线起始试验**。任何现场阈值、精度、授权及硬件可用性均须取得独立证据。

## 0　能力和探针门禁

在线按每头[实读能力](../design/capability-snapshot.md)绑定，离线按文件布局和档案条件核验，不启动设备。系统不写死相机像素档位。按实际尺寸、位深、通道、步幅和算子约束检查图幅、有效域和[资源预算](../performance/adaptive-profiles.md)。V03 按 [OperatorProbeReport](operator-probes.md) 核实本环境实际调用的算子及组合链。未验证只拦截依赖它的执行与资格，不阻断无依赖的编程、查看或独立二维检查。已签程序中的必需节点不可绕过。

## 1　候选基线与反例

|事实来源|核对结果|决策|
|---|---|---|
|原蓝图物理页 16–20、45–48|按 HALCON 26.11 列算子家族，部分为通配符或策略名，未绑定本地程序集|不从标题推论已安装版本。每条流水线以可分发的确切版本和独立测试冻结|
|旧 next 的 `src/20-engine/Asun.Backends.AsunImage/bin/codex-validation/Debug/net10.0-windows/AsunImage.dll`|只读元数据，文件和程序集版本 24.11.1.0，SHA-256 `964cf7cd271fcabfefdf0fee847f078dce0fbeb8b9b72e9634b276f89269aed9`。公开类型 `ImageLibDotNet.Cv2`。同项目其他输出可能同版本异哈希|仅为本次签名查证样本，不能复制调试产物进产品。新站选定受控构建后重新取证。别名 `using cv2 = ImageLibDotNet.Cv2;`，加 `using ImageLibDotNet;`。不引入第二套视觉后端|
|本机环境|检查时未见 HALCONROOT，默认 MVTec 目录有 DeepLearningTool-26.03 和 GevStreamingFilter。没有用目标原生库、目标设备跑通探针|原生版本、部署依赖、SDK 和实际授权组合保持待核。DL 工具版本不作为 HALCON 版本|
|[24.11 官方索引](https://www.mvtec.com/doc/halcon/2411/en/index.html) 与 [26.11 索引](https://www.mvtec.com/doc/halcon/2611/en/index.html)|在线 24.11 参考页标注 24.11.3.0，26.11 页为 26.11.1.0。与上述 24.11.1.0 托管样本也有补丁级差异|仅核验已查阅页面，发布须归档目标对应参考页、补丁差异和同组输入的对照报告，不凭版本接近豁免|

实查版本差异与容易写错的调用如下。

* [24.11 拟合](https://www.mvtec.com/doc/halcon/2411/en/fit_primitives_object_model_3d.html) 对比 [26.11 拟合](https://www.mvtec.com/doc/halcon/2611/en/fit_primitives_object_model_3d.html)。前者默认 primitive_type 为 cylinder，后者列出 cylinder 和 sphere，后者文档有 plane_point、plane_normal 等约束。两版均说明平面使用不同 fitting_algorithm 结果相同。必须显式指定 plane，在拟合之前自己选内点。
* [24.11 查询](https://www.mvtec.com/doc/halcon/2411/en/get_system.html) 和 [26.11 查询](https://www.mvtec.com/doc/halcon/2611/en/get_system.html) 都有 file_version。后者列出 nvrtc_version 等新增查询，旧版不能照搬。版本探针用共同子集。旧 PCBA AOI 的 `src/Vision/Aoi.Vision.Performance/HalconPerformanceConfiguration.cs` 中 use_gpu、gpu_device 未见于 [24.11 set_system](https://www.mvtec.com/doc/halcon/2411/en/set_system.html)，thread_pool 文档为 'true'/'false'，不能把 'number'、两倍 GPU 核心线程数或吞错返回 (false,0) 迁入。
* [24.11 设备筛选](https://www.mvtec.com/doc/halcon/2411/en/query_available_dl_devices.html) 的 GenParamName 列 ai_accelerator_interface，[26.11 设备筛选](https://www.mvtec.com/doc/halcon/2611/en/query_available_dl_devices.html) 列 ai2，不能跨版本照填。两版 [24.11 推理](https://www.mvtec.com/doc/halcon/2411/en/apply_dl_model.html) / [26.11 推理](https://www.mvtec.com/doc/halcon/2611/en/apply_dl_model.html) 的动态授权候选也不同，后一版列有 Data Code。24.11 的 DLSampleBatch 不足 batch_size 时补齐整批，内存仍按整批计。
* 两版 [24.11](https://www.mvtec.com/doc/halcon/2411/en/measure_pairs.html) / [26.11](https://www.mvtec.com/doc/halcon/2611/en/measure_pairs.html) 都提示 measure_pairs 忽略图像 domain。把矩形/弧带的采样足迹与有效区求包含关系，不能靠 reduce_domain 避开坏点。
* next 上述后端目录的 AsunImageShapeMatcher.cs 可借鉴缩域与裁剪偏移分流。AsunImageHImageBridge.cs 可借鉴按步幅拷贝与格式分支。AsunImageObjectModel3dOps.cs 内 FitPlanePrimitive 有异常后返回空参数或 NaN 仍成功的路径。VolumeRelativeToPlane 调用前还必须核验面片。仅参考设计，独立实现并先跑本指南负例，禁止引用旧工程或继承旧程序集。未改动旧工程或扫描封装源码。

## 2　站点能力矩阵

[118 项算子与签名核对表](operators.csv)按 operator 关联本文和几何、2D、3D、AI 专篇。managedSignature 来自上表调试 DLL 的公开元数据，module2411 与 dynamicByUsage 分别取自各算子 24.11 官方页面的 Module 和按用途动态授权说明。后者列出涉及的模块，不表示任一个模块就能满足任意任务，也不表示全部同时必需。例如 train_dl_model_anomaly_dataset 的动态条目包含 Deep Learning Professional，不能仅凭 Foundation 通过训练预检。nativeProbe 全部标为未运行。

本次将 118 个托管签名与 24.11.3.0 官方静态 C# 签名核对，统一 Cv2 与 HOperatorSet 类型名并忽略空白后，方法名、参数、顺序和 out 标记一致。再按表生成 118 个仅转发参数的静态 C# 方法，使用 .NET SDK 10.0.405 的 Roslyn、Microsoft.NETCore.App.Ref 10.0.16、表中调试 DLL 编译为类库，退出码 0。此结果只证明方法、大小写、参数顺序与托管类型可编译，未加载原生库或执行算法。后续在 V03 CI 中以 operator 为键，逐项从受控程序集公开静态方法读取名称、返回类型、参数类型及 out 标记，对不兼容项阻断，参数名变化进入人工审查。编译试件仅从受信任元数据生成，禁止直接执行外来 CSV 里的表达式。随后在冻结的站点宿主执行最小样本，独立保存探针日志。

在隔离视觉进程作启动自检。I05 校验发布包及信任策略，V03 只消费允许列表。每站记录 OS、架构、.NET 实际运行时、托管文件标识、原生库加载路径和文件标识、get_system 的 version/file_version、图像尺寸上限、驱动、加速设备及算子自检输出。若无法建立运行时，进程向 Station 报错误，不让主界面绑定本机 DLL。授权仅保留需要的能力结果与检查时间，避免输出文件内容、主机标识和完整授权信息。

|文档 Module 栏，取 24.11 代表算子|最小功能探针与预期|缺失时停用范围|
|---|---|---|
|Foundation · gen_image1 / mean_image / dyn_threshold|用有行尾填充的 8 位斑点与反极性斑点，按行去除填充，紧排后交 gen_image1，校验掩膜、面积、边界与回读值|本后端及依赖它的任务|
|Calibration · find_calib_object / calibrate_cameras|持有已标注标定板图、几何文件与留出点，检查像素和物理残差|建标定与依赖相应校准转换的量测|
|Foundation · crop_rectangle1 / zoom_image_size / mult_image|[裁剪和还原](geometry.md)用奇偶图、非零原点和遮罩。按[图像配方](recipes.md)核对三通道归一化、除零、负差和浮点结果|高速定位、颜色与纹理|
|Matching · create_shape_model / find_ncc_model|非对称模板和双峰图，核验原点和候选数|需要匹配的定位/外观|
|1D Metrology · measure_pairs|已知间距条纹，正反扫描、空组|卡尺|
|2D Metrology · edges_sub_pix / apply_metrology_model 对应链|阶跃边和缺边，检查拟合和拒判|亚像素与量测模型|
|3D Metrology · xyz_to_object_model_3d / fit_primitives_object_model_3d / create_structured_light_model|解析平面、带洞阶梯、与目标投影器匹配的完整条纹序列分别试验|按三条链分别记录，不能由点云成功推断解码成功|
|Data Code · find_data_code_2d，OCR/OCV · apply_deep_ocr|指定码制已知字节、正反字与混淆字。绑定识别字典与模型|分开管理读码、字符识别。一维码单列核验|
|V07 训练、推理与部署|按[模型闭环](../ai/lifecycle.md)分别查对应算子、模型权重、设备插件和运行环境|不能由训练端可运行推断现场推理与分发权|

Module 栏仅为核对入口。用户已有 HALCON 及 DevExpress 授权，采购不作项目门槛。只核目标站实际运行、加速、并发和部署能力。上表每个探针用相同目标部署包在干净工控机重复。能力记录分“未核验、可用、不可用、已过期”，未知或过期禁止用该环境签发依赖它的资格或启用对应计划。运行中失去必需能力先停止接新板，当前未完成的检查作为运行失败处理，不能折成正常缺陷。

### 编译前核对像素类型

托管签名里的 HObject 无法表达像素范围、通道和坐标。V03 按[算子表](operators.csv)所列 24.11 文档建立准入表，P03 在编译有向图时逐边检查，V01 在收帧边界核实原始布局。下表给出本项目采用的输入子集。实机还要用目标补丁、处理设备和真实样本核查。

|节点|采用的输入|易错点和最小试验|
|---|---|---|
|create_shape_model / find_shape_model，find_ncc_model|首轮单通道 byte 或 uint2，建模与查找的通道、量化、尺度一致|real 型预处理不得直接连模板。用同一块含黑白阶与小对比边的裁片建模查找，再换位深测试能否拦截|
|measure_pairs，edges_sub_pix|单通道 byte、uint2 或 real|卡尺 measure_pairs 忽略图像 domain。采样足迹先避开无效区，做一条跨孔伪边试验。边缘门随量化和噪声重新标定|
|compare_variation_model|单通道 byte、int2 或 uint2|图像尺寸、类型、坐标和训练域与模型一同检查。用同图平移 1 px 证明配准不良可产生双边变化|
|trans_from_rgb，hsv|按 D13 选择同一有效域的三平面 real，各在 0–1|使用已校准真彩。三路不同灯的灰度合成不继承色相含义|
|apply_deep_ocr|单或三通道 byte|算子内部负责模型预处理。用彩色小字、单词空窗、两词窗检查输出路径。禁止把已标准化的训练张量传给此算子|
|find_bar_code，find_data_code_2d|单通道 byte|彩色或高位深原图须显式锁定通道与量化。标准码质样板按同一光学链复核|
|decode_structured_light_pattern|首版同尺寸同位深单通道 byte 或 uint2 有序数组|用同一平面改变一张的位深、位置、图案序号或方向，确保解码前拒绝错误序列|

要求 byte 而上游为 real 或高位深时，按[配方](recipes.md)显式登记类型转换、固定黑白位、四舍五入规则、越界与饱和掩膜、授权适用范围。例，右对齐有效 12 位、黑白位为 0 与 4095，合法值按 `floor(255 × value / 4095 + 0.5)` 量化，0、2047、2048、4095 分别得 0、127、128、255。越界编码先报异常，不能静默截断或按当帧极差拉伸。留原图，按新量化重验细边、OCR 与等级。对每帧每种转换只算一次，键还须含源槽、变换、输入域、转换版本和范围。仅缩放灰值不保证改变像素类型。未登记的转换或字典辅助接口先由 V03 补签名与运行探针。

## 3　接口、进程和对象所有权

以下均是实现内部角色，外部合同以[统一契约](../design/contracts.md)和模块卡为准。

1. P02 提供版本化策略模板。P03 把位号语义编译为带坐标的几何输入、算法标识与已校验参数。P05 保存业务判定规则，向 V 层仅传通用任务和对象键。V03 包装初始化、图像转换、受控算子调用、句柄及诊断。V02、V04、V05、V07 通过 V03 的 IOperatorSession 组合类型化操作，只有 V03 后端能引用 AsunImage。跨节点暂存只用 V03 签发并核验执行代次的内部引用，同一 Worker 内复用原生数据，不重复序列化整幅图。不要让 V03 反向引用调用方或知道封装名、焊盘、缺陷字典。
2. 包含算法 ID 与版本、输入槽类型/必需性、参数约束与单位、结果形状、所需模块、最大像素/点数、可重入性、临时字节估算、模型和标定内容哈希的清单，先编译静态执行计划。拒绝未知算子、重复键、环、单位不兼容、引用不存在、超预算以及 32 位尺寸乘法溢出。未通过时返回节点路径、期望值和实值摘要，不能在生产边执行边猜测。
3. 入队时固化 RunId、任务键、FrameSet、配置版本与截止时间。V01 拥有采集缓冲，消费者仅借只读租约，跨进程用经核准的数据描述符和有界共享缓冲或文件，验证槽代次、长度、来源及哈希。等待超时不能让生产者覆盖仍被读取的帧。进程死亡先确认退出再回收其租约，重启更换代次。绝不传 HObject、HTuple、裸指针或窗口句柄。
4. 每个节点局部 using/finally 管理图像、区域、XLD、元组和句柄。输出拷贝为稳定数值、轮廓、掩膜或证据引用后逆序释放。显式创建的模型句柄只由所属包装器按版本文档清理一次，典型对应 clear_shape_model、close_measure、clear_metrology_model、clear_object_model_3d。持有对象式封装的句柄与自行清理的静态调用不得混用所有权。借用方不能关闭共享缓存。
5. 缓存键用算法版本、设备能力、标定版本、图像尺寸/类型、变换版本、模板与编译参数摘要。仅对已证实可并发只读的模型共享。校准数据、测量结果会回写的 metrology、结构光解码等按执行槽独占。发布新包时预热、在换板边界原子切换，旧快照待引用归零退出。缓存按实测峰值字节和使用顺序淘汰，不每板重建模型。
6. 异常边界记录 RunId、节点、输入哈希、算子和错误码、上下文版本、耗时、资源快照。合法空候选、低质量不能伪装 DLL 错误，基础设施失败也不能当作“未找到”。取消在节点前后检查。阻塞的原生调用不保证即时停下，先撤销输出权，超出隔离超时后回收整个工作进程，Station 不接收迟到结果。重算限于有不可变输入、幂等且截止时间足够的任务。补拍只能由生产与设备流程授权。

### 交付顺序与适配代码归属

V03 的 IOperatorSession、OpRequest、OpResult 和能力清单放在 net10.0 的公开契约。实际调用 Windows 原生库的后端在 net10.0-windows，由 VisionWorker 装配。V02/V04/V05/V07 的通用计算代码只引用前者，不能让 net10.0 项目引用 Windows 后端。只有 V03 责任人登记和签收原生适配实现。运算按领域中立的功能组合为类型化操作，不为每一行 CSV 机械生成包装项目或把 HObject 当跨层搬运单位。

|触发条件|V03 责任人需交付的最小能力|消费方的契约测试|
|---|---|---|
|K2，首条二维链|运行时、输入拷贝、质量、通道与缩域、模板、点对定位和相机标定原语|V02 校验坐标与不对称变换，V04 校验形状与有无。V02 的标定先用独立已知点，避免依赖未完成的 V04|
|K2，二维全量|区域、XLD、卡尺、Metrology、NCC、差分、码及 OCR，按实际采购分能力|V04 按 T1–T6 对照精度、边界和无效结果，P05 解释 D 类策略|
|K3，选定重建与量测|优先实现 S1 格雷码加相移的 HALCON 单向重建、多方向融合、点云、平面，再接通曲面和形貌链。未选输入不得显示可用|V05 交叉验证失效掩膜、平面、积分、单位和覆盖；H01 不直接依赖 V03|
|KM，训练和推理|设备选择、字典和模型会话、预处理、目标任务的训练及推理原语|V07 校验分组、模型、类别和预热结果；V03 不持有数据集与模型审批状态|

按[研发任务表](../delivery/tasks.csv)派生上述适配子任务。对同一写目录按所有权串行，模块负责人事先拆分并登记互不重叠的子目录后才可并行。后端未通过时上层可用真实档案核验纯几何和规则计算，但无法将组合链标为已验证。任一调用需要新签名，先登记算子、参数、输入域、内存和错误语义，由 V03 与首个消费方共同确认，再写适配及反例。

### 静态签名与实施样例

下例只演示缩域前已包含足够边界的单通道图像。调用方借入 image、负责输出 region 的 Dispose。对外仅输出提取后的证据。本段代码已用本机 SDK 10.0.405 Roslyn、net10.0 引用程序集和上表调试 DLL 编译为类库，无编译诊断。未运行原生算子，仍需用冻结包编译和运行。

```csharp
using System;
using ImageLibDotNet;
using cv2 = ImageLibDotNet.Cv2;

internal static class LocalContrast
{
    internal static HObject Bright(HObject image, int width, int height, double offset)
    {
        if (width < 3 || (width & 1) == 0)
            throw new ArgumentOutOfRangeException(nameof(width));
        if (height < 3 || (height & 1) == 0)
            throw new ArgumentOutOfRangeException(nameof(height));
        if (!double.IsFinite(offset) || offset <= 0)
            throw new ArgumentOutOfRangeException(nameof(offset));
        using var w = new HTuple(width);
        using var h = new HTuple(height);
        using var d = new HTuple(offset);
        using var mode = new HTuple("light");
        cv2.MeanImage(image, out HObject mean, w, h);
        using (mean)
        {
            cv2.DynThreshold(image, mean, out HObject region, d, mode);
            return region;
        }
    }
}
```

常用签名按上述 DLL 的公开元数据核对。以下为阅读简写，I 是 HObject，T 是 HTuple，`out` 后各项均为独立输出。角度和单位遵循各算子定义。

|调用|按参数次序。未标 I 的均为 T|
|---|---|
|GetSystem|query → out information|
|CreateShapeModel|I template, numLevels, angleStart, angleExtent, angleStep, optimization, metric, contrast, minContrast → out modelID|
|FindShapeModel|I image, modelID, angleStart, angleExtent, minScore, numMatches, maxOverlap, subPixel, numLevels, greediness → out row, column, angle, score|
|GenMeasureRectangle2|row, column, phi, length1, length2, width, height, interpolation → out measureHandle|
|MeasurePairs|I image, measureHandle, sigma, threshold, transition, select → out rowEdgeFirst, columnEdgeFirst, amplitudeFirst, rowEdgeSecond, columnEdgeSecond, amplitudeSecond, intraDistance, interDistance|
|EdgesSubPix|I image, out I edges, filter, alpha, low, high|
|ApplyMetrologyModel|I image, metrologyHandle。随后 GetMetrologyObjectResult(handle, index, instance, genParamName, genParamValue, out parameter)|
|ImagePointsToWorldPlane|cameraParam, worldPose, rows, cols, scale → out x, y|
|XyzToObjectModel3d|I x, I y, I z → out objectModel3D|
|FitPrimitivesObjectModel3d|objectModel3D, genParamName, genParamValue → out objectModel3DOut|
|GetObjectModel3dParams|objectModel3D, genParamName → out genParamValue|
|ApplySheetOfLightCalibration|I disparity, sheetOfLightModelID。结果保存在模型中|
|ApplyDeepOcr|I image, deepOcrHandle, mode → out deepOcrResult|
|ApplyDlModel|DLModelHandle, DLSampleBatch, outputs → out DLResultBatch|

## 4　资源与上线前压测

按同一份 ComputePolicy 核实 2D、3D、AI 分域和实际共享资源。把内外层并行拆开试。固定 I04 最大同时帧组，测外并发 1、2、4 与 HALCON AOP 默认、限线程、关闭的可用组合。thread_num 包含调用线程，tsp_thread_num 有线程保留约束。初始化后禁止各插件临时改全局参数。先建纯 CPU 结果基线，仅在目标算子文档允许且设备已激活时比较 OpenCL，DL 设备另测。比较包含搬运、同步、暖机的端到端尾延迟与数值等价性。多线程归并按固定对象键、候选分数和坐标顺序破同分。并行求和用固定树序或串行双精度。

示例资源推导（非设备规格）取 4096×3072，单张 Gray8 为 12 MiB，单张 Float32 为 48 MiB。三路 Gray8、XYZ 三图、单字节有效掩膜合计 192 MiB。双缓冲加两个并行槽各一份等量工作副本已达 768 MiB，尚未计 stride、点云、临时图、投影序列、缓存、GPU 和审计证据。排队以总字节和帧数双限。用最坏配方实测峰值代替估计，保留 OS 与其他业务预算。队列将满先抑制离线作业并在安全边界申请暂停，不丢生产帧。UI 预览单独降采样、可合并旧刷新。

按产品负载的最小/典型/最大 FOV 和稀疏/重复/密集目标建矩阵。记录 1 次冷启动、分离暖机、稳定区间内逐板 p50/p95/p99/最大、吞吐、错序、分配、非托管高水位和 GPU。以单上、同轨上下双头相互抢占、空白图、算法超时、模型轮换、复判读图并发、强制进程退出为压力组。每组比较同输入串行真值，任务结束后租约归零、重复循环没有无法解释的增长、不同 Run 无串帧。限额按[整体验收](../delivery/acceptance.md)及现场预算冻结，未给定节拍不得宣称达标。

