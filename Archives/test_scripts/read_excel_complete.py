#!/usr/bin/env python3

import pandas as pd

def read_all_features():
    """Read all features from the Excel file"""
    try:
        # Read the Excel file
        excel_file = "docs/ARCHER_Development_Plan_v5.xlsx"
        
        # Read all sheet names
        xls = pd.ExcelFile(excel_file)
        sheet_names = xls.sheet_names
        
        # Read the core features sheet
        core_features_sheet = "ARCHER Core Features"
        df = pd.read_excel(excel_file, sheet_name=core_features_sheet)
        
        print("Complete ARCHER Core Features:")
        print("=" * 100)
        
        # Clean up the dataframe - remove empty columns and rows
        df_clean = df.dropna(how='all', axis=1)
        df_clean = df_clean.dropna(how='all', axis=0)
        
        # Print the features in a readable format
        for index, row in df_clean.iterrows():
            if pd.notna(row.iloc[0]) and str(row.iloc[0]).strip():
                feature_name = str(row.iloc[0]).strip()
                description = str(row.iloc[1]).strip() if len(row) > 1 and pd.notna(row.iloc[1]) else ""
                status = str(row.iloc[-1]).strip() if pd.notna(row.iloc[-1]) else "UNKNOWN"
                
                print(f"\n{feature_name}")
                print("-" * 50)
                if description:
                    print(f"Description: {description}")
                print(f"Status: {status}")
        
        return df_clean
        
    except Exception as e:
        print(f"Error reading Excel file: {e}")
        return None

if __name__ == "__main__":
    read_all_features()