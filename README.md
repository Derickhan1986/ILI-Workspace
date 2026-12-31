# Pipeline Integrity Platform

Pipeline Integrity Platform brings pipeline in-line inspection (ILI) data into one Windows desktop workspace. Organize pipelines and inspections, map Excel or CSV fields, trace records to their source rows and explore inspection results in linked tables and views.

**[Windows x64 ZIP with database selection](downloads/Pipeline-Integrity-Platform-M8-Database-windows-x64.zip)** · [SHA-256](downloads/Pipeline-Integrity-Platform-M8-Database-windows-x64.zip.sha256) · [Plugin SDK](sdk/SDK.md)

The **M8-Database** preview adds a **Database…** button to the status bar. It still displays version 1.0.2. The [original v1.0.2 release](https://github.com/Derickhan1986/ILI-Workspace/releases/tag/v1.0.2) uses the default database location. Both portable builds are in [downloads](downloads/) on `main`.

To sync in VS Code, use Git with Git LFS enabled and pull `main`. The new ZIP is 182,192,336 bytes. If you see a small text pointer, run `git lfs pull --include="downloads/*M8-Database*.zip"` in the repository terminal.

## Inspection workspace

The fictional Cedar Creek inspection contains 38 features along a 720 m pipeline. Select dent **D-117** at 309.03 m to see its clock position and dimensions alongside the strain and elevation profiles.

![Pipeline Integrity Platform showing dent D-117 in the inspection table, pipe cross-section and strain plots](docs/main.png)

## Plan View

Follow the same dent along the IMU centerline. The labels identify dents, cracks and metal loss. Both screenshots use synthetic data. The sample inspection is for illustration only and is not included in the download.

![Plan View of the synthetic Cedar Creek pipeline with D-117 selected near the first bend](docs/plan.png)

## Get started

1. Select `Pipeline-Integrity-Platform-M8-Database-windows-x64.zip` in the downloads folder and choose **Extract All** in Windows Explorer. Use a new, writable local folder outside the checkout.
2. Open the extracted **Pipeline Integrity Platform** folder and double-click **`Pipeline Integrity Platform.exe`**. Keep the entire folder together. No installer or separate Python installation is required.
3. Select **New pipeline**, add an inspection with **+ ILI**, then choose **Data → Import Data** to open a vendor report.

The Windows executable is unsigned. To verify the ZIP, run `Get-FileHash .\downloads\Pipeline-Integrity-Platform-M8-Database-windows-x64.zip -Algorithm SHA256` in PowerShell from the repository root. Compare the result with the adjacent `.sha256` file.

<details>
<summary>Show the start screen</summary>

![Pipeline Integrity Platform project explorer with a new workspace](docs/workspace.png)

</details>

## Data and upgrades

The default database is under `%LOCALAPPDATA%\Pipeline Integrity Platform`. In the M8-Database preview, choose **Database… → Save a copy and switch…** to copy your records and settings to a new local folder. The original stays in place. Choose **Open existing database…** to reuse an existing workspace. The app remembers your selection for this Windows account.

Keep the active database outside the program and sync folders. Close the app and back up the active database and adjacent settings before upgrading. See the included `V1_Guide.md` for recovery steps.

## Python plugins

The included **Dent Data Printer** and **Feature & Joint Demo** run offline with the bundled Python 3.12 runtime. Enable them under **Tools → Manage tools** in the bottom table. They illustrate the plugin interface and provide no engineering assessment.

To build a tool, copy an [example](Tool_Library) into a separate writable folder and give it a unique `tool_id` in `tool.json`. Keep `interface_version` at `"1.0"`. Choose **Manage tools → Add folder** and review the tool before enabling it. Plugins run with your Windows account permissions. Only enable trusted code.

Omit `python` to use the bundled interpreter. For additional dependencies, create a virtual environment in your tool folder using your own Python, install the required packages there and set `"python": ".venv/Scripts/python.exe"` in `tool.json`. Keep the bundled runtime unchanged.

[API reference](sdk/SDK.md) · [Plugin development guide](sdk/TOOL_DEVELOPMENT_GUIDE.md) · [Field catalog](sdk/FIELD_CATALOG.json)

## Credits and notices

Designed and developed by **Derick (Dong Han)** · [@Derickhan1986](https://github.com/Derickhan1986)

© 2026 Derick (Dong Han). All rights reserved. The desktop application is distributed in binary form. See [NOTICE.txt](NOTICE.txt).

Third-party components retain their own licenses. The ZIP includes CPython 3.12.10 (`runtime/LICENSE.txt`), the [Python packages](sdk/requirements.txt) and notices under `runtime/Lib/site-packages`. Qt, PySide6 and Shiboken6 are dynamically linked under LGPLv3. You may replace these libraries with compatible builds and reverse engineer for debugging modifications to those libraries. The GPLv3 and LGPLv3 texts are included in `licenses`.

Source archives for the bundled libraries: [Qt 6.11.1](https://download.qt.io/archive/qt/6.11/6.11.1/single/qt-everywhere-src-6.11.1.tar.xz) and [PySide6 & Shiboken6 6.11.1](https://download.qt.io/official_releases/QtForPython/pyside6/PySide6-6.11.1-src/pyside-setup-everywhere-src-6.11.1.tar.xz).
