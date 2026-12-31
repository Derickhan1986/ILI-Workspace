# ILI Tool SDK 1.1

© 2026 Derick (Dong Han) · [@Derickhan1986](https://github.com/Derickhan1986)

Manifest interface_version remains "1.0". Existing scalar plugins run unchanged. Start with [the plugin development guide](TOOL_DEVELOPMENT_GUIDE.md), [the JSON catalog](FIELD_CATALOG.json) or run `python -m sdk.export_dictionary` to build the workbook in sdk.

A Python plugin is a folder containing tool.json and the Python entry file. Copy either example in [Tool_Library](../Tool_Library), assign a unique ID and register the folder under Tools → Manage tools. Discovery reads manifests without running Python. Enabling a tool trusts its code and interpreter with the current Windows account. The SDK is an API boundary, not an OS sandbox.

## Definition

```json
{
  "tool_id": "EXAMPLE_01",
  "tool_name": "Length check",
  "tool_version": "1.0.0",
  "interface_version": "1.0",
  "field_validation": "strict",
  "target": {
    "table": "Features",
    "entity": "Deformation",
    "types": ["Dent"],
    "conditions": [
      {"field": "Feature.With_ML", "operator": "equals", "value": true}
    ]
  },
  "execution": {"single": true, "batch": true},
  "entry_point": "main.py",
  "gui": false
}
```

Remove conditions to include all dents. Conditions are ANDed. Use equals or in with a list. Missing values never satisfy a condition. The original text is available as Feature.With_ML_Raw. A tool may supply a list of target blocks instead of one block. Matching any block is sufficient. Types and conditions are optional. Types follow display categories for Features. Table and entity names are case sensitive.

| Table | Entity |
|---|---|
| Features | Deformation, Crack, Metal_Loss |
| Joints | Joint |
| Bending Strain | Bending_Strain, Continuous_Strain, GW_Strain |
| Movement | Pipeline_Movement |
| Events | Bend, Landmark, Context_Events |

Tool IDs use letters, digits, underscores, dashes and periods. Entry points are Python files within the folder. The gui property describes a tool-owned GUI. The tool creates its own QApplication. Author and description are optional metadata.

### Interpreter selection

With no `python` property the Windows distribution runs `runtime/python.exe`. The host passes the public SDK runner to either interpreter. Keep the installed runtime and SDK together. Use a separate folder for your plugin.

To supply your own dependencies, add `"python": ".venv/Scripts/python.exe"` to tool.json or use an absolute path. Create the venv locally and install the packages your code uses, including pandas for data queries. Missing interpreters are reported in Manage tools without fallback. When launching the compiled desktop, set up dependencies in your venv or in your plugin folder. The child does not inherit PYTHONHOME, PYTHONPATH or Qt plugin paths from the desktop. Changes to third-party packages inside a venv require independent review.

## Entry point

```python
def run(context, results):
    for n, t in enumerate(context.targets, 1):
        if context.cancelled:
            return False
        value = t.get("Feature.Length")
        if value is None:
            results.skip(t, "Length missing")
            continue
        results.submit(t, "Direct Read", "Length (mm)", value)
        context.progress(n)
```

The host launches a separate Python process once per invocation. Use print for logs. Standard input is reserved for SDK calls. Use a GUI for additional user input. The current working directory is the tool folder. An explicit return False discards the entire invocation. Returning normally commits the submitted method sets. The host issues a cancellation signal and may stop an unresponsive process after one second.

## Data

- context.scope is Selected, Filtered or All eligible. context.targets is a frozen list of Target objects. Use context.count for its length. A two-feature comparison does not select a pair for execution. Selected uses the current active target.
- context.client, context.pipeline and context.ili are dictionaries. t.entity is the source entity. t.id is a display label. t.station is the plotted station in metres. Never match results by label, station or row order.
- t.get("Feature.Length"), t.get("Joint.NWT"), t.get_joint() and t.fields expose supplied fields. Source positions keep their reported representation. Clock and degree conversions follow the display settings. Do not infer engineering conclusions from missing inputs.
- t.get_related_features(distance=20), t.get_related_events(distance=20) and t.get_cluster_members() return DataFrames. Distances are metres about the plotted station. Events use stored ranges or station points. Member links require Parent_Ref. Related records are reference inputs only.
- context.data.get_table("Joint") retrieves source rows even when the list is filtered. IMU and Continuous_Strain accept optional start and end bounds via get_imu and get_continuous_strain. Bounds are inclusive. Read a shared series once per batch when possible. Analysis_Result and arbitrary SQL are unavailable.
- Repair spans the current pipeline. Unaligned=1 marks a different reference ILI. Only local repairs contribute to Repair.In_Range and Repair.Is_Target. Range inclusion does not certify repair.
- Source tables, target aliases and plotted metrics can differ. Check Depth_Status, direction conventions, flags, missing centres and units. The 1.0 interface provides single-record metrics. The live two-selection comparison is not a separate tool target.

## Custom fields

The 537 standard field definitions and manifest interface 1.0 stay unchanged. Custom names are dynamic, case-insensitive and local to a workspace. Use the methods below even in strict mode. Keep custom names out of standard field lists, manifest conditions and result keys. Tools receive read-only input for the current ILI. Only the application writes approved analysis results.

```python
metadata = context.data.list_custom_fields()
for target in context.targets:
    value = target.get_custom("Confidence")
    unit = target.custom_unit("Confidence")
frame = context.to_dataframe(fields=["Feature.Length"], custom_fields=["Confidence", "Dent_Class"])
samples = context.data.get_imu(start=200, end=210, custom_fields=["Quality"])
strain = context.data.get_continuous_strain(200, 210, custom_fields=["Quality"])
welds = context.data.get_table("Joint", custom_fields=["Mill code"])
```

- Metadata contains one dictionary per mapped source and name with `source_id`, `header`, `name`, `description` and `unit`. A mapping can exist with no populated cells. Check units per source. An unspecified unit is `None`.
- `get_custom(name, default=None)` reads only this target's physical source row. Unknown names, missing values and unmapped sources return the default. No joint inheritance, position matching, unit conversion or engineering interpretation is applied. Zero and False are present values.
- Pass distinct names as a list or tuple. Each adds object columns `Custom: Name` and `Unit: Name` using the requested spelling. Missing values remain `None`. Omitting the argument preserves existing columns. Use `Target_Ref` for batch results. Never join by label or station.
- Reference queries use the same current-ILI and inclusive distance limits as the standard API. Request custom fields on imported record tables only. Use bounded windows for long streams. IMU and strain from the same physical source row share its value.
- XLSX/XLSM supply cached scalar values before number formatting. Dates and times are ISO text. A formatted 25% may store 0.25. CSV supplies text, including leading zeros. A blank cell is missing. Whitespace and vendor tokens remain text. Validate units, tokens and numeric parsing inside your tool. Raw and deferred-only rows supply no custom inputs.

## Field validation and batch input

In FIELD_CATALOG.json use target_fields for Target access. The tables section lists get_table names and raw columns. The context section lists metadata keys. Field availability varies by object. Check the field name and the actual target separately.

| Method | Contract |
|---|---|
| context.validate_fields(names) | Validate a sequence of distinct target keys and return it as a list. Typos raise UnknownFieldError, a ValueError with spelling suggestions. |
| t.field_status(name) | available for a supplied value including 0 and False, missing for an explicit null, unavailable for a known key absent from this target, unknown for an unrecognised name. |
| t.get(name, default=None) | Explicit null stays None. Absent keys use default. For unknown names strict raises and warn emits a UserWarning then returns default. Legacy manifests default to warn. |
| context.to_dataframe(fields=None) | Returns Target_Ref and the requested keys in order. Omit fields for the sorted union of supplied fields. Unknown requested names always raise. Known fields can be null. Input order matches context.targets. |
| t.ref and context.target_by_ref(ref) | Round trip between an invocation-scoped reference and its Target. Missing, expired and foreign references raise ValueError. |

Manifest condition names always undergo spelling checks during discovery. The condition engine does not consider nulls a match. get_table rejects unknown names. Do not confuse Feature.Length with the raw column Length. Valid names are case sensitive. Read pandas nulls with pd.isna. Do not send an output DataFrame derived by assigning values from independently sorted series with unrelated indices. Keep Target_Ref attached to its record throughout.

## Batch output

Call results.submit_dataframe(frame, method="Method A") or use a Method column, never both. Each row represents one named result for one target. pandas is required only for DataFrame operations. The SDK rejects extra columns, including user-supplied IDs and version fields.

| Column | Rule |
|---|---|
| Target_Ref | Required SDK string, scoped to the current call. The DataFrame index and display labels are ignored. |
| Method | Required nonempty string if the method argument is omitted. |
| Result_Name | Required column. A nonempty string unique within target and method on updated rows. Include units. |
| Result_Value | Optional finite real number. Boolean, numeric text and infinity are invalid. Null, NaN and pd.NA denote no value. |
| Assessment_Status | Optional nonempty text supplied by the tool. |
| Result_Folder | Optional absolute folder path as a string or pathlib.Path. The tool manages its lifetime. |
| Update | Optional Boolean, default True. False skips all methods for that target in the invocation. Strings, 0 and 1 are invalid. |
| Reason | Optional skip message for the run log only. |

An updated row needs at least one of the three payload values. Skip controls are never business fields. Each DataFrame is validated before staging any of its rows. Do not suppress validation errors if the entire job should roll back. The host separately validates the complete response and writes one transaction. No direct SDK access to the results table.

## Scalar output

```python
results.submit(t, "Method A", "Result (mm)", 3.5, assessment_status="Review", result_folder=folder)
```

The SDK fills Tool_ID and an opaque invocation-specific target token. Supply Method and Result_Name and at least one finite numeric value, non-empty assessment string or absolute folder path. Suggested assessment labels include Pass, Fail and Review. Custom text is accepted. Use a separate name for each value and include units. Keep inputs and files in a persistent tool-managed directory. The Frame stores only the folder path.

The application validates the entire response before writing. A successful method replaces its previous set for that inspection, target and Tool_ID. Version and UTC analysis time come from the host. Different methods coexist. Calling results.skip(t, reason) suppresses all changes for t, even if a value was submitted earlier. Omitted targets and methods keep previous values. A crash, cancellation, invalid target or duplicate name within a method leaves the database unchanged. Tool-created external files are managed by the tool.

## Examples and checks

- [Printer](../Tool_Library/01_Dent_Printer/main.py) uses no GUI.
- [GUI and CSV](../Tool_Library/02_Geometry/main.py) creates its own PySide6 dialog and report directory.

## Workspace v4

The host resolves each fresh Target_Ref to the current inspection, entity and row key. A continuous strain sample uses both source and sample index. Keep the reference when filtering, joining or sorting. Do not retain it for another run. The active subtable sets the candidate pool. Filtered respects the full match list, including Current view only and repair exclusions. All eligible deliberately includes hidden matches. The reference API can read more than the selected targets. Review source data handling before enabling code.

The 537 target keys include optional fields. The raw APIs expose 16 named reference tables. A pipeline card with multiple text values supplies no individual joint property. Feature lengths and widths are in mm, distances and joint lengths in m, and strain in percent. Raw H/V stay in reported conventions. Derived components follow confirmed workspace axes, positive toward tension. Ambiguous sources or gaps cannot supply a local value. Apex strain needs its own station and position. The direction threshold and context offset and cover depth have no v4 source and remain empty. Input edits do not recompute or flag results. Deleting an inspection cascades to its result records. Report directories remain under the tool owner's control.
