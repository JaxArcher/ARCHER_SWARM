#!/usr/bin/env python3

import pandas as pd
from openpyxl import load_workbook

def read_excel_sheets(file_path):
    """Read and display the structure of Excel sheets"""
    try:
        # Load the workbook
        wb = load_workbook(filename=file_path, read_only=True)
        
        print("Available Sheets:")
        for i, sheet_name in enumerate(wb.sheetnames):
            print(f"{i+1}. {sheet_name}")
        
        print("\n" + "="*50)
        
        # Read each sheet and show basic info
        for sheet_name in wb.sheetnames:
            print(f"\nSheet: {sheet_name}")
            print("-" * 30)
            
            sheet = wb[sheet_name]
            
            # Get first few rows to understand structure
            max_rows = min(10, sheet.max_row)
            max_cols = min(5, sheet.max_column)
            
            for row_idx in range(1, max_rows + 1):
                row_data = []
                for col_idx in range(1, max_cols + 1):
                    cell_value = sheet.cell(row=row_idx, column=col_idx).value
                    row_data.append(str(cell_value) if cell_value is not None else "")
                
                if any(row_data):  # Only print if row has data
                    print(f"Row {row_idx}: {row_data}")
            
            print(f"Total rows: {sheet.max_row}, Total columns: {sheet.max_column}")
            print("="*50)
            
    except Exception as e:
        print(f"Error reading Excel file: {e}")

if __name__ == "__main__":
    file_path = "docs/ARCHER_Development_Plan_NO_NVIDIA_v4.xlsx"
    read_excel_sheets(file_path)