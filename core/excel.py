from openpyxl.styles import Font, PatternFill, Protection
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation


HEADER_FILL = "D9EAD3"
ROW_FILLS = ("A9D18E", "E2F0D9")


def create_options_sheet(workbook, title, values, header=None):
    values = [value for value in values if value is not None and str(value).strip()]
    if not values:
        return None

    worksheet = workbook.create_sheet(title)
    first_row = 1
    if header is not None:
        worksheet.cell(row=1, column=1, value=header)
        first_row = 2
    for row_number, value in enumerate(values, start=first_row):
        worksheet.cell(row=row_number, column=1, value=value)
    worksheet.sheet_state = "hidden"
    return f"'{title}'!$A${first_row}:$A${first_row + len(values) - 1}"


def add_list_validation(
    worksheet,
    column_index,
    formula,
    max_row=None,
    allow_blank=True,
    error_title=None,
    error=None,
):
    if not formula:
        return None

    validation = DataValidation(
        type="list",
        formula1=formula,
        allow_blank=allow_blank,
        showDropDown=False,
        showErrorMessage=bool(error),
        errorStyle="stop",
        errorTitle=error_title,
        error=error,
    )
    worksheet.add_data_validation(validation)
    validation.add(
        f"{get_column_letter(column_index)}2:"
        f"{get_column_letter(column_index)}{max(max_row or worksheet.max_row, 2)}"
    )
    return validation


def format_protected_worksheet(
    worksheet,
    editable_column_indices=(),
    row_fills=ROW_FILLS,
    max_width=32,
):
    editable_column_indices = set(editable_column_indices)
    header_fill = PatternFill(fill_type="solid", fgColor=HEADER_FILL)
    row_fills = tuple(
        PatternFill(fill_type="solid", fgColor=color)
        for color in row_fills
    ) if row_fills is not None else None

    for cell in worksheet[1]:
        cell.font = Font(bold=True)
        cell.fill = header_fill
        cell.protection = Protection(locked=True)

    for column_index, column_cells in enumerate(worksheet.columns, start=1):
        for row_number in range(2, worksheet.max_row + 1):
            cell = worksheet.cell(row=row_number, column=column_index)
            if row_fills:
                cell.fill = row_fills[(row_number - 2) % len(row_fills)]
            cell.protection = Protection(locked=column_index not in editable_column_indices)
        width = max(
            (len(str(cell.value)) if cell.value is not None else 0)
            for cell in column_cells
        )
        worksheet.column_dimensions[get_column_letter(column_index)].width = min(
            max(width + 2, 12),
            max_width,
        )

    worksheet.freeze_panes = "A2"
    worksheet.auto_filter.ref = worksheet.dimensions
    worksheet.protection.sheet = True
    worksheet.protection.autoFilter = False
    worksheet.protection.sort = False
    worksheet.protection.formatColumns = False
