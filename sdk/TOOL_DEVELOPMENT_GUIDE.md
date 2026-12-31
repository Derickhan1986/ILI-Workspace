# ILI Workspace 1.1 · 从现有 Python 项目到可运行工具

© 2026 Derick (Dong Han) · [@Derickhan1986](https://github.com/Derickhan1986)

这份指南供工程师和 AI 共同使用。[接口契约](SDK.md) 给出精确的 API 写法。[机器字段目录](FIELD_CATALOG.json) 是字段名称、类型、单位的依据。运行 `python -m sdk.export_dictionary` 可生成对应的 Excel 字典。

## Windows 免安装版的 Python 环境

未指定 `python` 时，免安装版使用随附的 `runtime/python.exe`，两个示例都能离线运行。请复制示例到自己的可写目录，修改工具 ID，再通过 **Manage tools → Add folder** 注册。不要在程序目录内编写工具或替换依赖。

需要额外依赖时，用另外安装的 Python 在工具目录执行 `py -3.12 -m venv .venv`，再用 `.venv\Scripts\python.exe -m pip install pandas` 等命令安装工具所需的包。将 `"python": ".venv/Scripts/python.exe"` 加入 tool.json，也可以填写已有解释器的绝对路径。程序会显示实际使用的路径，指定的解释器不存在时会提示错误。工具仍使用随主程序提供的 SDK，无需复制主程序源代码。

## 1. 先确定对象和结果

假设用户要对当前列表中的 Dent 批量读取长度。清单只限定 Features、Deformation、Dent。输入是 Feature.Length，单位为 mm。输出是一条名为 Length (mm) 的记录。长度缺失时保留该对象已有结果。工程判据、手工补充和报告由工具决定。

| 接入问题 | 选择方法 |
|---|---|
| 对哪些记录负责 | context.targets。只有这些对象可提交结果 |
| 需要查看邻近记录 | t.get_related_features(distance=5)，默认以绘图位置为中心按区间相交 |
| 需要全线参考数据 | context.data.get_table("Deformation")，使用当前 ILI，对参考对象不提交结果 |
| 需要连续样本 | context.data.get_continuous_strain(start, end) 或 get_imu，单位 m，含边界 |
| 需要临时调整输入 | 在工具内复制 DataFrame 并保存工程师确认后的分析输入 |
| 是否重算 | 由工具在 run 返回前决定。整体放弃用 return False |

所选目标随调用冻结。Selected 只处理当前活动对象。Filtered 遵循列表筛选、维修排除、空间条件和 Current view only。All eligible 在当前子列表按工具适用规则取全量，忽略筛选。参考数据读取范围不会因 Filtered 自动缩小。

## 2. 最小可运行示例

将以下两个代码块分别放在同一目录的 tool.json 和 main.py。它们也是自动化测试实际读取的示例。示例要求 pandas。

```json
{
  "tool_id": "EXAMPLE_LENGTH_V1",
  "tool_name": "Length example",
  "tool_version": "1.0.0",
  "interface_version": "1.0",
  "field_validation": "strict",
  "target": {"table": "Features", "entity": "Deformation", "types": ["Dent"]},
  "execution": {"single": true, "batch": true},
  "entry_point": "main.py",
  "gui": false
}
```

```python
def run(context, results):
    inputs = context.to_dataframe(["Feature.Feature_ID", "Feature.Length"])
    if context.cancelled:
        return False
    ordered = inputs.sort_values("Feature.Length", ascending=False).reset_index(drop=True)
    out = ordered[["Target_Ref"]].copy()
    out["Result_Name"] = "Length (mm)"
    out["Result_Value"] = ordered["Feature.Length"]
    out["Update"] = ordered["Feature.Length"].notna()
    out["Reason"] = "Length missing"
    results.submit_dataframe(out, method="Read length")
    context.progress(context.count)
```

在 Manage tools 里选择 Add folder… 或将目录放在 Tool_Library 下并点 Refresh。核对来源后启用。工具自己的虚拟环境建议在清单中增加 "python": ".venv/Scripts/python.exe"。安装本工具依赖时使用该解释器。ILI Workspace 负责引入 SDK。清单不声明工程参数，gui 只描述工具是否需要自己的窗口。

## 3. 用已有代码的输入格式

保持计算函数原有签名。在自己的工具内进行字段重命名。以下以 DataFrame 为例。

```python
source = context.to_dataframe(["Feature.Feature_ID", "Feature.Length", "Joint.OD"])
inputs = source.rename(
    columns={
        "Feature.Feature_ID": "Feature ID",
        "Feature.Length": "Length [mm]",
        "Joint.OD": "Outer Diameter [mm]",
    }
)
```

- 已有工具直接处理表格时，将 inputs 交给它。纯 Python 函数可以逐条传参。
- 已有文件工具可以保存临时 CSV 或 Excel，要求流程原样保留 Target_Ref 字符串。若旧工具只接受数字，生成仅本次使用的整数序号并保留与 Target_Ref 一对一的字典。将该序号作为明确的输入输出列传递。丢失引用后禁止猜测归属。
- 外部输出重新排序或过滤后，用显式键合并。例子为 output.merge(key_map, on="JobRow", how="left", validate="many_to_one")。检查每条输入引用唯一、每条输出引用有效、缺失目标有明确的处理方式。
- 当输出包含多列结果时，先选择目标引用及要回传的列，再转成长表。示例中的两列是工具内部生成的演示值。

```python
summary = calculated[["Target_Ref", "Length (mm)", "Width (mm)"]]
out = summary.melt(id_vars="Target_Ref", var_name="Result_Name", value_name="Result_Value")
results.submit_dataframe(out, method="Geometry")
```

一个方法只返回部分指标会替换旧组并移除未返回指标。提交前先验证该对象应返回的整组指标。任意指标不足且希望整组保留时，可调用 results.skip(context.target_by_ref(ref), "Incomplete")，这会跳过该对象所有方法。仅希望保留某一方法时，省略该对象该方法的全部行。

## 4. 字段语义和缺值

| 关心的量 | 推荐字段 | 注意事项 |
|---|---|---|
| 里程 | Feature.Distance、Feature.Anchor、Geometry.Center | 报告锚点和轴向中心可能不同 |
| 环向 | Feature.Center_Position、Geometry.Center_Deg、Geometry.Clock_Basis | 显示位置可以取 Apex 或 Deepest。没有报告起点时 Geometry.Start_Deg 可以为空 |
| 凹陷深度 | Feature.Depth_mm、Feature.Depth_Pct、Feature.Depth_Basis、Feature.Depth_Status | 0.97 代表 0.97%。保留 Assumed 标识 |
| 管节 | Joint.NWT、Joint.Actual_WT、Joint.SMYS、Joint.MOP | 不自动替代 WT 或压力定义。缺失的关联可能使整个 Joint 前缀不可用 |
| 交互 | Feature.With_ML、Feature.With_ML_Raw | Possible 不等于 No。只有明确判定才产生布尔值 |
| 应变 | Strain.Local、Strain.Direction_Confirmed、Strain.Direction_Status | 显示配置下的局部弯曲应变。连续原始 H/V 需要单独确认方向 |
| 维修 | Repair.In_Range、Repair.Is_Target、get_table("Repair") | 区间命中不代表已维修。跨检测记录保留 Unaligned 标识 |

字段清单按真实供应情况取子集。检查字段前先用 context.validate_fields。对照 t.field_status 区分 unknown、unavailable、missing、available。不要使用 if not value 判空，0 和 False 都是有效数据。DataFrame 使用 isna 或 notna。

### 自定义字段的读取

先让工程师在 Vendor 报告的 Field Mapping 中将原列映射到 Custom Field，再按保存的名称读取。相同名称在不同来源可有不同单位。不要把动态名称加入 FIELD_CATALOG、tool.json 的 conditions 或标准 fields。严格模式也使用下面的专用接口，工具无需打开 SQLite。

```python
def custom_inputs(context):
    definitions = context.data.list_custom_fields()
    for target in context.targets:
        value = target.get_custom("Confidence")
        unit = target.custom_unit("Confidence")
        if value is None:
            continue
        # 由工具核对单位、解释文本或请求补充输入。0 和 False 都是有效值。
    batch = context.to_dataframe(
        fields=["Feature.Length"], custom_fields=["Confidence", "Dent_Class"]
    )
    return definitions, batch[["Target_Ref", "Custom: Confidence", "Unit: Confidence", "Custom: Dent_Class"]]
```

每个来源的定义包含 `source_id`、`header`、`name`、`unit`、`description`。查找名称不区分大小写。未映射、空单元格及未知名称返回 `None`，可用 `target.get_custom("Code", default="未提供")` 仅作显示。缺单位时 `custom_unit` 返回 `None`。自定义字段来自本对象的源行，不从邻近记录或所属管节继承。CSV 保留字符串及前导零，Excel 保留底层标量，百分比显示为 25% 的值可能是 0.25。日期和时间以 ISO 文本传递。不要自行补零、猜单位或把空白文本当数值。

连续数据请按里程窗口读取，例如 `context.data.get_imu(100, 120, custom_fields=["Quality"])` 或 `context.data.get_continuous_strain(100, 120, custom_fields=["Quality"])`，单位为 m，含端点。管节可用 `context.data.get_table("Joint", custom_fields=["Mill code"])`。参考表可以覆盖当前 ILI 的其他记录，只有调用时冻结的目标能写回结果。批量输入用 `Target_Ref` 对应目标。工具只能提交规定的分析结果，不能写回自定义字段。开发测试至少覆盖空值、零、前导零、同名不同单位、混合来源以及缺失整列。

## 5. 开发检查与交付

1. 先用模拟数据验证长度、管节和空值。用三个长度不小于 100 mm 的模拟 Dent 检查排序、关联和数量。
2. 同一显示编号放两次，确保结果分别回到各自对象。故意删除一行、打乱行序、提交过期引用，验证跳过和拒绝逻辑。
3. 重新运行两种方法，确认各自覆盖。用 return False 验证整批放弃，必要时清理工具自己创建的临时文件。
4. 带窗口的工具在子进程内创建 QApplication，使用对话框收集输入。按 Cancel 后返回 False，关闭窗口前等待计算线程退出。程序日志用 print，标准输入由 SDK 占用。
5. 在 Analysis Results 搜索目标并双击定位，检查 Inspector、报告目录和重开后的结果。向用户区分接口已验证、工程计算已验证和未覆盖项目。

常见错误和精确写法见 [SDK.md](SDK.md)。建议先用模拟数据验证筛选、取消和结果写回。

## 6. 正式工作区

- 从底表 Tools → Manage tools 勾选工具，核实路径、版本和解释器。仅启用可信代码。工具是独立 Python 进程，使用当前账号的系统权限。更改清单、解释器文件或工具源码后需要重新授权。第三方依赖也需要自行审查。
- 保持 `interface_version` 为 `"1.0"`。工具不得打开应用数据库。读取使用 SDK 的命名接口，写回只能由宿主验证后写入 Analysis_Result。工具无需修改主程序。不要把新工具放入应用源码控制范围。
- 界面对象以 Run、实体和数据库键区分。连续应变使用 Source_ID 和 Sample_Index。Target_Ref 仅本次有效。输入范围在预览时冻结。运行时可继续查看图表和筛选，切换检测和修改输入暂时锁定。
- 只有明确关联的 Joint 才提供 Joint 字段。管道卡中多个可选材料值只供参考。应变原始分量从 Continuous_Strain 获取，Strain.H/V 使用已确认的工作区方向。不同来源覆盖同一里程、方向未知或样本断档时，不要替用户选定方向或填零。没有实测信息的 Context_Events.Offset、Min_DoC 与未设置的 Strain.Direction_Threshold 保留为空。
- 输入修改后应用保留原结果，工程师决定是否重新运行。删除参考 ILI 时只级联删除该次检测的结果和关联维修，外部报告目录不受影响。Inspector 在目录不可用时仍显示已保存的数值。
