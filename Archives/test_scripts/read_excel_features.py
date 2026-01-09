#!/usr/bin/env python3

import pandas as pd

def read_archer_core_features():
    """Read the ARCHER core features from the Excel file"""
    try:
        # Read the Excel file
        excel_file = "docs/ARCHER_Development_Plan_v5.xlsx"
        
        # Read all sheet names
        xls = pd.ExcelFile(excel_file)
        sheet_names = xls.sheet_names
        print(f"Available sheets: {sheet_names}")
        
        # Look for the "ARCHER core features" sheet
        core_features_sheet = None
        for sheet_name in sheet_names:
            if "core" in sheet_name.lower() and "feature" in sheet_name.lower():
                core_features_sheet = sheet_name
                break
                
        if not core_features_sheet:
            # Try the first sheet if we can't find by name
            core_features_sheet = sheet_names[0]
            print(f"Couldn't find 'ARCHER core features' sheet, using first sheet: {core_features_sheet}")
        
        # Read the sheet
        df = pd.read_excel(excel_file, sheet_name=core_features_sheet)
        
        print(f"\nCore Features from '{core_features_sheet}':")
        print("=" * 50)
        print(df.to_string())
        
        return df
        
    except Exception as e:
        print(f"Error reading Excel file: {e}")
        return None

if __name__ == "__main__":
    read_archer_core_features()