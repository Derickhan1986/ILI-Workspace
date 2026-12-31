# ILI Workspace

A Windows desktop application for working with pipeline in-line inspection (ILI) data. Organize pipelines and inspections, map Excel or CSV fields, trace records to their source rows and explore inspection results in linked tables and views.

**[Download Windows x64 ZIP · v1.0.0](https://github.com/Derickhan1986/ILI-Workspace/releases/download/v1.0.0/ILI-Workspace-1.0.0-windows-x64.zip)** · [Release notes](https://github.com/Derickhan1986/ILI-Workspace/releases/tag/v1.0.0) · [User guide](V1_Guide.md) · [Plugin SDK](sdk/SDK.md)

![ILI Workspace showing the steps to start a pipeline project](docs/workspace.png)

## Get started

1. [Download ILI-Workspace-1.0.0-windows-x64.zip](https://github.com/Derickhan1986/ILI-Workspace/releases/download/v1.0.0/ILI-Workspace-1.0.0-windows-x64.zip) and choose **Extract All** in Windows Explorer. Use a short, writable local path.
2. Open the extracted **ILI Workspace** folder and double-click **`ILI_Workspace.exe`**. Keep the entire folder together. No installer or separate Python installation is required.
3. Select **New pipeline**, add an inspection with **+ ILI**, then choose **Data → Import Data** to open a vendor report.

**中文快速开始** · 下载上面的 Windows x64 ZIP，完整解压后双击 `ILI_Workspace.exe`。无需安装软件或 Python。请保留整个文件夹。

GitHub's **Source code** downloads contain documentation, the SDK and examples only. The Windows executable is unsigned. You can check the ZIP against the [SHA-256 checksum](https://github.com/Derickhan1986/ILI-Workspace/releases/download/v1.0.0/ILI-Workspace-1.0.0-windows-x64.zip.sha256) with `Get-FileHash .\ILI-Workspace-1.0.0-windows-x64.zip -Algorithm SHA256` in PowerShell.

## Data and upgrades

The database, mappings, layout and registered tool paths are stored in `%LOCALAPPDATA%\Pipeline Integrity Platform` for your Windows account. Hover over the status bar to check the database path. Close the app and back up this data folder before upgrading. Extract each new release into a fresh folder. Moving or deleting the program folder leaves the data in place.

## Python plugins

The included **Dent Data Printer** and **Feature & Joint Demo** run offline with the bundled Python 3.12 runtime. Enable them under **Tools → Manage tools** in the bottom table. They illustrate the plugin interface and provide no engineering assessment.

To build a tool, copy an [example](Tool_Library) into a separate writable folder and give it a unique `tool_id` in `tool.json`. Keep `interface_version` at `"1.0"`. Choose **Manage tools → Add folder** and review the tool before enabling it. Plugins run with your Windows account permissions. Only enable trusted code.

Omit `python` to use the bundled interpreter. For additional dependencies, create a virtual environment in your tool folder using your own Python, install the required packages there and set `"python": ".venv/Scripts/python.exe"` in `tool.json`. Keep the bundled runtime unchanged.

[API reference](sdk/SDK.md) · [插件开发指南](sdk/TOOL_DEVELOPMENT_GUIDE.md) · [Field catalog](sdk/FIELD_CATALOG.json)

## Credits and notices

Designed and developed by **Derick (Dong Han)** · [@Derickhan1986](https://github.com/Derickhan1986)

© 2026 Derick (Dong Han). All rights reserved. The desktop application is distributed in binary form. See [NOTICE.txt](NOTICE.txt).

Third-party components retain their own licenses. The ZIP includes CPython 3.12.10 (`runtime/LICENSE.txt`), the [Python packages](sdk/requirements.txt) and notices under `runtime/Lib/site-packages`. Qt, PySide6 and Shiboken6 are dynamically linked under LGPLv3. You may replace these libraries with compatible builds and reverse engineer for debugging modifications to those libraries. The GPLv3 and LGPLv3 texts are included in `licenses`.

Source archives for the bundled libraries: [Qt 6.11.1](https://download.qt.io/archive/qt/6.11/6.11.1/single/qt-everywhere-src-6.11.1.tar.xz) and [PySide6 & Shiboken6 6.11.1](https://download.qt.io/official_releases/QtForPython/pyside6/PySide6-6.11.1-src/pyside-setup-everywhere-src-6.11.1.tar.xz).
