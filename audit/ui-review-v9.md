# 编程页在小客户区还能否调参

[编辑流程](../engineering/editing.md) · [完整窗体规则](../ui/10-forms.md) · [岗位反例](role-audit.csv) · [运行输出](layout/probe.txt)

## 操作员和工程师实际需要看到什么

操作员先看板、面、当前步骤、异常和可做的下一步。漏掉下侧报错、把离线读图当现场，均先于速度和点击数判失败。工程师调参时，图、选区、当前参数、临时反馈在同一屏。把历史、全树和长报告收起。关掉面板后焦点回刚编辑的对象，进入另一面则重建来源。详情见 [W24 到 W28](../ui/walkthroughs.csv)。

以 W25 为例。普通电阻 R32 没有获批方向依据，不提供凭外观猜极性的入口。切换到 CR7 二极管，新增 D04 后选中青框，黄框只核对另一端。半宽从 36 改为 40 再到 44 px。这个数字来自测试夹具。此时检查名、当前位号、搜索半宽、单位、原图和两端标记不得变成单独的弹窗。旧回执晚到，界面应仍显示 44 px。本项未保存，不得出现“已生效”。

![CR7 紧凑布局，独立 WPF 离屏试验](layout/preview-1280-cn.png)

## 已执行的局部试验

在 Windows 上使用 .NET 10 和本机 DevExpress 25.2.3.0 的 SimpleButton、SpinEdit、StatusBarControl。开始时缺少主题程序集，显式添加本机 Office2019Colorful 引用后复跑。测试在内存创建真实控件树，执行 Measure、Arrange 和布局刷新，借助进程内 AutomationPeer 的 Invoke 模式按两次增加、一次还原。每次送一条过期消息，核对新值、当前状态和还原。对关键控件测外接框，对列出的直接文本元素测自然尺寸，最后由 WPF RenderTargetBitmap 输出。三种语言每种四个客户区，12 组均通过本探针断言。保留四个代表渲染结果，其余可由同一份源码复现。

|预留后的客户区 DIP|输出比例|含工具栏的影像区 DIP|保留图|
|---|---|---|---|
|1920 × 1000|1.00|1275 × 792|[简体全宽](layout/preview-1920-cn.png)|
|1536 × 784|1.25|1104 × 576|[繁体中等](layout/preview-1536-tw.png)|
|1280 × 640|1.50|848 × 432|[简体紧凑](layout/preview-1280-cn.png)|
|1160 × 600|1.50|728 × 392|[英文最小紧凑](layout/preview-1160-en.png)|

这里测的是单项编辑区，未装配完整工程树、整窗停靠、正式命令、角色和标定。图形由代码画出，色带、图像与数值为合成夹具。测试按钮只改变试验框和反馈，不是产品命令。多语言样句只测文本宽度，产品按 Languages 的 JSON 键加载。画布标尺为图像像素。请勿把输出比例当成切换了操作系统 DPI，也不能当作产品截图、实测识别率、跨进程 UIA 或实际操作员试用。

### 本地复现

在指南根目录的 PowerShell 中运行。只复制[项目](layout/LayoutProbe.csproj)和[试验源](layout/Probe.cs)到临时目录，确保交付目录中没有 obj、bin 或厂商 DLL。若安装路径不同，设置环境变量 DXDir 指向本机匹配版本的 Components\Bin\NetCore。缺少本机组件则仅记录未运行，不从 NuGet 恢复 DevExpress。

~~~powershell
$work = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $work | Out-Null
Copy-Item -LiteralPath audit/layout/LayoutProbe.csproj,audit/layout/Probe.cs -Destination $work
Push-Location $work
try {
    dotnet run --project LayoutProbe.csproj -c Release -- .\rendered
    if ($LASTEXITCODE -ne 0) { throw '布局探针失败' }
} finally { Pop-Location }
~~~

### 产品阶段的拒收条件

1. KU 和 U01-B 从实际入口启动，记录物理屏、系统缩放、显示器工作区、真实客户区 DIP、主题与字体。分别测全屏、有任务栏、跨屏、拔副屏和 200% 缩放。在真实输入法与读码枪占用时验证快捷键。
2. 由编程员右键添加、移动、旋转、拖边、键入半宽、撤销、切另一面再返回。检查叠图、反馈与最晚编辑键绑定。连点局部试跑只能生成一次新 Replay。打开 UI179 不得产生硬件写入。
3. 由被授权维护员另核 UI122，注入“有完整帧但光路恢复未知”。未核清禁止解除占用，不能把旧帧当成本次结果。只用图片时不需要维护授权。
4. 量产页断流、单头正常另头报错、隐藏动效、夹持状态不明都要能看清。对 B01–B21 逐项记录尝试次数、求助、恢复时长、错误对象、丢失证据和首个正确动作，现场成绩填入另存的[操作成本表](../product/operation-cost.csv)。没有岗位验证数据时保持未测。
