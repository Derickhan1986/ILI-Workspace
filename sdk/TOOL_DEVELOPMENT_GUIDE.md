# ILI Tool SDK 1.1 · Turn a Python project into a plugin

© 2026 Derick (Dong Han) · [@Derickhan1986](https://github.com/Derickhan1986)

This guide walks through a plugin that reads dent lengths, sorts the records and sends each result back to the correct inspection feature. Use the [API reference](SDK.md) for method signatures and the [field catalog](FIELD_CATALOG.json) for field names, types and units. To generate an Excel dictionary, run `python -m sdk.export_dictionary` from the folder containing `sdk` with an interpreter that has `openpyxl` installed.

## Choose a Python environment

Both example plugins run offline in the portable Windows edition. When you omit `python` from `tool.json`, Pipeline Integrity Platform uses the bundled `runtime/python.exe`. Copy an [example](../Tool_Library) to a writable folder outside the application directory and give it a unique `tool_id`. Leave the bundled runtime and its dependencies unchanged.

If the plugin requires extra packages, use your own Python installation. For example, open PowerShell in the plugin folder and run these commands to create a virtual environment with pandas.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install pandas
```

Add `"python": ".venv/Scripts/python.exe"` to `tool.json` or specify the absolute path to an existing interpreter. Pipeline Integrity Platform displays the resolved path and reports an error if the interpreter is missing. The host supplies the SDK to both environments.

## 1. Define the targets and results

The example targets dents in **Features → Deformation**. It reads `Feature.Length` in millimeters and returns a result named `Length (mm)` for each dent with a known length. When the length is missing, the plugin preserves the previous result. Your plugin determines the engineering criteria, any additional inputs and the report format.

| Task | SDK operation |
|---|---|
| Identify records that can receive results | Iterate over `context.targets`. Only these records can receive results. |
| Find nearby features | Call `t.get_related_features(distance=5)`. By default, the query finds intervals that overlap the window around the plotted position. |
| Read reference data | Call `context.data.get_table("Deformation")` for the current inspection. Reference records do not become targets. |
| Read continuous samples | Call `context.data.get_continuous_strain(start, end)` or `context.data.get_imu(start, end)`. Bounds are inclusive and measured in meters. |
| Adjust inputs for an analysis | Copy the DataFrame inside the plugin and save the inputs the engineer approves. |
| Cancel the batch | Decide whether to recalculate before `run` returns. Use `return False` to discard all pending results. |

The preview fixes the target list for the invocation. **Selected** uses the active object. **Filtered** respects table filters, repair exclusions, spatial constraints and **Current view only**. **All eligible** applies the tool's eligibility rules to the entire current subtable regardless of the filters. Filtering targets does not narrow reference queries.

## 2. Run a minimal example

Save the two files below in the same folder. This example uses pandas, which the portable edition includes.

### `tool.json`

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

### `main.py`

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

Open **Tools → Manage tools → Add folder** in the bottom table and select the folder containing `tool.json`. If you placed the folder under `Tool_Library`, choose **Refresh**. Verify the source and interpreter, then enable the plugin. The `gui` setting indicates whether the plugin opens a window. Collect engineering parameters inside the plugin.

## 3. Adapt inputs to existing code

Keep the existing calculation function's signature. Rename SDK fields inside the plugin to match the columns the function expects.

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

Pass `inputs` to a table-based function or pass individual row values to a Python function. For a file-based tool, export a temporary CSV or Excel workbook and preserve the exact `Target_Ref` strings throughout processing.

If a tool accepts only numbers, assign each target a unique integer for this run and keep a one-to-one mapping to `Target_Ref`. Carry that integer through both input and output as an explicit column. After sorting or filtering, join by that key using `output.merge(key_map, on="JobRow", how="left", validate="many_to_one")`. Check that input references are unique, that every output maps to a valid target and that you handle missing targets explicitly. Never infer identity from row order.

For multiple result columns, select the target reference and the metrics you intend to submit. Convert those columns into one row per metric. In this example the plugin has already calculated length and width.

```python
summary = calculated[["Target_Ref", "Length (mm)", "Width (mm)"]]
out = summary.melt(id_vars="Target_Ref", var_name="Result_Name", value_name="Result_Value")
results.submit_dataframe(out, method="Geometry")
```

Submitting a method replaces the entire result group for that target and method. Any omitted metrics in the group disappear. Validate the complete group before submitting. To preserve every method for an incomplete target, call `results.skip(context.target_by_ref(ref), "Incomplete")`. To preserve just one method, omit all rows for that target and method.

## 4. Interpret fields and missing values

| Quantity | Fields | Interpretation |
|---|---|---|
| Station | `Feature.Distance`, `Feature.Anchor`, `Geometry.Center` | The reported anchor can differ from the axial center. |
| Circumferential position | `Feature.Center_Position`, `Geometry.Center_Deg`, `Geometry.Clock_Basis` | The display may use Apex or Deepest. `Geometry.Start_Deg` can be empty when no start was reported. |
| Dent depth | `Feature.Depth_mm`, `Feature.Depth_Pct`, `Feature.Depth_Basis`, `Feature.Depth_Status` | A percentage value of `0.97` means 0.97%. Preserve the `Assumed` flag. |
| Pipe joint | `Joint.NWT`, `Joint.Actual_WT`, `Joint.SMYS`, `Joint.MOP` | Keep wall thickness and pressure definitions distinct. A missing joint link can make all `Joint` fields unavailable. |
| Interaction | `Feature.With_ML`, `Feature.With_ML_Raw` | `Possible` remains uncertain. Only a definite answer yields a Boolean. |
| Strain | `Strain.Local`, `Strain.Direction_Confirmed`, `Strain.Direction_Status` | Local bending strain uses the display configuration. Verify the orientation of raw continuous H/V components separately. |
| Repair | `Repair.In_Range`, `Repair.Is_Target`, `get_table("Repair")` | Overlap alone does not confirm a repair. Preserve `Unaligned` for records from other inspections. |

Each dataset provides a subset of the catalog. Use `context.validate_fields` before reading fields and `t.field_status` to distinguish `unknown`, `unavailable`, `missing` and `available`. Both zero and `False` are valid values. Test for `None` explicitly or use `isna` and `notna` with DataFrames.

### Read custom fields

In **Field Mapping** for a vendor report, map the original column to **Custom Field**. Use the saved name to retrieve values. Sources can use different units for the same name. Keep dynamic names out of `FIELD_CATALOG.json`, manifest `conditions` and standard `fields` lists. The dedicated SDK methods below also work in strict mode.

```python
def custom_inputs(context):
    definitions = context.data.list_custom_fields()
    for target in context.targets:
        value = target.get_custom("Confidence")
        unit = target.custom_unit("Confidence")
        if value is None:
            continue
        # Check units and ask for missing inputs as needed. Both 0 and False are valid.
    batch = context.to_dataframe(
        fields=["Feature.Length"], custom_fields=["Confidence", "Dent_Class"]
    )
    return definitions, batch[["Target_Ref", "Custom: Confidence", "Unit: Confidence", "Custom: Dent_Class"]]
```

Each source definition includes `source_id`, `header`, `name`, `unit` and `description`. Lookup is case-insensitive. Unmapped fields, empty cells and unknown names return `None`. For display only, you can use `target.get_custom("Code", default="Not provided")`. A missing unit gives `None` from `custom_unit`.

Values come from the target's own source row. Nearby records and the parent joint do not supply fallback values. CSV preserves strings and leading zeros. Excel passes the underlying scalar, so a cell displayed as 25% may contain `0.25`. Dates and times use ISO text. Leave missing values empty, verify units and check for blank text before converting numbers.

Use inclusive distance windows in meters for continuous data, such as `context.data.get_imu(100, 120, custom_fields=["Quality"])` or `context.data.get_continuous_strain(100, 120, custom_fields=["Quality"])`. For joint data, use `context.data.get_table("Joint", custom_fields=["Mill code"])`. Reference queries can include other records in the current inspection. Only the frozen targets can receive results. Match them with `Target_Ref` in batch inputs. Plugins can submit analysis results but cannot update custom fields.

Test missing cells, zero, leading zeros, identical names with different units, mixed sources and missing columns.

## 5. Test and deliver the plugin

1. Start with synthetic data. Use three dents at least 100 mm long to check sorting, identity and count. Test missing lengths and joint links separately.
2. Give two features the same display ID and verify that each receives its own results. Remove a row, shuffle the output and submit an expired reference to test skip and rejection behavior.
3. Rerun two methods and verify that each replaces only its own results. Confirm that `return False` discards the batch. Clean up temporary files created by the plugin.
4. For a GUI plugin, create `QApplication` in the child process and collect inputs in a dialog. Return `False` on **Cancel**. Wait for worker threads to finish before closing the window. Use `print` for logs. The SDK reserves standard input.
5. Search for the target in **Analysis Results**, double-click to locate it and inspect its values and report folder. Reopen the workspace and verify persistence. Document which interface checks and engineering calculations you verified and which cases remain untested.

See the [API reference](SDK.md) for common errors and exact call signatures.

## 6. Use a production workspace

- In **Tools → Manage tools**, check the path, version, interpreter and dependencies. Enable only trusted plugins. Each runs in a separate process with your Windows account permissions. Review the plugin again after changes to the manifest, interpreter or source.
- Keep `interface_version` at `"1.0"`. Use the SDK's named methods to read data. The host validates submissions and writes accepted results to `Analysis_Result`. Do not open the application database directly. Keep your plugin in its own project.
- The interface identifies objects by run, entity and database key. Continuous strain uses `Source_ID` and `Sample_Index`. A `Target_Ref` is valid only for the current invocation. After preview, you can still inspect plots and filters during execution. Switching inspections and editing inputs are temporarily locked.
- Joint fields require an explicit joint link. Alternative material values in the pipeline card are for reference. Read raw strain components from `Continuous_Strain`. `Strain.H` and `Strain.V` use the confirmed workspace orientation. If sources overlap, orientation is unknown or samples are missing, leave the decision to the engineer. Preserve missing measurements in `Context_Events.Offset` and `Min_DoC` and keep an unset `Strain.Direction_Threshold` empty.
- Existing results remain after input changes. The engineer decides when to rerun a plugin. Deleting a reference inspection removes that inspection's results and linked repairs. External report folders remain in place. The Inspector still shows saved numerical values when a report folder is unavailable.
