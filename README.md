# Pipeline Integrity Platform

Pipeline Integrity Platform brings pipeline in-line inspection (ILI) data into one Windows desktop workspace. Organize pipelines and inspections, map Excel or CSV fields, trace records to their source rows and explore inspection results in linked tables and views.

**[Download Windows x64 ZIP · v1.1.0](https://github.com/Derickhan1986/ILI-Workspace/releases/download/v1.1.0/Pipeline-Integrity-Platform-1.1.0-windows-x64.zip)** · [Release notes](https://github.com/Derickhan1986/ILI-Workspace/releases/tag/v1.1.0) · [SHA-256](https://github.com/Derickhan1986/ILI-Workspace/releases/download/v1.1.0/Pipeline-Integrity-Platform-1.1.0-windows-x64.zip.sha256) · [User guide](V1_Guide.md) · [Plugin SDK](sdk/SDK.md)

Version 1.1.0 adds **Database…** to the status bar. Choose where to store your work, switch between projects, or save a copy before upgrading. Existing databases open without reimporting your inspections.

To sync the [downloads folder](downloads/) in VS Code, pull `main` with Git LFS enabled. If the ZIP is a small text pointer, run `git lfs pull --include="downloads/Pipeline-Integrity-Platform-1.1.0-windows-x64.zip"` in the repository terminal.

## Try the Cedar Creek sample

[Download Cedar-Creek-Demo.sqlite3](https://raw.githubusercontent.com/Derickhan1986/ILI-Workspace/main/downloads/Cedar-Creek-Demo.sqlite3) (536 KiB). VS Code users can find the same file in `downloads/`. The sample contains only fictional data for training. No workbook import is required.

1. Copy the sample to a writable local folder outside the app and Git checkout. In version 1.1.0, click **Database…** and note the path of your current database.
2. Choose **Open existing database…** and select your copy. Expand **Demo → Cedar Creek** in Project Explorer and double-click **2026 Combo ILI**.
3. Press **Ctrl+K**, type `D-117` and press **Enter**. Click **Plan** and choose **Locate selection** to see the dent on the route.
4. Use **Database…** to reopen your original database when finished. The app remembers the last file you opened.

[Explore the sample](V1_Guide.md#explore-cedar-creek)

## Inspection workspace

The fictional Cedar Creek inspection contains 38 features along a 720 m pipeline. Select dent **D-117** at 309.03 m to see its clock position and dimensions alongside the strain and elevation profiles.

![Pipeline Integrity Platform showing dent D-117 in the inspection table, pipe cross-section and strain plots](docs/main.png)

## Plan View

Follow the same dent along the IMU centerline. The labels identify dents, cracks and metal loss. Choose **Full line** to see the entire 720 m route.

![Plan View of the synthetic Cedar Creek pipeline with D-117 selected near the first bend](docs/plan.png)

## Get started

1. [Download Pipeline-Integrity-Platform-1.1.0-windows-x64.zip](https://github.com/Derickhan1986/ILI-Workspace/releases/download/v1.1.0/Pipeline-Integrity-Platform-1.1.0-windows-x64.zip) and choose **Extract All** in Windows Explorer. Use a new, writable local folder outside the checkout.
2. Open the extracted **Pipeline Integrity Platform** folder and double-click **`Pipeline Integrity Platform.exe`**. Keep the entire folder together. No installer or separate Python installation is required.
3. Select **New pipeline**, add an inspection with **+ ILI**, then choose **Data → Import Data** to open a vendor report.

The Windows executable is unsigned. In PowerShell, open the folder containing the ZIP and run `Get-FileHash .\Pipeline-Integrity-Platform-1.1.0-windows-x64.zip -Algorithm SHA256`. Compare the result with the [SHA-256 checksum](https://github.com/Derickhan1986/ILI-Workspace/releases/download/v1.1.0/Pipeline-Integrity-Platform-1.1.0-windows-x64.zip.sha256).

<details>
<summary>Show the start screen</summary>

![Pipeline Integrity Platform project explorer with a new workspace](docs/workspace.png)

</details>

## Data and upgrades

The default database is under `%LOCALAPPDATA%\Pipeline Integrity Platform`. Choose **Database… → Save a copy and switch…** to copy your records and settings to a new local folder. The original stays in place. Choose **Open existing database…** to reuse an existing workspace. The app remembers your selection for this Windows account.

Keep the active database outside the program and sync folders. Close the app and back up the active database and adjacent settings before upgrading. See the [user guide](V1_Guide.md#backup-and-recovery) for recovery steps.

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
