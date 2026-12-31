# Pipeline Integrity Platform 1.1.0 user guide

Designed and developed by **Derick (Dong Han)** · [@Derickhan1986](https://github.com/Derickhan1986)

## Start on Windows x64

1. [Download Pipeline-Integrity-Platform-1.1.0-windows-x64.zip](https://github.com/Derickhan1986/ILI-Workspace/releases/download/v1.1.0/Pipeline-Integrity-Platform-1.1.0-windows-x64.zip) and choose **Extract All** in Windows Explorer. Use a new, writable local folder outside the checkout.
2. Open the extracted **Pipeline Integrity Platform** folder and double-click **`Pipeline Integrity Platform.exe`**. Keep the entire folder together. No installer or separate Python installation is required.
3. Select **New pipeline**, add an inspection with **+ ILI**, then choose **Data → Import Data** to open a vendor report.

The Windows executable is unsigned. In PowerShell, open the folder containing the ZIP and run `Get-FileHash .\Pipeline-Integrity-Platform-1.1.0-windows-x64.zip -Algorithm SHA256`. Compare the result with the [SHA-256 checksum](https://github.com/Derickhan1986/ILI-Workspace/releases/download/v1.1.0/Pipeline-Integrity-Platform-1.1.0-windows-x64.zip.sha256).

## Choose your database

Open **Database…** in the status bar to check the full path. On first launch the application reuses `%LOCALAPPDATA%\Pipeline Integrity Platform\workspace.sqlite3` if present. Otherwise it creates an empty default database.

- **Save a copy and switch…** copies the current records and settings into a new location and immediately opens the copy. Use this to move your work without reimporting. The original stays in place. Later edits affect only the active copy.
- **Open existing database…** opens a compatible workspace. Choose only trusted files and check the associated tool settings. **Open default database** returns to the original default file if available.
- **New empty database…** starts a separate project database. Use a new file name ending in `.sqlite3`, `.sqlite` or `.db`. Creating or copying never replaces an existing database.
- Close running tools before switching. Keep the database in a writable local directory outside the program folder. Avoid shared or synchronized folders for a live database.

The app remembers the selected path in `active-database.json` under the default profile directory for this Windows account. If the file is missing or incompatible, reconnect the drive or select the correct file. Canceling recovery leaves the previous selection unchanged. Older builds that predate this setting still use the default location.

Before upgrading, close the app and back up your data. Extract the new release into its own directory and confirm the active path before editing. Store external reports, source workbooks and custom Python environments separately. Copying a database preserves references to them but does not duplicate those files.

## Explore Cedar Creek

[Download the sample database](https://raw.githubusercontent.com/Derickhan1986/ILI-Workspace/main/downloads/Cedar-Creek-Demo.sqlite3) separately from the application ZIP. If you use Git, copy `downloads/Cedar-Creek-Demo.sqlite3` outside the checkout. Work on a local copy so you can start over. The data and local XY coordinates are fictional and intended for training only.

1. Click **Database…** and note your current path. Choose **Open existing database…** and select the sample copy. This switches workspaces without merging records.
2. Expand **Demo → Cedar Creek** in Project Explorer. Select **2026 Combo ILI** and click **Open ILI**.
3. Press **Ctrl+K**, enter `D-117` and press **Enter**. The dent is on joint **J-125** at **309.03 m**, with a clock position of **04:25**, a length of **86 mm** and a width of **81 mm**.
4. Click **Plan → Locate selection**. Choose **Full line** to view the route. Try entering `166..472` in the inspection search field and pressing **Enter** to zoom the profiles to the range in the screenshot.
5. Explore the 15 dents, 16 metal loss features and 7 cracks. The 61 girth welds span 60 joints. The IMU and continuous strain series each have 1,441 samples at 0.5 m intervals. All records are in the database. There is no external vendor workbook to open.
6. When finished, use **Database… → Open existing database…** to reopen the file you noted in step 1. If you started in the default database, you can use **Open default database**. Leaving the sample selected will reopen it on the next launch.

## First inspection

- In **Projects**, search in Project Explorer to narrow the pipeline list. The heading counts matching items and their parents. The ILIs column counts all inspections on each pipeline. Select a row to enable **+ ILI** or double-click for information. Existing cards open read only. Choose **Edit** to make changes.
- For a new project, choose **+ New pipeline → Create & New ILI → Create & Import** to go straight to file selection. **Create** saves just the current card. Check the target at the top of Import Data. Hover over a shortened name for the full text.
- Select **+ Pipeline**, enter or choose the client and name the pipeline. Reference material lists on the card do not assign individual joint values. Create one inspection per actual run. Use a different run for a separate inspection even if the displayed names match.
- Choose **Data → Import Data** or use the empty inspection’s **Import Data** button. For an original workbook or CSV select Vendor report. Confirm worksheets, framework, units, conventions and field mappings. Manual entry requires a compatible blank 1.6 workbook (not included). Enter reported values from row 6 in applicable data sheets, following the sheet instructions. Keep the column headers and sheet names. Select Manual template. These two paths stay separate in one inspection.
- Selecting a worksheet changes the preview. Its checkbox controls whether to import it. **Worksheets checked** includes the total number listed, including reference sheets. Source row counts can differ from saved records. Check Review and the import receipt. If the entire selection exists in another ILI on this pipeline, import is blocked. For a partial overlap, check the destination and the shared worksheets before confirming. Decline to revise the selection.
- In a vendor tally, open **Conventions → Edit conventions → Position and depth**. Leave **Other deformation basis** at **Unknown** unless the report defines the reference. For a specific depth column, use **Field Mapping → Edit field** and check **Applies to**. **By type** uses the shared setting. An explicit source basis takes precedence over a column override. After reuse from the mapping library, recheck assumed choices before confirming.
- Map ovality percentages to **Ovality_Pct** and wrinkle heights in millimetres to **Wrinkle_Height**. Neither value is used as ordinary depth. A reported wrinkle percentage can use **Depth_Pct**. Conversion during import requires a reported or confirmed basis and an available dimension. **ID** (inside diameter), **Vendor Defined** and **Unknown** preserve values without conversion. Calculations never replace reported depth values in the database.
- Start with the primary tally and add survey data from the same run. Review the source identity before appending. Resolve blocking issues, or explicitly defer eligible rows with a reason and confirm partial import. Review items can remain outstanding. Missing values and unknown directions should remain unknown. The first preview is a sample. Use full search to locate later rows.
- Choose **Import & Open**. On later visits, use the path menu at the top or open the ILI in **Explorer**. Select **Pin** to keep Explorer open. Hiding Explorer clears the pin. Check counts, the overview and a known feature against its original row. Select a record and use **Source row**. A missing or changed file cannot verify the original. Use Locate file only with an identical original.

In a vendor report's **Field Mapping** table, select a row and press **Delete** to set its target to **Raw (unmapped)**. Use Ctrl or Shift to select several rows for one recheck. This leaves the source file intact and omits the selected columns from normalized fields. To restore a target, select one row and choose **Edit field**. A required mapping must be restored before import. Manual template mappings are fixed.

### Mapping Library

In a vendor worksheet, **Field Mapping** shows the current mapping at the top. **Built-in** uses the program's rules. A saved mapping shows its name and version. **Modified** indicates edits in the preview. Manual templates have fixed fields.

- **Mapping Library → Save Mapping** saves reusable rules in the workspace's adjacent `.mappings.json` file. Enter the same name to save another version. Individual row corrections and direction confirmations stay with the report.
- **Load Mapping** applies a saved version for this worksheet type and rechecks the preview. A unique match on type and headers can load automatically on a new import. Review units and conventions before importing.
- **Manage Mappings** lets you inspect versions without applying them. Rename changes the name across all versions. Delete asks for confirmation and targets the selected version unless you check the option for all versions. If the current version is deleted, the preview keeps its settings and shows **Removed from library**. Previously imported data and its mapping history are unchanged.

### Custom fields

1. In **Field Mapping**, double-click a vendor column. Select **Custom Field…** next to **Raw (unmapped)** in **Target**. The name defaults to the source header. Type a descriptive name or choose a definition from this workspace. A name is case-insensitive and can occur once per worksheet. The first committed definition sets the shared name and description. Enter the reported unit for this source if known.
2. Choose **Apply & recheck**. A custom field can accompany any imported record. It cannot supply a required standard field or create a new record on its own. **Delete** resets the column to Raw before import. Raw adds no custom value. The source file and any deferred row evidence are preserved.
3. Use **Mapping Library → Save Mapping…** for repeat reports. Check units when reusing a mapping. Different reports can use the same name with different units. Mapping profiles containing custom fields require this version or newer. Other profiles retain their previous format.
4. After **Import & Open**, open the Data Table filter menu or a column header and select **Choose columns…**. Search for the name and tick **Custom: Name** and optionally **Unit: Name**. These columns start hidden. Use the column header to filter or sort. For mixed units, filter on the unit first. Numeric comparisons such as `>=10` compare reported numbers directly. They do not normalize units. **Source row** shows the saved value even if the original file is offline.

Custom values follow the source worksheet and physical row, including samples and multiple events from one row. They never propagate from a joint to a feature or change plots, matching, calculations or tool eligibility. Excel percentages retain the underlying number, so a cell formatted as 25% stores 0.25. CSV cells retain their text including leading zeros. Empty cells are missing. Use **Manage Imported Data** to replace a source if its extra columns were previously left Raw. Review dependencies before confirming. Replacement or removal clears the old source's custom values and retains shared definitions. Existing workspaces need no conversion on open.

## Manage imported data

Open **Data → Manage Imported Data** or right-click an ILI in Project Explorer. Select a file and worksheet. Hover over its file name to check the original path. The total counts stored records. A single survey row may supply both an IMU sample and a continuous strain sample. The breakdown below the list shows both counts.

| Action | Workflow |
| --- | --- |
| **Add** | Import additional worksheets into this ILI. Existing sources remain in place. |
| **Replace** | Select the old source, choose a compatible report and check exactly one incoming worksheet. Review mapping, conventions and issues, then choose **Replace & Open**. You can select the original file again to correct a mapping. |
| **Delete** | Review the selected source and confirm removal. Removing the last source leaves the ILI card and repair history available. An empty ILI can accept either import mode. |

For an incorrect survey, select the survey source and use **Replace**. Check the incoming IMU and continuous strain counts. Both channels from that worksheet change together. Appending a second survey would retain the erroneous samples.

**Before confirming**, check the ILI name and affected records. Use **Show Details** when available to inspect repair links and analysis results. Replacement and deletion have the following effects.

- Records from the selected worksheet, including deferred rows and its own evidence, are removed. Replacement creates fresh keys even when the displayed IDs match. Cancellation before commit or a failed write leaves the original data intact. There is no undo after commit. Back up first if the previous state is needed.
- Repair cards keep their ranges, methods and notes. Only links to removed joints or features are cleared. Review and reassign those optional targets manually if needed.
- Results targeting removed records are deleted. Other results remain unchanged. If a retained feature analysis used the old survey, decide whether to run it again. The application does not track every tool input or recalculate results. Original files and external report folders stay on disk.
- A dependency on the selected source from another worksheet blocks the change. Check the named worksheets before proceeding. A secondary weld sheet from the identical workbook can be added back as evidence without creating another joint framework. For a linked manual sheet, retain the matching Pipeline sheet in the input workbook and check only the sheet being replaced.

## Vendor report units

1. Open **Import Data → Conventions → Units** for the selected worksheet. **Auto** reads individual headers and a separate units row. Unlabelled measurements use metric defaults. **US Customary** sets the fallbacks to ft, in, psi and ft/s. Choose **Custom** or change a default directly for other combinations. A missing unit produces a non-blocking Review item. Verify defaults before importing, particularly for unlabelled pressures and strengths.
2. Check **Field Mapping** for the input unit, example conversion, standard unit and unit source. Use **Edit field** to override one column. An explicit edit takes precedence over a reported unit, which takes precedence over a saved mapping and then the worksheet defaults. **native** returns to the reported unit or worksheet default. Conflicting dimensions such as psi for distance need correction.
3. For **Diameter** or **Pipe Diameter**, check the report definition before selecting **OD** or **NPS**. Leave it unmapped if uncertain. Nominal inch sizes are labels and never supply an outside diameter. The choice for an ambiguous column is specific to this import. Event diameters are kept in the source details for their own rows and do not update joints.
4. After **Import & Open**, check **Source row** against the stored record. Keep the original file for exact source values. The saved mapping records input and output units and how they were selected. Existing runs are unchanged.

| Measurement | Example input units | Standard |
|---|---|---|
| Station, joint length, elevation, movement, strain window | ft, mi, m, km, in (window headings use m or ft) | m |
| OD, wall thickness, feature dimensions and depth | in, mil, mm, cm | mm |
| Pressure and strength | psi, ksi, bar, kPa, MPa | MPa |
| Velocity | ft/s, mph, km/h, m/s | m/s |
| Strain | microstrain, fraction, % | % |

Use one unit per column. Check mixed entries within a column before import. A mil is one thousandth of an inch. Pressure conversion preserves the reference basis given in the report. A qualified movement such as **< 2 in** displays as **< 0.0508 m** and remains a limit. Projected coordinates use their own unit and CRS. For ambiguous feet, verify the projected CRS or explicitly select **ft** (international) or **ftUS** (US survey foot) before using X/Y. Unresolved coordinates remain in the original source. The manual workbook and workspace use the existing metric conventions.

## Inspect and analyze

In the bottom Data Table, choose **All** in the first selector and a view in the second. Each ILI remembers its last view. For a new inspection, the workspace opens Pipe Tally when available, then falls back to All Records or the available samples.

| View | Records shown |
| --- | --- |
| **Pipe Tally** | GW / Joint, bends, landmarks, deformation, cracks and metal loss including clusters, ordered by position. |
| **All Records** | Pipe Tally plus bending strain events, GW strain, movement, context events and repairs. Continuous samples, source evidence and analysis results stay in their dedicated tables. |
| **Custom** | Use **Record types…** to combine groups such as GW / Joint and Deformation. The selection is saved for this inspection. Each combined view has its own table filters. Changing these filters or record types leaves plot layers unchanged. |

Each blue, bold GW row also shows its downstream joint. **Span length** uses consecutive unambiguous weld stations. **Reported length** retains the supplied value. Terminal welds and distinct records at the same station remain visible even when a span cannot be determined. Current view only includes the upstream weld if its joint overlaps the visible range.

Feature values take priority. Blue italics mark values displayed from a linked joint. Hover over a value to see the source row. These display values can be filtered and copied without changing the stored feature. A dash means no value is available. For events without a peak, Position may show a change station or interval start. Hover for the position basis. Unlocated records appear last in the default order and are excluded from a range filter.

Use **Ctrl+K** or **Ctrl+G** to search the open inspection for an ID, type, station or range. Use **Ctrl+F** for project search. Zoom, pan and use the bottom table filters. Current view only follows the visible range. Ctrl+click adds a comparison. An object temporarily located outside the filter is not included in the filtered count. Use Detach to move the table to a second display and Dock to return it. Layout → Reset layout restores the workspace arrangement. Record details and evidence remain available even when the report lacks a map position or complete geometry.

In **Plan View**, toggle **IMU** (blue) and **GW** (green) independently. GW displays reported weld points and straight chords between adjacent welds. These chords are schematic. Gaps in the IMU track remain open. Compatible tracks appear together by default. Incompatible coordinate systems can be viewed one at a time. The header gives the connected station length of each visible track. If several sources supply the same track type, the view uses the one with the greatest connected length in the shared coordinate system.

The grid shows longitude and latitude in degrees or easting and northing in metres. Its spacing adjusts as you zoom. **N** points to true north at the centre of the view. **Grid N** points along increasing northing when the projected coordinate system is unknown or true north cannot be calculated. The arrow and grid remain visible when feature labels are off.

**Feature IDs** shows the type and identifier. Weld labels use GW followed by the joint number when available. Select a weld to see its separate source feature ID in the status line. Zoom in for individual labels on nearby features and welds. Leader lines separate records at the same location. Dense overviews give priority to selected records and features.

Plan automatically fits the workspace range as you drag or resize the **Overview** selection. It fits connected segments on the visible tracks first, then uses visible markers if no segments are available. If the interval has no usable coordinates, the view stays in place and a message appears. Distant markers can fall outside the view.

**Full line** fits visible tracks. Manual navigation in Plan lasts until the workspace range changes. Use **Current range** to restore the fit immediately, or **Locate selection** to inspect the selected record's reported location. Turn off both tracks and click **Full line** to fit the remaining visible markers.

Use the tabs above **Data Table** to choose a category. Narrow windows use a list instead. **Layers** has separate **Plot** and **Line** switches for detail views and the full-line overview. The header switches control all available rows. Table matches stay unchanged. With the table docked and restored, **Layout → Save layout as…** saves panel sizes, layers, channel choices and Inspector groups for this inspection. Restoring that layout leaves the current selection, range and filters in place.

Choose **+ Repair** and check **Reference ILI** before entering the location. Select a GW from that inspection, enter a signed **Relative start** and a positive **NDE length**, then check the displayed range. Positive offsets increase station. Select units for each input separately. Alternatively, enter direct limits in metres. A method is required. The optional **Target feature** can be selected from that ILI or entered as an ID.

If the report is pending, create an ILI with just a name and open **Repair History → + Repair**. Enter the GW number and station manually or use direct limits. Later, import into the same ILI. Open **Pipeline → Repair History** in the table, select a row and click **Repair card**. Choose the reported GW and feature to replace any unlinked entries, verify the range and save.

Plan draws separate schematic intervals on each visible route where connected segments exist. When IMU is missing, a visible GW chord can still show the interval without filling the IMU gap. Check the selected repair's status line for the route used. The same pipeline may display an unaligned interval from another run. **Hide in repair ranges** hides a feature only when its known center falls within a local interval, including the endpoints. That option resets on opening an inspection. It does not certify repair effectiveness.

Tools are disabled until trusted. Check the publisher, Python executable, folder, dependencies and requested data before enabling a tool. Anyone who can change this code may gain the same file and network access as the user. The SDK restricts application reads and writes through its interface. The child process has no OS sandbox. Use only approved tools and report locations. Never put sensitive data in the plugin or source repository.

Use Tools in the **bottom table**. **Selected** uses the active primary object. **Filtered** uses eligible matches after the active table filters, current view and repair exclusion. Temporary search hits are excluded. **All eligible** ignores filters, including the view and repair exclusion, within the current subtable. Check the frozen count. Successful methods replace the complete set of values for that tool, target and method. Skipped or rejected submissions keep previous results. Input changes never trigger automatic reanalysis or a stale flag. Open **Results**, select a row and use **Locate target** or double-click the result. Report folders are external links. Demo values are for software tests only.

Deleting an ILI removes its imported rows, repairs referencing that run and its analysis results. Review dependencies before confirming. The application leaves other runs, original files and external reports intact. There is no database undo for a confirmed deletion.

## Backup and recovery

Use **Database…** to identify the active file before making a backup. The adjacent layout, mapping library and tool authorization files are separate user settings. Store backups under the same access controls as the original inspection data.

1. Close all app windows and tools. Wait for the process to exit. If a journal, WAL or SHM file remains, preserve the whole folder and ask the database owner to make a consistent SQLite backup. Do not discard sidecars.
2. For a clean closed database, copy the database and associated settings to a new dated directory. Keep original reports, external tool output folders and approved tool packages separately. Record the app version. Compare source and backup SHA-256 with PowerShell `Get-FileHash`.
3. Test the backup in a fresh Windows account or launch from a separate PowerShell process using the example below. It creates a new directory, refuses to overwrite a file and passes the new profile only to the test process. Start with the database alone. Recheck tool authorization before enabling any code.
4. Verify the tooltip **before importing**. Compare pipeline and ILI counts, an original row, repair history and selected results. The stored values remain available without the original files or tool. Missing links need the original location or an identical source. Confirm access to external reports independently.
5. Keep the previous program and original database untouched until the recovery has been accepted. V1 supports the formal v4 schema. A prototype or incompatible file is refused. No in-place upgrade from a prototype is provided. Restore with the matching application version or import the original data into a fresh v4 workspace.

Run this from a **new PowerShell window** in the extracted program directory. Select the backup file when prompted. The local profile override is scoped to the child process.

```powershell
$backup = Get-Item -LiteralPath (Read-Host 'Full path to the closed backup database') -ErrorAction Stop
$profileRoot = Join-Path $env:TEMP ("ILI-Recovery-" + [guid]::NewGuid().ToString())
$folder = Join-Path $profileRoot 'Pipeline Integrity Platform'
New-Item -ItemType Directory -Path $folder -ErrorAction Stop | Out-Null
$copy = Join-Path $folder 'workspace.sqlite3'
[System.IO.File]::Copy($backup.FullName, $copy, $false)
if ((Get-FileHash -LiteralPath $copy).Hash -ne (Get-FileHash -LiteralPath $backup.FullName).Hash) { throw 'Backup mismatch' }
Write-Output $copy
$start = New-Object System.Diagnostics.ProcessStartInfo
$start.FileName = (Resolve-Path -LiteralPath '.\Pipeline Integrity Platform.exe').Path
$start.WorkingDirectory = (Get-Location).Path
$start.UseShellExecute = $false
$start.EnvironmentVariables['LOCALAPPDATA'] = $profileRoot
[System.Diagnostics.Process]::Start($start) | Out-Null
```

A recovery directory under TEMP is for verification only. Use an approved permanent location for archival storage. On a read-only copy, limit work to viewing. Configuration changes may not persist.

## Local acceptance checklist

- On the target company PC, verify offline startup, security policy, local storage, a synthetic import, source tracing and both demos. Verify any custom interpreter with the actual dependencies it needs.
- With two monitors, detach the table and open Plan view. Drag both windows between displays, including displays with different approved scaling settings. Check text, click positions and synchronized selection. Re-dock.
- With approval to disconnect a monitor, reopen the detached windows there and disconnect it. Verify that windows remain reachable, use Layout → Reset layout, close and reopen the workspace with one display, then reconnect. Record the Windows version, resolution, DPI and any clipped or unreachable controls.
- Confirm that a backup can be restored to a new path, that no tool starts automatically and that an unavailable report directory still leaves its numerical results readable.

See [SDK](sdk/SDK.md) and the [tool development guide](sdk/TOOL_DEVELOPMENT_GUIDE.md) for the extension contract.
