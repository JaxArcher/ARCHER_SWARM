#!/usr/bin/env python3

import pandas as pd
from openpyxl import load_workbook

def extract_module_05_details(file_path):
    """Extract Module 05 - Computer Control details from the development plan"""
    try:
        # Load the workbook
        wb = load_workbook(filename=file_path, read_only=True)
        
        print("Searching for Module 05 details...")
        print("="*60)
        
        # Check all sheets for Module 05 information
        for sheet_name in wb.sheetnames:
            sheet = wb[sheet_name]
            
            # Search for Module 05 or Computer Control mentions
            for row_idx in range(1, sheet.max_row + 1):
                for col_idx in range(1, sheet.max_column + 1):
                    cell_value = sheet.cell(row=row_idx, column=col_idx).value
                    if cell_value and "05" in str(cell_value) and ("Computer" in str(cell_value) or "Control" in str(cell_value)):
                        print(f"\nFound in Sheet: {sheet_name}")
                        print(f"Cell: ({row_idx}, {col_idx}): {cell_value}")
                        
                        # Get surrounding context (3 rows before and after)
                        print("\nContext:")
                        start_row = max(1, row_idx - 3)
                        end_row = min(sheet.max_row, row_idx + 3)
                        
                        for context_row in range(start_row, end_row + 1):
                            row_data = []
                            for context_col in range(1, sheet.max_column + 1):
                                context_value = sheet.cell(row=context_row, column=context_col).value
                                row_data.append(str(context_value) if context_value is not None else "")
                            
                            marker = ">>> " if context_row == row_idx else "    "
                            print(f"{marker}Row {context_row}: {row_data}")
                        
                        print("-" * 60)
        
        # Also check for any sheets that might contain Module 05 instructions
        module_sheets = [s for s in wb.sheetnames if "05" in s or "Computer" in s or "Control" in s]
        if module_sheets:
            print(f"\nFound potential Module 05 sheets: {module_sheets}")
        else:
            print("\nNo dedicated Module 05 sheet found.")
            
        # Check Development Modules sheet for more details
        if "Development Modules" in wb.sheetnames:
            dev_sheet = wb["Development Modules"]
            print("\n" + "="*60)
            print("DEVELOPMENT MODULES SHEET - Module 05 Entry:")
            print("="*60)
            
            # Find Module 05 row
            for row_idx in range(1, dev_sheet.max_row + 1):
                module_cell = dev_sheet.cell(row=row_idx, column=1).value
                if module_cell and "05" in str(module_cell):
                    row_data = []
                    for col_idx in range(1, dev_sheet.max_column + 1):
                        cell_value = dev_sheet.cell(row=row_idx, column=col_idx).value
                        row_data.append(str(cell_value) if cell_value is not None else "")
                    
                    print(f"Module 05: {row_data}")
                    break
        
    except Exception as e:
        print(f"Error reading Excel file: {e}")

if __name__ == "__main__":
    file_path = "docs/ARCHER_Development_Plan_NO_NVIDIA_v4.xlsx"
    extract_module_05_details(file_path)