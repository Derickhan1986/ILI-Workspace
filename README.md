# Pipeline Integrity Platform

Pipeline Integrity Platform brings pipeline in-line inspection (ILI) data into one Windows desktop workspace. Organize pipelines and inspections, map Excel or CSV fields, trace records to their source rows and explore inspection results in linked tables and views.

**[Download Windows x64 ZIP · v1.0.2](https://github.com/Derickhan1986/ILI-Workspace/releases/download/v1.0.2/Pipeline-Integrity-Platform-1.0.2-windows-x64.zip)** · [Release notes](https://github.com/Derickhan1986/ILI-Workspace/releases/tag/v1.0.2) · [User guide](V1_Guide.md) · [Plugin SDK](sdk/SDK.md)

The [downloads folder](downloads/) on `main` includes the same v1.0.2 portable ZIP via Git LFS and its SHA-256 checksum. A full LFS checkout downloads 182,396,867 bytes for the ZIP. A small text file starting with `version https://git-lfs.github.com/spec/v1` is a pointer. For a browser download, use the release link above.

## Inspection workspace

The fictional Cedar Creek inspection contains 38 features along a 720 m pipeline. Select dent **D-117** at 309.03 m to see its clock position and dimensions alongside the strain and elevation profiles.

![Pipeline Integrity Platform showing dent D-117 in the inspection table, pipe cross-section and strain plots](docs/main.png)

## Plan View

Follow the same dent along the IMU centerline. The labels identify dents, cracks and metal loss. Both screenshots use synthetic data. The sample inspection is for illustration only and is not included in the download.

![Plan View of the synthetic Cedar Creek pipeline with D-117 selected near the first bend](docs/plan.png)

## Get started

1. [Download Pipeline-Integrity-Platform-1.0.2-windows-x64.zip](https://github.com/Derickhan1986/ILI-Workspace/releases/download/v1.0.2/Pipeline-Integrity-Platform-1.0.2-windows-x64.zip) and choose **Extract All** in Windows Explorer. Use a short, writable local path.
2. Open the extracted **Pipeline Integrity Platform** folder and double-click **`Pipeline Integrity Platform.exe`**. Keep the entire folder together. No installer or separate Python installation is required.
3. Select **New pipeline**, add an inspection with **+ ILI**, then choose **Data → Import Data** to open a vendor report.

GitHub's **Source code** downloads contain documentation, the SDK and examples only. The Windows executable is unsigned. You can check the ZIP against the [SHA-256 checksum](https://github.com/Derickhan1986/ILI-Workspace/releases/download/v1.0.2/Pipeline-Integrity-Platform-1.0.2-windows-x64.zip.sha256) with `Get-FileHash .\Pipeline-Integrity-Platform-1.0.2-windows-x64.zip -Algorithm SHA256` in PowerShell.

<details>
<summary>Show the start screen</summary>

![Pipeline Integrity Platform project explorer with a new workspace](docs/workspace.png)

</details>

## Data and upgrades

The database, mappings, layout and registered tool paths are stored in `%LOCALAPPDATA%\Pipeline Integrity Platform` for your Windows account. Hover over the status bar to check the database path. Close the app and back up this data folder before upgrading. Extract each new release into a fresh folder. Moving or deleting the program folder leaves the data in place.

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
