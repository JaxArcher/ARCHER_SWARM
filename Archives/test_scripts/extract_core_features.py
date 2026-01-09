#!/usr/bin/env python3

import pandas as pd
import sys

def extract_core_features(excel_file):
    """Extract ARCHER core features from the development plan Excel file"""
    try:
        # Read the Excel file
        xls = pd.ExcelFile(excel_file)
        
        # Look for the "ARCHER Core Features" sheet
        sheet_name = "ARCHER Core Features"
        
        if sheet_name not in xls.sheet_names:
            print(f"ERROR: Sheet '{sheet_name}' not found in {excel_file}")
            print(f"Available sheets: {xls.sheet_names}")
            return None
            
        # Read the sheet
        df = pd.read_excel(xls, sheet_name=sheet_name)
        
        # Convert to a more readable format
        features = []
        for idx, row in df.iterrows():
            feature = {}
            for col in df.columns:
                feature[col] = row[col]
            features.append(feature)
            
        return features
        
    except Exception as e:
        print(f"ERROR reading Excel file: {e}")
        return None

if __name__ == "__main__":
    excel_file = "docs/ARCHER_Development_Plan_v5.xlsx"
    features = extract_core_features(excel_file)
    
    if features:
        print("ARCHER Core Features:")
        print("=" * 50)
        for i, feature in enumerate(features, 1):
            print(f"\nFeature {i}:")
            for key, value in feature.items():
                print(f"  {key}: {value}")
    else:
        sys.exit(1)