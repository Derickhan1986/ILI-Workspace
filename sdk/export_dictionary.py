"""Build the optional Excel reference from the same JSON used for validation."""

from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from .field_rules import catalog


def export(path):
    book = Workbook()
    data = catalog()
    for i, (title, group) in enumerate(
        [("Target fields", "target_fields"), ("Reference tables", "tables"), ("Project cards", "context")]
    ):
        sheet = book.create_sheet(title) if i else book.active
        sheet.title = title
        sheet.append(["Namespace", "Field", "Type", "Unit", "Meaning", "Source"])
        sheet.freeze_panes = "C2"
        sheet.sheet_view.showGridLines = False
        sheet.sheet_properties.pageSetUpPr.fitToPage = True
        sheet.page_setup.orientation = "landscape"
        sheet.page_setup.fitToWidth = 1
        sheet.page_setup.fitToHeight = 0
        sheet.print_title_rows = "1:1"
        for key, meta in data[group].items():
            entries = (
                [(key.split(".", 1)[0], key, meta)] if i == 0 else [(key, k, v) for k, v in meta.items()]
            )
            for scope, name, entry in entries:
                sheet.append(
                    [
                        scope,
                        name,
                        entry["type"],
                        entry.get("unit"),
                        entry["description"],
                        entry.get("sources"),
                    ]
                )
        for c, width in enumerate([24, 45, 18, 17, 76, 38], 1):
            sheet.column_dimensions[get_column_letter(c)].width = width
        for row in sheet:
            n = row[0].row
            sheet.row_dimensions[n].height = 30 if n == 1 else 52
            for cell in row:
                cell.fill = PatternFill(
                    "solid", fgColor="104B57" if n == 1 else ("EDF5F5" if n % 2 else "FFFFFF")
                )
                cell.font = Font(
                    name="Calibri",
                    size=11,
                    bold=n == 1 or cell.column == 2,
                    color="FFFFFF" if n == 1 else "18354B",
                )
                cell.alignment = Alignment(wrap_text=True, vertical="center")
        sheet.auto_filter.ref = sheet.dimensions
    with Path(path).open("xb") as output:
        book.save(output)


if __name__ == "__main__":
    export(Path(__file__).with_name("Tool_Data_Dictionary_v1.1.xlsx"))
