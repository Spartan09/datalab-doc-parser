import os

import pandas as pd
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils.dataframe import dataframe_to_rows

# Load environment variables
load_dotenv()


def html_to_xlsx(html_file_path, output_xlsx_path):
    """
    Convert HTML file to XLSX format, preserving structure and tables.

    Args:
        html_file_path: Path to the input HTML file
        output_xlsx_path: Path to save the output XLSX file
    """
    # Read the HTML file
    with open(html_file_path, "r", encoding="utf-8") as file:
        html_content = file.read()

    # Parse HTML
    soup = BeautifulSoup(html_content, "lxml")

    # Create a new workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Document Content"

    # Styling
    header_fill = PatternFill(
        start_color="366092", end_color="366092", fill_type="solid"
    )
    header_font = Font(bold=True, color="FFFFFF")
    bold_font = Font(bold=True)

    current_row = 1

    # Check if HTML has page divisions
    pages = soup.find_all("div", class_="page")

    if pages:
        # Process page-based structure
        for page_num, page in enumerate(pages, 1):
            # Add page separator
            if page_num > 1:
                current_row += 2

            ws.cell(row=current_row, column=1, value=f"PAGE {page_num}")
            ws.cell(row=current_row, column=1).font = Font(
                bold=True, size=14, color="0000FF"
            )
            current_row += 2

            # Process all elements in the page
            elements_to_process = page.children
            current_row = process_elements(
                elements_to_process, ws, current_row, header_font, header_fill
            )
    else:
        # Process flat structure (no page divisions)
        body = soup.find("body")
        if body:
            elements_to_process = body.children
            current_row = process_elements(
                elements_to_process, ws, current_row, header_font, header_fill
            )

    # Auto-adjust column widths
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter

        for cell in column:
            try:
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))
            except:
                pass

        adjusted_width = min(max_length + 2, 100)
        ws.column_dimensions[column_letter].width = adjusted_width

    # Save the workbook
    wb.save(output_xlsx_path)
    print(f"Successfully converted {html_file_path} to {output_xlsx_path}")


def process_elements(elements, ws, current_row, header_font, header_fill):
    """
    Process HTML elements and write to Excel worksheet.

    Returns:
        Updated current_row value
    """
    for element in elements:
        if element.name is None:  # Skip text nodes
            continue

        # Handle headings
        if element.name in ["h1", "h2", "h3", "h4", "h5", "h6"]:
            ws.cell(row=current_row, column=1, value=element.get_text(strip=True))
            ws.cell(row=current_row, column=1).font = Font(bold=True, size=12)
            current_row += 1

        # Handle paragraphs
        elif element.name == "p":
            text = element.get_text(strip=True)
            if text:
                ws.cell(row=current_row, column=1, value=text)
                current_row += 1

        # Handle lists
        elif element.name in ["ul", "ol"]:
            for item in element.find_all("li", recursive=False):
                text = item.get_text(strip=True)
                ws.cell(row=current_row, column=1, value=f"• {text}")
                current_row += 1

        # Handle tables
        elif element.name == "table":
            # Extract table data
            rows = []

            # Get headers
            headers = []
            thead = element.find("thead")
            if thead:
                header_row = thead.find("tr")
                if header_row:
                    headers = [
                        th.get_text(strip=True)
                        for th in header_row.find_all(["th", "td"])
                    ]
                    rows.append(headers)

            # Get body rows
            tbody = element.find("tbody")
            if tbody:
                for tr in tbody.find_all("tr"):
                    row_data = [
                        td.get_text(strip=True) for td in tr.find_all(["td", "th"])
                    ]
                    rows.append(row_data)
            else:
                # If no tbody, get all rows
                for tr in element.find_all("tr"):
                    # Skip if this is the header row we already processed
                    if thead and tr.parent == thead:
                        continue
                    row_data = [
                        td.get_text(strip=True) for td in tr.find_all(["td", "th"])
                    ]
                    rows.append(row_data)

            # Write table to Excel
            if rows:
                for row_idx, row_data in enumerate(rows):
                    for col_idx, cell_value in enumerate(row_data, 1):
                        cell = ws.cell(
                            row=current_row, column=col_idx, value=cell_value
                        )

                        # Style header row
                        if row_idx == 0 and headers:
                            cell.font = header_font
                            cell.fill = header_fill
                            cell.alignment = Alignment(
                                horizontal="center", vertical="center"
                            )

                    current_row += 1

                current_row += 1  # Add space after table

    return current_row


def main():
    # Check if we should use preprocessed HTML
    use_preprocessed = os.getenv("USE_PREPROCESSED", "true").lower() == "true"

    if use_preprocessed:
        # Use preprocessed HTML if it exists, otherwise fall back to original
        preprocessed_file = os.getenv(
            "PREPROCESSED_HTML_PATH", "output_folder/output_preprocessed.html"
        )
        if os.path.exists(preprocessed_file):
            html_file = preprocessed_file
            print(f"📄 Using preprocessed HTML: {html_file}")
        else:
            html_file = os.getenv("HTML_FILE_PATH", "output_folder/output.html")
            print(f"⚠️  Preprocessed HTML not found, using original: {html_file}")
    else:
        html_file = os.getenv("HTML_FILE_PATH", "output_folder/output.html")
        print(f"📄 Using original HTML: {html_file}")

    xlsx_file = os.getenv("XLSX_OUTPUT_PATH", "output_folder/output.xlsx")

    if not os.path.exists(html_file):
        raise FileNotFoundError(f"HTML file not found: {html_file}")

    html_to_xlsx(html_file, xlsx_file)


if __name__ == "__main__":
    main()
