"""An independent GUI and tool-owned CSV output, not an engineering assessment."""

import csv
from datetime import datetime
from pathlib import Path

import pandas as pd
from PySide6.QtCore import QStandardPaths
from PySide6 import QtWidgets as W


def run(context, results):
    data = context.to_dataframe(
        ["Feature.Feature_ID", "Feature.Length", "Joint.Joint_ID", "Joint.OD", "Joint.NWT"]
    )
    _app = W.QApplication.instance() or W.QApplication([])
    dialog = W.QDialog()
    dialog.setWindowTitle("Feature & Joint Demo   /   Input")
    dialog.resize(615, 390)
    layout = W.QVBoxLayout(dialog)
    head = W.QLabel(
        f"{context.ili['Run_Name']}     /     {context.scope}     ·     Dents selected   {context.count}"
    )
    head.setStyleSheet("background:#174657;color:white;padding:12px;font-size:15px;font-weight:bold")
    layout.addWidget(head)
    layout.addWidget(
        W.QLabel("Demo only. Scaled length = reported length × factor. No integrity assessment.")
    )
    grid = W.QTableWidget(context.count, 5)
    layout.addWidget(grid)
    grid.setHorizontalHeaderLabels(["Feature", "Length (mm)", "Joint", "OD (mm)", "NWT (mm)"])
    grid.horizontalHeader().setSectionResizeMode(W.QHeaderView.Stretch)
    grid.setEditTriggers(W.QAbstractItemView.NoEditTriggers)
    for i, row in enumerate(data.itertuples(index=False, name=None)):
        for j, v in enumerate(row[1:]):
            grid.setItem(i, j, W.QTableWidgetItem("—" if pd.isna(v) else str(v)))
    row = W.QFormLayout()
    layout.addLayout(row)
    factor = W.QDoubleSpinBox()
    factor.setDecimals(3)
    factor.setRange(0.001, 1000)
    factor.setValue(1.0)
    row.addRow("Demo factor", factor)
    documents = QStandardPaths.writableLocation(QStandardPaths.DocumentsLocation)
    dest = W.QLineEdit(str(Path(documents or Path.home()) / "Pipeline Integrity Platform" / "Reports"))
    pick = W.QPushButton("Browse…")

    def browse():
        folder = W.QFileDialog.getExistingDirectory(dialog, "Report directory", dest.text())
        if folder:
            dest.setText(folder)

    pick.clicked.connect(browse)
    row.addRow(pick, dest)
    buttons = W.QDialogButtonBox(W.QDialogButtonBox.Save | W.QDialogButtonBox.Cancel)
    layout.addWidget(buttons)
    buttons.accepted.connect(dialog.accept)
    buttons.rejected.connect(dialog.reject)
    if not dialog.exec():
        return False
    folder = Path(dest.text().strip()).expanduser()
    if not folder.is_absolute():
        raise ValueError("Choose an absolute destination folder")
    folder = folder / datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    folder.mkdir(parents=True)
    rows = []
    with (folder / "demo.csv").open("x", newline="", encoding="utf-8-sig") as stream:
        writer = csv.writer(stream)
        writer.writerow(["Run", "Feature", "Joint", "OD_mm", "NWT_mm", "Length_mm", "Factor", "Scaled_mm"])
        for i, (ref, label, length, joint, od, nwt) in enumerate(
            data.itertuples(index=False, name=None), 1
        ):
            if context.cancelled:
                return False
            if pd.isna(length) or pd.isna(od):
                results.skip(context.target_by_ref(ref), "Missing OD or length")
                context.progress(i)
                continue
            scaled = round(length * factor.value(), 6)
            writer.writerow(
                [context.ili["Run_Name"], label, joint, od, nwt, length, factor.value(), scaled]
            )
            for name, val in [("Scaled length (mm)", scaled), ("Joint OD (mm)", od)]:
                rows.append(
                    dict(
                        Target_Ref=ref,
                        Method="Scale demo",
                        Result_Name=name,
                        Result_Value=val,
                        Assessment_Status="Demo only",
                        Result_Folder=folder,
                    )
                )
            print(f"{label}   {length} × {factor.value()} = {scaled} mm    OD {od} mm")
            context.progress(i)
    if rows:
        results.submit_dataframe(pd.DataFrame(rows))
    print("Saved", folder)
