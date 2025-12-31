#!/usr/bin/env python3

import pandas as pd

# Read the Excel file
excel_path = "docs/ARCHER_Development_Plan_NO_NVIDIA_v4.xlsx"

try:
    # Read all sheet names
    xls = pd.ExcelFile(excel_path)
    print("Available sheets:", xls.sheet_names)
    
    # Try to read Sheet 5 (index 4 if 0-indexed)
    if len(xls.sheet_names) > 4:
        sheet5 = pd.read_excel(excel_path, sheet_name=4)
        print("\n=== SHEET 5 CONTENT ===")
        print(sheet5.to_string())
    else:
        print(f"Error: Only {len(xls.sheet_names)} sheets available")
        
except Exception as e:
    print(f"Error reading Excel file: {e}")